using UnderWarden.Logic.Core;

namespace UnderWarden.Logic.Content;

/// <summary>
/// When each thing in a turn is shown. The rules decide what happened and in which order; this only says how the showing of it overlaps, so
/// that a turn with three orcs in it doesn't take three times as long to watch. Times are in seconds from the start of the turn.
///
/// Everyone who only walks does so at once. A blow starts when the one before it has landed, not when its striker is back in place. Whoever
/// strikes twice waits for the first blow. A death goes on fading after the player may act again.
/// </summary>
public static class TurnTiming
{
    public const float Step = 0.15f, Out = 0.08f, Blow = 0.16f, Miss = 0.12f, AfterBlow = 0.045f, Heal = 0.08f, Fade = 0.26f;

    /// <param name="Start">when it begins</param>
    /// <param name="Length">how long it moves for</param>
    /// <param name="Beat">when it counts: the blow lands, the number shows, the line is written</param>
    /// <param name="Holds">an effect whose length only the drawing side knows (a spell, a throw). The clock stands still for it.</param>
    public readonly record struct Timed(TurnEvent Event, float Start, float Length, float Beat, bool Holds);

    /// <param name="Total">when the player may act again</param>
    public readonly record struct Score(IReadOnlyList<Timed> Events, float Total);

    /// <param name="speed">1 is normal, less is faster</param>
    public static Score Of(IReadOnlyList<TurnEvent> events, int playerId, float speed = 1f)
    {
        var timed = new List<Timed>(events.Count);
        var busy = new Dictionary<int, float>();
        float now = 0, total = 0, walkFrom = -1, walkTo = 0;

        void Add(TurnEvent e, float start, float length, float beat, bool holds = false) => timed.Add(new(e, start, length, beat, holds));
        float Free(int id, float at) => busy.TryGetValue(id, out var until) && until > at ? until : at;

        foreach (var e in events)
        {
            if (e is MoveEvent)
            {
                if (walkFrom < 0) walkFrom = now;
                float from = Free(e.ActorId, walkFrom), to = from + Step * speed;
                Add(e, from, Step * speed, from);
                busy[e.ActorId] = to;
                walkTo = Math.Max(walkTo, to);
                total = Math.Max(total, to);
                continue;
            }
            bool shown = e is AttackEvent or DeathEvent or HealEvent or SpellEvent or ThrowEvent or StatusAppliedEvent;
            if (shown && walkFrom >= 0) { now = Math.Max(now, walkTo); walkFrom = -1; }

            switch (e)
            {
                case AttackEvent a:
                {
                    float length = (a.Hit ? Blow : Miss) * speed, start = Free(a.ActorId, now), lands = start + (a.Hit ? Out : Miss / 2) * speed;
                    Add(e, start, length, lands);
                    busy[a.ActorId] = start + length;
                    total = Math.Max(total, start + length);
                    now = lands + AfterBlow * speed;
                    break;
                }
                case DeathEvent:
                    Add(e, now, Fade, now);
                    if (e.ActorId == playerId) total = Math.Max(total, now + Fade);
                    break;
                case HealEvent:
                    Add(e, now, Heal * speed, now);
                    now += Heal * speed;
                    break;
                case SpellEvent or ThrowEvent or StatusAppliedEvent:
                    Add(e, now, 0, now, holds: true);
                    break;
                default:
                    Add(e, now, 0, now);
                    break;
            }
            total = Math.Max(total, now);
        }
        // What is written at a moment must be written in the order it happened, whatever else is still moving.
        return new(timed.OrderBy(t => t.Start).ToList(), total);
    }
}
