using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Logic.Voice;

/// <summary>
/// Derives voice trigger keys from what is observable at a turn commit (M1.5b trigger bus). Pure logic —
/// no Godot — so the derivation is headlessly testable; the presentation layer only calls this each
/// <c>TurnCompleted</c> and fires <see cref="VoiceScheduler.TryDeliver"/>.
///
/// Emits SPECIFIC, authored pool keys (Option A, ruled 2026-08-22): "species_first_sight.&lt;typeId&gt;",
/// "hp_threshold.25|10|1", "trap_first.&lt;trapType&gt;", "item_identified.&lt;category&gt;",
/// "region_first_entry.&lt;region&gt;", "kill_streak_clean", "spell_break_used", "long_idle". The scheduler
/// resolves each key's tier by family prefix. Edge-triggered where a sustained condition would otherwise spam. Never draws
/// randomness and never touches the gameplay Rng.
///
/// Families whose moment is not a dungeon turn are handled elsewhere: on_death and between_runs belong to
/// the end of a run (<see cref="RunEndVoice"/>). overnight_identified and past_sasha_encounter have tiers
/// and pools but no mechanic to fire them yet; the tiers and pools cross-check still guards them.
///
/// Voice only: reading a turn never changes it. Nothing here writes to the game state.
/// </summary>
public sealed class VoiceTriggerReader
{
    // HP fraction bands → the authored hp_threshold.<band> pool keys. Most-severe first.
    private static readonly (float Frac, int Band)[] HpBands = { (0.01f, 1), (0.10f, 10), (0.25f, 25) };

    /// <summary>Kills in a row, with nothing lost, that make a clean streak.</summary>
    public const int CleanStreakKills = 5;

    /// <summary>Turns with nothing to say before standing still counts as a long idle.</summary>
    public const int LongIdleTurns = 20;

    /// <summary>Clean streaks and long idles are jokes. Each is told at most this often in a run.</summary>
    public const int MaxStreaksPerRun = 3, MaxIdlesPerRun = 3;

    /// <summary>The Boundary greets the player on one run in this many. She is quieter at the start of a run.</summary>
    public const int BoundaryGreetingEveryRuns = 3;

    private int? _lastHpBand;                                             // most-severe band already announced; null = re-armed
    private readonly HashSet<string> _seenSpecies = new(StringComparer.Ordinal);
    private readonly HashSet<string> _seenTrapTypes = new(StringComparer.Ordinal);
    private int? _lastHp;              // body HP at the end of the last read turn, to notice any loss
    private int _cleanKills;           // kills since the body last lost HP
    private int _streaksSaid, _idlesSaid;
    private int _runNumber;
    private string? _region;           // region the player is in; null until the first read
    private string? _pendingRegion;    // entered but not announced: waits for a quiet turn
    private int _turnsSinceKey = VoiceScheduler.CooldownTurns;   // turns since this reader last raised anything

    /// <summary>
    /// Reset all edge state: a new run, or a saved run picked up again.
    /// </summary>
    /// <param name="runNumber">1-based run counter, for the Boundary greeting. 0 when unknown.</param>
    /// <param name="resumedFrom">
    /// The loaded state when a saved run is picked up. What the player can already see, and the region they
    /// are already in, are not news and raise nothing.
    /// </param>
    public void Reset(int runNumber = 0, GameState? resumedFrom = null)
    {
        _lastHpBand = null;
        _seenSpecies.Clear();
        _seenTrapTypes.Clear();
        _lastHp = null;
        _cleanKills = _streaksSaid = _idlesSaid = 0;
        _runNumber = runNumber;
        _region = _pendingRegion = null;
        _turnsSinceKey = VoiceScheduler.CooldownTurns;

        if (resumedFrom == null) return;
        _region = VoiceRegions.ForDepth(resumedFrom.CurrentDepth);
        foreach (var species in VisibleSpecies(resumedFrom)) _seenSpecies.Add(species);
    }

