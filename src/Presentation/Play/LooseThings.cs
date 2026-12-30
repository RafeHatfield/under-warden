using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// No buttons, no boxes: his things lie along the edge of the dark, large, and the thing itself is what you press. The satchel is the bag, the keys are
/// the way out, the chart is the chart. What is in his hand lifts in a brass frame and lights the squares it can reach. One carved beam at the top holds
/// his health, and whoever he fights hangs under it by name.
///
/// The manners are Rogue Wizards': things and not controls, big and bright on the room, and the foe on top. The closer view is part of it.
/// </summary>
internal sealed partial class LooseThings : PlayScreen
{
    private const int Slots = 4;
    private Sketch _dark = null!, _beam = null!, _near = null!;
    private Button _keys = null!, _boots = null!, _spirit = null!, _satchel = null!, _blade = null!, _chart = null!;
    private readonly Button[] _slots = new Button[Slots];
    private readonly int?[] _what = new int?[Slots];
    private readonly ChartSheet _sheet = new();
    private Draining _blood, _theirs, _body;
    private Entity? _foe;
    private Spring _foeShown = new(0);
    private float _titleAge;

    public override float Zoom => 3;
    protected override Vector2 WhereThingsGo() => _satchel.GetGlobalRect().GetCenter();

    /// <summary>A thing lying there, with its number in its own colour over its shoulder.</summary>
    private sealed partial class Loose : Button
    {
        protected override void WriteCount(Vector2 middle) => this.Write(Count, middle + new Vector2(30, -26), CountColor, Ink.Plain, Ink.Side.Middle);
    }

    protected override void Build()
    {
        Button Lay(string? icon, int times, Action tapped) { var b = new Loose { Picture = icon != null ? Ink.Icon(icon) : null, Times = times, Tapped = tapped }; AddChild(b); return b; }

        AddChild(_dark = new Sketch { Paint = PaintDark });
        AddChild(_beam = new Sketch { Paint = PaintBeam });
        AddChild(_near = new Sketch { Paint = s => Charted.Draw(s, State, s.Size / 2, new Vector2(State.ControlledEntity.X, State.ControlledEntity.Y), 6, 84, .9f) });
        _keys = Lay("keys", 3, On.Menu);
        _chart = Lay(null, 3, () => _sheet.Unroll(State));
        Words = new Words { Centered = true, Most = 2 };
        AddChild(Words);
        _blade = Lay(null, 4, On.Bag);
        for (int i = 0; i < Slots; i++)
        {
            int n = i;
            _slots[i] = Lay(null, 3, () => { if (_what[n] is { } id) Use(id); });
            _slots[i].Held = () => { if (_what[n] is { } id) Hold(id); };
        }
        _boots = Lay("boots", 3, () => On.Game.StartAutoExplore());
        _spirit = Lay("spirit", 3, Spirit);
        _satchel = Lay("satchel", 4, On.Bag);
        AddChild(Speech = new Speech { His = () => On.SpriteOf(State.Player.Id), Look = Speech.Shape.Bare, Place = () => new Vector2(8, H - Bottom - 244) });
        AddChild(_sheet);
        _blood.Set(FullOf(State.Player), true);
    }

    protected override void Layout()
    {
        void Put(Control c, float x, float y, float w, float h) => (c.Position, c.Size) = (new Vector2(x - w / 2, y - h / 2).Round(), new Vector2(w, h).Round());
        float foot = H - Bottom;
        Put(_dark, W / 2, H / 2, W, H);
        Put(_beam, W / 2, Top + 100, 420, 200);
        Put(_keys, 56, Top + 60, 104, 112);
        Put(_near, W - 92, Top + 96, 170, 170);
        Put(_chart, W - 92, Top + 96, 170, 170);
        Put(_blade, 68, foot - 84, 132, 150);
        Put(_satchel, W - 70, foot - 82, 136, 144);
        float from = 140, step = (W - 140 - 146) / Slots;
        // They lie in a shallow bow, as a thumb swings.
        for (int i = 0; i < Slots; i++) Put(_slots[i], from + step * (i + .5f), foot - 74 - 10 * Mathf.Sin((i + .5f) / Slots * Mathf.Pi), step, 124);
        Put(_boots, W - 62, foot - 212, 112, 108);
        Put(_spirit, W - 62, foot - 330, 112, 108);
        (Words!.Position, Words.Size) = (new Vector2(130, foot - 236), new Vector2(W - 260, 84));
        Speech.Widest = W - 190;
        Map.PlayerCamera.ClearTop = Top + 60;
        Map.PlayerCamera.ClearBottom = 170 + Bottom;
    }

