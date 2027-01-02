using System.Collections.Generic;
using System.Linq;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Combat.StatusEffects;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Voice;
using NUnit.Framework;

namespace UnderWarden.Tests.Voice;

/// <summary>
/// The M1.5 trigger bus derivation (pure logic — the Presentation glue just calls this each
/// TurnCompleted). Under scheme Option A the reader emits the SPECIFIC authored pool key
/// ("hp_threshold.25", "trap_first.spike_trap", "species_first_sight.orc_grunt", "long_idle") — the
/// scheduler resolves the tier by family prefix. Edge-triggered families fire once per condition-onset;
/// per-event families fire on their event; first-sight fires once per species.
/// </summary>
[TestFixture]
public class VoiceTriggerReaderTests
{
    private static Fighter Body(int hp) =>
        new(hp: hp, strength: 10, dexterity: 10, constitution: 10, accuracy: 5, evasion: 0, damageMin: 1, damageMax: 2);

    private static GameState State(out Entity player, out Entity monster, int depth = 1, string species = "orc_grunt",
        UnderWarden.Logic.Persistence.PersistentRunState? kept = null)
    {
        var map = new GameMap(12, 12);
        for (int x = 0; x < 12; x++)
            for (int y = 0; y < 12; y++) map.SetTile(x, y, TileKind.Floor);

        player = new Entity(1, "Player", 5, 5, blocksMovement: true);
        player.Add(Body(100));
        map.RegisterEntity(player);

        monster = new Entity(2, "Orc", 6, 5, blocksMovement: true);
        monster.Add(new SpeciesTag(species));
        monster.Add(Body(30));

        return new GameState(player, new List<Entity> { monster }, map, new SeededRandom(1), turnLimit: 1000)
            { CurrentDepth = depth, PersistentState = kept };
    }

    private static TurnResult Turn(params TurnEvent[] events) => new() { Events = new List<TurnEvent>(events) };

    [Test]
    public void HpThreshold_EmitsSpecificBandKey_EdgeTriggeredOnMoreSevereBand()
    {
        var reader = new VoiceTriggerReader();
        var state = State(out _, out _);

        state.PlayerFighter.Hp = 20;   // 20/100 = 20% <= 25% band
        Assert.That(reader.Read(Turn(), state), Does.Contain("hp_threshold.25"));
        Assert.That(reader.Read(Turn(), state), Does.Not.Contain("hp_threshold.25"), "same band must not re-fire.");

        state.PlayerFighter.Hp = 8;    // 8% <= 10% — a MORE-severe band fires
        Assert.That(reader.Read(Turn(), state), Does.Contain("hp_threshold.10"));

        state.PlayerFighter.Hp = 90;   // recover above all bands — re-arm
        Assert.That(reader.Read(Turn(), state), Is.Empty);
        state.PlayerFighter.Hp = 20;   // drop again → 25 band re-fires
        Assert.That(reader.Read(Turn(), state), Does.Contain("hp_threshold.25"), "a fresh descent re-fires.");
    }

    [Test]
    public void HpThreshold_DoesNotEmitBareFamilyKey()
    {
        var reader = new VoiceTriggerReader();
        var state = State(out _, out _);
        state.PlayerFighter.Hp = 20;
        Assert.That(reader.Read(Turn(), state), Does.Not.Contain("hp_threshold"),
            "the reader emits the specific band key, never the bare family.");
    }

    [Test]
    public void TrapFirst_EmitsPerTypeKey_OncePerType_PlayerOnly()
    {
        var reader = new VoiceTriggerReader();
        var state = State(out var player, out var monster);

        Assert.That(reader.Read(Turn(new TrapTriggeredEvent { TargetId = monster.Id, Source = "spike_trap" }), state),
            Is.Empty, "a trap that hit a monster is not the player's.");

        Assert.That(reader.Read(Turn(new TrapTriggeredEvent { TargetId = player.Id, Source = "spike_trap" }), state),
            Does.Contain("trap_first.spike_trap"));
        Assert.That(reader.Read(Turn(new TrapTriggeredEvent { TargetId = player.Id, Source = "spike_trap" }), state),
            Does.Not.Contain("trap_first.spike_trap"), "the same trap type does not re-fire this run.");
        Assert.That(reader.Read(Turn(new TrapTriggeredEvent { TargetId = player.Id, Source = "fire_trap" }), state),
            Does.Contain("trap_first.fire_trap"), "a new trap type fires.");
    }

    // Nothing to say for long enough that standing still is worth a remark.
    private static void Quiet(VoiceTriggerReader reader, GameState state, int turns = VoiceTriggerReader.LongIdleTurns)
    {
        for (int i = 0; i < turns; i++) Assert.That(reader.Read(Turn(), state), Is.Empty);
    }

    // The region greeting is its own family; these states sit in the Boundary, already announced.
    private static VoiceTriggerReader Reader() => new();