    /// <summary>
    /// The specific trigger keys raised by this committed turn, in a stable order. May be empty. The
    /// scheduler resolves priority/cooldown/bags across whatever is returned.
    /// </summary>
    public IReadOnlyList<string> Read(TurnResult result, GameState state)
    {
        var keys = new List<string>();
        int playerId = state.Player.Id;

        // hp_threshold.<band> — edge-triggered on the home body entering a MORE-severe band (alive).
        var body = state.PlayerFighter;
        int? band = null;
        if (body.Hp > 0 && body.MaxHp > 0)
        {
            float frac = (float)body.Hp / body.MaxHp;
            foreach (var (f, b) in HpBands) if (frac <= f) { band = b; break; }   // most-severe wins
            // One hit point left is the last band whatever the maximum is. The player starts with about 50,
            // so one percent alone would never be reached.
            if (body.Hp == 1 && body.MaxHp > 1) band = 1;
        }
        if (band != null && (_lastHpBand == null || band < _lastHpBand))
            keys.Add($"hp_threshold.{band}");
        _lastHpBand = band;   // null when recovered above the top band → re-arms

        // trap_first.<type> — first time the player's own body triggers each trap type this run.
        foreach (var e in result.Events)
            if (e is TrapTriggeredEvent t && t.TargetId == playerId
                && !string.IsNullOrEmpty(t.Source) && _seenTrapTypes.Add(t.Source))
                keys.Add($"trap_first.{t.Source}");

        // species_first_sight.<typeId> — a species entering the FOV for the first time this run.
        foreach (var species in VisibleSpecies(state))
            if (_seenSpecies.Add(species) && !(species == "orc" && OrcsAreUntold(state)))
                keys.Add($"species_first_sight.{species}");

        // spell_break_used — the player broke a spell that was on something. Breaking a possession is its
        // own moment (past_sasha_encounter.possessed_corpse) and expires nothing, so it is not counted here.
        if (result.Events.Any(e => e is SpellEvent { SpellId: "dispel", Success: true } s && s.ActorId == playerId)
            && result.Events.Any(e => e is StatusExpiredEvent { Reason: "dispelled" } x && x.ActorId == playerId))
            keys.Add("spell_break_used");

        // item_identified.<category> — the first thing named this turn.
        var named = result.Events.OfType<IdentificationEvent>().FirstOrDefault(e => e.ActorId == playerId);
        if (named != null && ItemCategoryKey(named.TypeId) is { } category)
            keys.Add($"item_identified.{category}");

        // kill_streak_clean — several kills with nothing lost in between.
        if (ReadCleanStreak(result, body.Hp, playerId) && _streaksSaid < MaxStreaksPerRun)
        {
            _streaksSaid++;
            keys.Add("kill_streak_clean");
        }

        // long_idle — the player waits, there is nothing in sight, and nobody has spoken for a while.
        if (keys.Count == 0 && _turnsSinceKey >= LongIdleTurns && _idlesSaid < MaxIdlesPerRun
            && result.Events.Any(e => e is WaitEvent && e.ActorId == playerId)
            && !state.Monsters.Any(m => m.Get<Fighter>()?.IsAlive == true && state.Map.IsVisible(m.X, m.Y)))
        {
            _idlesSaid++;
            keys.Add("long_idle");
        }

        // region_first_entry.<region> — held until a quiet turn, so that whatever is waiting at the foot of
        // the stairs doesn't talk over it.
        var region = VoiceRegions.ForDepth(state.CurrentDepth);
        if (region != _region)
        {
            _region = region;
            _pendingRegion = region != "boundary" || (_runNumber % BoundaryGreetingEveryRuns == 1 && !OrcsAreUntold(state)) ? region : null;
        }
        if (_pendingRegion != null && keys.Count == 0 && _turnsSinceKey >= VoiceScheduler.CooldownTurns)
        {
            keys.Add($"region_first_entry.{_pendingRegion}");
            _pendingRegion = null;
        }

        _turnsSinceKey = keys.Count > 0 ? 0 : _turnsSinceKey + 1;
        return keys;
    }

    /// <summary>
    /// What the orcs are there for is told on floor 3, once. Until it has been, the lines that give it away are held back: the greeting to the
    /// Boundary, which would also talk over the first piece of all, and the first sight of a plain orc.
    /// </summary>
    private static bool OrcsAreUntold(GameState state) => state.PersistentState is { } kept && !kept.Story.WasTold(Story.FloorStory.IdFor(3));

    /// <summary>Count this turn's kills; true when they complete a clean streak (which then starts again).</summary>
    private bool ReadCleanStreak(TurnResult result, int hp, int playerId)
    {
        bool hurt = (_lastHp is { } last && hp < last)
            || result.Events.Any(e => e is AttackEvent { Hit: true, Damage: > 0 } a && a.TargetId == playerId
                                   || e is DotDamageEvent { Damage: > 0 } d && d.EntityId == playerId);
        _lastHp = hp;
        if (hurt) { _cleanKills = 0; return false; }

        // A splitting slime leaves the map without being killed.
        var split = result.Events.OfType<SplitEvent>().Select(e => e.OriginalId).ToHashSet();
        _cleanKills += result.Events.OfType<DeathEvent>()
            .Where(d => d.KillerId == playerId && d.ActorId != playerId && !d.IsPossessionInduced
                && !split.Contains(d.ActorId))
            .Select(d => d.ActorId).Distinct().Count();
        if (_cleanKills < CleanStreakKills) return false;
        _cleanKills = 0;
        return true;
    }

    private static IEnumerable<string> VisibleSpecies(GameState state)
    {
        foreach (var m in state.Monsters)
            if (state.Map.IsVisible(m.X, m.Y) && m.Get<SpeciesTag>()?.TypeId is { } species)
                yield return species;
    }

    /// <summary>
    /// The item_identified pool for an item type id, or null for a type she has nothing to say about. Ids
    /// name their kind (tests/Voice/VoiceTriggerReaderTests.cs checks every identifiable item in the game).
    /// </summary>
    public static string? ItemCategoryKey(string typeId)
    {
        if (typeId.Contains("wand", StringComparison.Ordinal)) return "wand";
        if (typeId.Contains("scroll", StringComparison.Ordinal)) return "scroll";
        if (typeId.Contains("potion", StringComparison.Ordinal)) return "potion";
        if (typeId.StartsWith("ring_", StringComparison.Ordinal)) return "ring";
        return null;
    }
}