    protected override void Fill()
    {
        var entries = QuickSlotModel.Build(State);
        for (int i = 0; i < Slots; i++)
        {
            var b = _slots[i];
            var item = i < entries.Count ? State.PlayerInventory?.FindFirst(e => e.Id == entries[i].ItemId) : null;
            _what[i] = item?.Id;
            b.Picture = item != null ? PictureOf(item) : null;
            b.Count = item != null && !entries[i].Infinite && entries[i].BadgeCount > 1 ? $"{entries[i].BadgeCount}" : "";
            b.CountColor = new Color("ffd070");
            b.Wait = item != null ? entries[i].CooldownRemaining : 0;
            b.Dim = item != null && !entries[i].Available;
            b.Chosen = item != null && Aim?.Item.Id == item.Id;
            b.QueueRedraw();
        }
        _blade.Picture = State.Player.Get<Equipment>()?.MainHand is { } held ? PictureOf(held) : null;
        _satchel.Count = entries.Count > Slots ? $"+{entries.Count - Slots}" : "";
        _spirit.Chosen = Reaching || Possessing;
        _blade.QueueRedraw(); _satchel.QueueRedraw(); _spirit.QueueRedraw(); _near.QueueRedraw(); _beam.QueueRedraw();

        _blood.Set(FullOf(State.ControlledEntity));
        _body.Set(FullOf(State.Player));
        var foes = Foes().ToList();
        var foe = foes.Contains(_foe!) && InReach(_foe!) ? _foe : foes.FirstOrDefault();
        if (foe != null && foe != _foe) _theirs.Set(FullOf(foe), true);
        if (foe != null) { _foe = foe; _theirs.Set(FullOf(foe)); }
        else if (_foe != null) _theirs.Set(FullOf(_foe));
        _foeShown.To = foe != null ? 1 : 0;
    }

    public override void OnExploring(bool on) => _boots.Chosen = on;

    public override void _Process(double delta)
    {
        base._Process(delta);
        _titleAge += (float)delta;
        if (_blood.Step(delta) | _theirs.Step(delta) | _body.Step(delta) | _foeShown.Step(delta, 20, .7f)) _beam.QueueRedraw();
        if (_titleAge < 3.2f) _dark.QueueRedraw();
    }

    private void PaintDark(Sketch s)
    {
        // The dark he keeps his things in: it comes up from the foot of the screen in steps, as the lamp's own edge does.
        const int bands = 10;
        float from = H - Bottom - 210, high = (H - from) / bands;
        for (int i = 0; i < bands; i++) s.DrawRect(new Rect2(0, from + i * high, W, high + 1), new Color(Ink.Black, Mathf.Min(.92f, .11f * (i + 1))));
        if (_titleAge is > .3f and < 3.2f)
        {
            float a = Mathf.Clamp((_titleAge - .3f) / .5f, 0, 1) * Mathf.Clamp((3.2f - _titleAge) / .7f, 0, 1);
            s.Write($"Floor {State.CurrentDepth}", new Vector2(W / 2, H * .27f), new Color(Ink.Bone, a), Ink.Title, Ink.Side.Middle);
        }
    }

    private void PaintBeam(Sketch s)
    {
        float middle = s.Size.X / 2;
        var beam = new Rect2(middle - 192, 12, 384, 66);
        s.Stretch(Ink.Frame("lintel"), beam, 18, 9);
        s.Fill(new Rect2(beam.Position + new Vector2(45, 21), new Vector2(294, 24)), _blood.Is, _blood.Was);
        var who = State.ControlledEntity;
        s.Write($"{On.HealthOf(who)}", beam.GetCenter() + new Vector2(0, 10), Ink.Bone, Ink.Plain, Ink.Side.Middle);
        float y = 112;
        if (Possessing) { s.Write($"your body {On.HealthOf(State.Player)}", new Vector2(middle, y), Ink.Sky, Ink.Plain, Ink.Side.Middle); y += 34; }
        else if (string.Join("  ", States(who).Take(2).Select(w => w.Word)) is { Length: > 0 } words) { s.Write(words, new Vector2(middle, y), new Color("ff9a7c"), Ink.Plain, Ink.Side.Middle); y += 34; }
        if (_foe == null || _foeShown.At < .02f) return;
        float a = Mathf.Clamp(_foeShown.At, 0, 1);
        y += (1 - _foeShown.At) * -30;
        s.Write(_foe.Name, new Vector2(middle, y), new Color(new Color("ffb49a"), a), Ink.Plain, Ink.Side.Middle);
        var bar = new Rect2(middle - 99, y + 12, 198, 18);
        s.DrawRect(bar.Grow(3), new Color(Ink.Black, a * .9f));
        if (a > .9f) s.Fill(bar, _theirs.Is, _theirs.Was);
    }

    public override int? GetItemIdAtGlobalPosition(Vector2 at) { for (int i = 0; i < Slots; i++) if (_slots[i].GetGlobalRect().HasPoint(at)) return _what[i]; return null; }
}
