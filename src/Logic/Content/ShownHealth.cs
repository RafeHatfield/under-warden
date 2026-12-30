using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Logic.Content;

/// <summary>
/// The health the screen says someone has. The rules have settled a whole turn before any of it is shown, so a bar that asked the fighter fell
/// before the blow had landed. This follows what has been shown so far (Apply, at each beat) and is squared with the truth when the turn is
/// over (Settle), so a kind of damage that nobody told it about is late, and never wrong.
/// </summary>
public sealed class ShownHealth
{
    private readonly Dictionary<int, int> _hp = new();

    public int Of(Entity who)
    {
        int real = who.Get<Fighter>()?.Hp ?? 0;
        return _hp.TryGetValue(who.Id, out int shown) ? shown : real;
    }

    /// <summary>One thing in the turn has been shown. Returns whom it hurt or healed and by how much (hurt is below zero), or null.</summary>
    public (int Id, int Change)? Apply(TurnEvent e)
    {
        (int Id, int Change)? change = e switch
        {
            AttackEvent { Hit: true } a                     => (a.TargetId, -a.Damage),
            DotDamageEvent d                                => (d.EntityId, -d.Damage),
            ThrowEvent { Hit: true, TargetEntityId: { } id } t => (id, -t.Damage),
            SpellEvent { TargetId: { } id, Damage: > 0 } s  => (id, -s.Damage),
            HealEvent h                                     => (h.ActorId, h.AmountHealed),
            HotHealEvent h                                  => (h.EntityId, h.Amount),
            _ => null,
        };
        if (change is not { } c || c.Change == 0) return null;
        if (_hp.TryGetValue(c.Id, out int was)) _hp[c.Id] = Math.Max(0, was + c.Change);
        return c;
    }

    public void Settle(GameState state)
    {
        _hp.Clear();
        Note(state.Player);
        foreach (var m in state.AliveMonsters) Note(m);

        void Note(Entity e) { if (e.Get<Fighter>() is { } f) _hp[e.Id] = f.Hp; }
    }
}