    [Test]
    public void LongIdle_FiresOnAWait_AfterAQuietStretch_WithNothingInSight()
    {
        var reader = Reader();
        var state = State(out var player, out var monster);
        var wait = new WaitEvent { ActorId = player.Id };

        Assert.That(reader.Read(Turn(wait), state), Is.Empty, "one wait in a busy stretch is not an idle.");
        Quiet(reader, state);

        state.Map.SetVisible(monster.X, monster.Y);
        reader.Read(Turn(), state);                          // she says who it is
        Quiet(reader, state);
        Assert.That(reader.Read(Turn(wait), state), Is.Empty, "waiting for an orc to come closer is not an idle.");
        state.PlayerFighter.Hp = 100;
        monster.Get<Fighter>()!.Hp = 0;
        Assert.That(reader.Read(Turn(new SkipTurnEvent { EntityId = player.Id }), state), Is.Empty, "being stunned is not an idle.");
        Assert.That(reader.Read(Turn(wait), state), Is.EqualTo(new[] { "long_idle" }));
        Assert.That(reader.Read(Turn(wait), state), Is.Empty, "and not again straight away.");
    }

    [Test]
    public void LongIdle_IsToldAtMostThreeTimesARun()
    {
        var reader = Reader();
        var state = State(out var player, out _);
        int fired = 0;
        for (int i = 0; i < 400; i++)
            fired += reader.Read(Turn(new WaitEvent { ActorId = player.Id }), state).Count(k => k == "long_idle");
        Assert.That(fired, Is.EqualTo(VoiceTriggerReader.MaxIdlesPerRun));
    }

    [Test]
    public void HpThreshold_LastHitPoint_IsTheLastBand_OnABodyTooSmallForOnePercent()
    {
        var reader = Reader();
        var state = State(out _, out _);
        state.PlayerFighter.Hp = 2;
        Assert.That(reader.Read(Turn(), state), Does.Contain("hp_threshold.10"));
        state.PlayerFighter.Hp = 1;
        Assert.That(reader.Read(Turn(), state), Does.Contain("hp_threshold.1"));
    }

    private static TurnEvent Kill(Entity player, int victim) => new DeathEvent { ActorId = victim, KillerId = player.Id };

    [Test]
    public void CleanStreak_FiveKillsWithNothingLost_ThenStartsAgain()
    {
        var reader = Reader();
        var state = State(out var player, out _);
        for (int i = 0; i < 4; i++) Assert.That(reader.Read(Turn(Kill(player, 10 + i)), state), Is.Empty);
        Assert.That(reader.Read(Turn(Kill(player, 14)), state), Does.Contain("kill_streak_clean"));
        for (int i = 0; i < 4; i++) Assert.That(reader.Read(Turn(Kill(player, 20 + i)), state), Is.Empty);
        Assert.That(reader.Read(Turn(Kill(player, 24)), state), Does.Contain("kill_streak_clean"));
    }

    [Test]
    public void CleanStreak_IsBrokenByAnyHurt_EvenOneHealedInTheSameTurn()
    {
        var reader = Reader();
        var state = State(out var player, out var monster);
        for (int i = 0; i < 4; i++) reader.Read(Turn(Kill(player, 10 + i)), state);
        reader.Read(Turn(new AttackEvent { ActorId = monster.Id, TargetId = player.Id, Hit = true, Damage = 3 }), state);
        Assert.That(reader.Read(Turn(Kill(player, 14)), state), Is.Empty);
    }

    [Test]
    public void CleanStreak_IgnoresSplitsOtherKillersAndPossessedHosts()
    {
        var reader = Reader();
        var state = State(out var player, out var monster);
        for (int i = 0; i < 4; i++) reader.Read(Turn(Kill(player, 10 + i)), state);
        Assert.That(reader.Read(Turn(new SplitEvent { OriginalId = 14 }, Kill(player, 14)), state), Is.Empty, "a split is not a kill.");
        Assert.That(reader.Read(Turn(new DeathEvent { ActorId = 15, KillerId = monster.Id }), state), Is.Empty);
        Assert.That(reader.Read(Turn(new DeathEvent { ActorId = 16, KillerId = player.Id, IsPossessionInduced = true }), state), Is.Empty);
        Assert.That(reader.Read(Turn(Kill(player, 17)), state), Does.Contain("kill_streak_clean"));
    }

    [TestCase("healing_potion", "potion")]
    [TestCase("scroll_of_blink", "scroll")]
    [TestCase("ring_of_regeneration", "ring")]
    [TestCase("wand_of_portals", "wand")]
    public void ItemIdentified_EmitsTheKind_OncePerTurn(string typeId, string kind)
    {
        var state = State(out var player, out _);
        var named = new IdentificationEvent { ActorId = player.Id, TypeId = typeId };
        var keys = Reader().Read(Turn(named, named), state);
        Assert.That(keys, Is.EqualTo(new[] { $"item_identified.{kind}" }));
    }

