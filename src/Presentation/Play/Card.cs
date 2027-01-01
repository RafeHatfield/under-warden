using Godot;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Presentation.Play;

/// <summary>What can be done with a thing.</summary>
public enum Deed { Use, Throw, Drop, Wear, TakeOff }

/// <summary>
/// A slab that says what something is, held up while the finger's question is still warm. For one of Sasha's own things it stands over the bar and has a
/// key for each thing that can be done with it. For something in the room it stands where it doesn't cover what was asked about. A tap beside it puts it away.
/// </summary>
internal sealed partial class Card : Sheet
{
    private Facts? _facts;
    private readonly List<Key> _keys = new();
    private Rect2 _slab;
    private Vector2? _about;
    /// <summary>The lowest it may stand: the upper edge of whatever lies along the foot of the screen.</summary>
    public Func<float> Foot = () => 0;

    public Card() { ClosesBeside = true; }

    /// <summary>Something in the room, asked about at this spot of the glass.</summary>
    public void Tell(Facts facts, Vector2? about) => Raise(facts, about, []);

    /// <summary>One of Sasha's things, and what can be done with it. The first deed is the likely one.</summary>
    public void Offer(Facts facts, IEnumerable<(string Word, Action Do)> deeds) => Raise(facts, null, deeds);

    private void Raise(Facts facts, Vector2? about, IEnumerable<(string Word, Action Do)> deeds)
    {
        (_facts, _about) = (facts, about);
        foreach (var k in _keys) k.SafeFree();
        _keys.Clear();
        foreach (var (word, act) in deeds)
        {
            var key = new Key { Word = word, Warm = _keys.Count == 0, Tapped = () => { Close(); act(); } };
            Body.AddChild(key);
            _keys.Add(key);
        }
        Dark = _keys.Count > 0 ? .5f : .25f;
        Open();
    }

    protected override void Layout()
    {
        if (_facts == null) return;
        const float side = 24, pad = 27;
        float wide = Mathf.Min(W - 2 * side, 760), high = _facts.Height(wide - 2 * pad) + 2 * pad + (_keys.Count > 0 ? 88 + 18 : 0);
        float foot = Mathf.Min(Foot(), H - Bottom - 24), x = (W - wide) / 2, y = foot - high;
        // Rather over the bar than anywhere, but not on top of what was asked about.
        if (_about is { } spot && spot.Y > y - 60) y = spot.Y - 130 - high > Top + 24 ? spot.Y - 130 - high : Mathf.Min(spot.Y + 70, foot - high);
        _slab = new Rect2(new Vector2(x, y).Round(), new Vector2(wide, high).Round());
        if (_keys.Count == 0) return;
        float gap = 12, each = (wide - 2 * pad - gap * (_keys.Count - 1)) / _keys.Count;
        for (int i = 0; i < _keys.Count; i++) Put(_keys[i], x + pad + i * (each + gap), _slab.End.Y - pad - 88, each, 88);
    }

    protected override void Paint(Sketch on)
    {
        if (_facts == null) return;
        on.Stretch(Ink.Frame("slab"), _slab, 9, 9);
        _facts.Paint(on, _slab.Position + new Vector2(27, 27), _slab.Size.X - 54);
    }

    /// <summary>What can be done with one of Sasha's things, in words that fit it.</summary>
    public static IEnumerable<(Deed Deed, string Word)> Deeds(Entity item, bool worn)
    {
        var gear = item.Get<Logic.Combat.Equippable>();
        // One that is only good for throwing.
        if (item.Get<Logic.Combat.Consumable>()?.IsPotion == true && item.Get<Logic.Combat.SpellEffect>()?.Targeting is Logic.Combat.TargetingMode.SingleTarget or Logic.Combat.TargetingMode.Location)
        {
            yield return (Deed.Use, "Throw");
            yield return (Deed.Drop, "Drop");
            yield break;
        }
        if (worn) yield return (Deed.TakeOff, gear?.IsWeapon == true ? "Put away" : "Take off");
        else if (gear != null) yield return (Deed.Wear, gear.IsWeapon ? "Wield" : "Wear");
        else if (Logic.Knowledge.ItemInspectView.From(item).Category is not "Item" and var kind) yield return (Deed.Use, kind switch { "Potion" => "Drink", "Scroll" => "Read", _ => "Use" });
        yield return (Deed.Throw, "Throw");
        yield return (Deed.Drop, "Drop");
    }
}
