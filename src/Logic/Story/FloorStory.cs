using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Persistence.Namespaces;

namespace UnderWarden.Logic.Story;

/// <summary>
/// When the story piece of a floor is due. Each of the first five floors has one, told the first time a player ever gets there. Every piece has its
/// moment, and where that never comes it is due on the stairs down, so that nobody leaves the floor without it. Once due it stays due until it has
/// been told.
///
/// It only says when. Telling it, and marking it told when it is over, is for whoever shows it. Reading a turn changes nothing in the game.
/// </summary>
public sealed class FloorStory
{
    public const int LastFloor = 5;

    /// <summary>The type of the sign that carries a floor's piece.</summary>
    public const string NoticeType = "notice";

    /// <summary>Turns before the first piece: long enough to have looked round.</summary>
    public const int TurnsToLookRound = 3;

    public static string IdFor(int depth) => $"floor_{depth}";

    private int _depth, _turns;
    private bool _due;

    /// <summary>A new run, or a saved one picked up again.</summary>
    public void Reset() => (_depth, _turns, _due) = (0, 0, false);

    /// <summary>The id of the piece that is due now, or null.</summary>
    public string? Read(TurnResult result, GameState state, StoryData story)
    {
        if (state.CurrentDepth != _depth) (_depth, _turns, _due) = (state.CurrentDepth, 0, false);
        _turns++;
        // On the way down the stairs it is too late to begin.
        if (!state.IsDungeonMode || _depth is < 1 or > LastFloor || story.WasTold(IdFor(_depth)) || result.Events.Any(e => e is DescendEvent)) return null;
        _due = _due || state.PlayerOnStairDown || _depth switch
        {
            1 => _turns >= TurnsToLookRound && !InSight(state).Any(),
            2 => result.Events.Any(e => e is PlayerItemUseEvent { Verb: "read" }),
            3 => InSight(state).Any(m => m.Get<SpeciesTag>()?.TypeId.StartsWith("orc", StringComparison.Ordinal) == true),
            4 => result.Events.Any(e => e is SignpostReadEvent { SignType: NoticeType }),
            _ => false,
        };
        return _due ? IdFor(_depth) : null;
    }

    private static IEnumerable<Entity> InSight(GameState state) =>
        state.Monsters.Where(m => m.Get<Combat.Fighter>()?.IsAlive == true && state.Map.IsVisible(m.X, m.Y));
}