    [Test]
    public void EveryItemThatCanBeIdentified_HasAKind()
    {
        var yaml = System.IO.File.ReadAllText(System.IO.Path.Combine(TestContext.CurrentContext.TestDirectory,
            "..", "..", "..", "..", "config", "entities.yaml"));
        string? section = null;
        int seen = 0;
        foreach (var line in yaml.Split('\n'))
        {
            var top = System.Text.RegularExpressions.Regex.Match(line, @"^([a-z_]+):\s*$");
            if (top.Success) { section = top.Groups[1].Value; continue; }
            if (section is not ("consumables" or "scrolls" or "wands" or "rings")) continue;
            var id = System.Text.RegularExpressions.Regex.Match(line, @"^  ([a-z][a-z0-9_]*):\s*$");
            if (!id.Success) continue;
            seen++;
            Assert.That(VoiceTriggerReader.ItemCategoryKey(id.Groups[1].Value), Is.Not.Null, id.Groups[1].Value);
        }
        Assert.That(seen, Is.GreaterThan(40));
    }

    [Test]
    public void SpellBreak_NeedsASpellToHaveBeenBroken()
    {
        var reader = Reader();
        var state = State(out var player, out _);
        var cast = new SpellEvent { ActorId = player.Id, SpellId = "dispel", Success = true };
        Assert.That(reader.Read(Turn(cast), state), Is.Empty, "freeing a possessed body is a moment of its own.");
        Assert.That(reader.Read(Turn(cast, new StatusExpiredEvent { ActorId = player.Id, EntityId = 2, Reason = "dispelled" }), state),
            Is.EqualTo(new[] { "spell_break_used" }));
    }

    [Test]
    public void Region_TheBoundaryIsGreetedOneRunInThree_DeeperRegionsAlways()
    {
        for (int run = 1; run <= 6; run++)
        {
            var reader = Reader();
            reader.Reset(runNumber: run);
            var state = State(out _, out _);
            Assert.That(reader.Read(Turn(), state).Contains("region_first_entry.boundary"), Is.EqualTo(run % 3 == 1), $"run {run}");
            Quiet(reader, state, 4);
            var below = State(out _, out _, depth: 6);
            Assert.That(reader.Read(Turn(), below), Is.EqualTo(new[] { "region_first_entry.dimhalls" }));
        }
    }

    [Test]
    public void WhatTheOrcsAreThereFor_IsNotGivenAway_BeforeFloor3HasToldIt()
    {
        var kept = UnderWarden.Logic.Persistence.PersistentRunState.CreateEmpty();
        string[] Hears()
        {
            var reader = Reader();
            reader.Reset(runNumber: 1);
            var state = State(out _, out var monster, species: "orc", kept: kept);
            var heard = reader.Read(Turn(), state).ToList();
            state.Map.SetVisible(monster.X, monster.Y);
            heard.AddRange(reader.Read(Turn(), state));
            return [.. heard];
        }
        Assert.That(Hears(), Is.Empty);
        kept.Story.MarkTold("floor_3");
        Assert.That(Hears(), Is.EqualTo(new[] { "region_first_entry.boundary", "species_first_sight.orc" }));
    }

    [Test]
    public void Region_WaitsForAQuietTurn()
    {
        var reader = Reader();
        reader.Reset(runNumber: 2);
        var state = State(out _, out var monster, depth: 6);
        state.Map.SetVisible(monster.X, monster.Y);
        Assert.That(reader.Read(Turn(), state), Is.EqualTo(new[] { "species_first_sight.orc_grunt" }));
        Quiet(reader, state, VoiceScheduler.CooldownTurns);
        Assert.That(reader.Read(Turn(), state), Is.EqualTo(new[] { "region_first_entry.dimhalls" }));
    }

    [Test]
    public void PickingUpASavedRun_WhatIsAlreadyThereIsNotNews()
    {
        var reader = Reader();
        var state = State(out _, out var monster, depth: 7);
        state.Map.SetVisible(monster.X, monster.Y);
        reader.Reset(runNumber: 1, resumedFrom: state);
        Assert.That(reader.Read(Turn(), state), Is.Empty);
    }

    [Test]
    public void Reading_NeverTouchesTheGameplayRandomness()
    {
        var reader = Reader();
        var state = State(out var player, out var monster);
        state.Map.SetVisible(monster.X, monster.Y);
        long before = state.Rng.CallCount;
        for (int i = 0; i < 50; i++)
            reader.Read(Turn(new WaitEvent { ActorId = player.Id }, Kill(player, 100 + i)), state);
        Assert.That(state.Rng.CallCount, Is.EqualTo(before));
    }

    [Test]
    public void FirstSight_EmitsSpeciesTypeKey_OncePerSpecies()
    {
        var reader = new VoiceTriggerReader();
        var state = State(out _, out var monster);

        // Out of FOV — no first sight.
        Assert.That(reader.Read(Turn(), state), Is.Empty);

        state.Map.SetVisible(monster.X, monster.Y);
        Assert.That(reader.Read(Turn(), state), Does.Contain("species_first_sight.orc_grunt"));
        Assert.That(reader.Read(Turn(), state), Does.Not.Contain("species_first_sight.orc_grunt"),
            "a species already seen this run does not re-fire.");

        reader.Reset();   // new run
        Assert.That(reader.Read(Turn(), state), Does.Contain("species_first_sight.orc_grunt"),
            "reset re-arms first-sight for a new run.");
    }
}
