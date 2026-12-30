using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// The room runs to every edge and what he needs sits in its corners, cut from the dungeon's own stone. His picture and health top left, the way out top
/// right, his things along the foot under the thumb. Whoever he can strike shows up as a button with that one's face on it.
///
/// The manners are Shattered Pixel Dungeon's: one thin bar, one toolbar, a button that is only there while there is something to press it for, and a
/// second tap on a thing aims it by itself. The drawing and the rest is ours.
/// </summary>
internal sealed partial class Corners : PlayScreen
{
    private const int Slots = 4;
    private Portrait _he = null!;
    private Sketch _plate = null!, _foot = null!;
    private Button _keys = null!, _chart = null!, _boots = null!, _spirit = null!, _satchel = null!, _strike = null!, _seen = null!;
    private readonly Button[] _slots = new Button[Slots];
    private readonly int?[] _what = new int?[Slots];
    private readonly ChartSheet _sheet = new();
    private Draining _blood, _body;
    private Entity? _foe;

    public override float Zoom => 3;
    protected override Vector2 WhereThingsGo() => _satchel.GetGlobalRect().GetCenter();

    protected override void Build()
    {
        var stone = Ink.Frame("slab");
        Button Cut(string icon, Action tapped) { var b = new Button { Picture = Ink.Icon(icon), Stone = stone, Tapped = tapped }; AddChild(b); return b; }

        AddChild(_plate = new Sketch { Paint = PaintPlate });
        AddChild(_he = new Portrait { Of = () => On.SpriteOf(State.ControlledEntity.Id), Tapped = On.Bag });
        _keys = Cut("keys", On.Menu);
        _chart = Cut("chart", () => _sheet.Unroll(State));
        _keys.Times = _chart.Times = 2;
        AddChild(_seen = new Button { Somebody = true, Stone = stone, Times = 2, CountColor = new Color("ff9a7c"), Tapped = () => { if (Foes().FirstOrDefault() is { } f) On.Game.LookAt(OnScreen(Feet(f))); } });
        Words = new Words();
        AddChild(Words);
        AddChild(_foot = new Sketch { Paint = s => s.Stretch(Ink.Frame("slab_down"), new Rect2(Vector2.Zero, s.Size + new Vector2(0, 12)), 9, 9) });
        _boots = Cut("boots", () => On.Game.StartAutoExplore());
        _spirit = Cut("spirit", Spirit);
        for (int i = 0; i < Slots; i++)
        {
            int n = i;
            AddChild(_slots[i] = new Button { Stone = stone, Tapped = () => { if (_what[n] is { } id) Use(id); }, Held = () => { if (_what[n] is { } id) Hold(id); } });
        }
        _satchel = Cut("satchel", On.Bag);
        AddChild(_strike = new Button { Somebody = true, Stone = Ink.Frame("slab_hot"), Tapped = Strike });
        _strike.OutAtOnce(false);
        _seen.OutAtOnce(false);
        AddChild(Speech = new Speech { His = () => On.SpriteOf(State.Player.Id), Look = Speech.Shape.Strip, Place = () => new Vector2(12, Top + 172) });
        AddChild(_sheet);
        _blood.Set(FullOf(State.Player), true);
    }

    protected override void Layout()
    {
        static void Put(Control c, float x, float y, float w, float h) => (c.Position, c.Size) = (new Vector2(x, y).Round(), new Vector2(w, h).Round());
        Put(_he, 8, Top + 8, 144, 144);
        Put(_plate, 0, Top, W, 168);
        Put(_keys, W - 100, Top + 12, 88, 88);
        Put(_chart, W - 196, Top + 12, 88, 88);
        Put(_seen, W - 100, Top + 112, 88, 88);

        float gap = 4, side = Mathf.Min(102, Mathf.Floor((W - 24 - 8 * gap) / 7)), foot = side + 20 + Bottom, y = H - Bottom - side - 10, x = (W - 7 * side - 8 * gap) / 2;
        Put(_foot, 0, H - foot, W, foot);
        foreach (var b in new[] { _boots, _spirit }.Concat(_slots).Append(_satchel))
        {
            if (b == _slots[0] || b == _satchel) x += gap;
            Put(b, x, y, side, side);
            x += side + gap;
        }
        Put(_strike, W - 132, H - foot - 136, 120, 120);
        Put(Words!, 16, H - foot - 140, W - 170, 128);
        Speech.Widest = W - 124;
        Map.PlayerCamera.ClearTop = Top + 40;
        Map.PlayerCamera.ClearBottom = foot;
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
            b.Stone = Ink.Frame(item != null ? "slab" : "slab_down");
            b.Count = item != null && !entries[i].Infinite && entries[i].BadgeCount > 1 ? $"{entries[i].BadgeCount}" : "";
            b.Wait = item != null ? entries[i].CooldownRemaining : 0;
            b.Dim = item != null && !entries[i].Available;
            b.Chosen = item != null && Aim?.Item.Id == item.Id;
            b.QueueRedraw();
        }
        _satchel.Count = entries.Count > Slots ? $"+{entries.Count - Slots}" : "";
        _spirit.Chosen = Reaching || Possessing;
        _satchel.QueueRedraw();
        _spirit.QueueRedraw();

        _blood.Set(FullOf(State.ControlledEntity));
        _body.Set(FullOf(State.Player));
        var foes = Foes().ToList();
        // The one he has been striking stays on the button while it lives. Nobody wants the button to change its mind under the thumb.
        _foe = Aim != null ? foes.FirstOrDefault() : foes.Contains(_foe!) && InReach(_foe!) ? _foe : foes.FirstOrDefault(InReach);
        if (_foe != null) (_strike.Picture, _strike.Times) = (On.SpriteOf(_foe.Id)?.Texture, 3);
        if (_foe != null != _strike.Out) _strike.Out = _foe != null;
        if (foes.Count > 0) { _seen.Picture = On.SpriteOf(foes[0].Id)?.Texture; _seen.Count = $"{foes.Count}"; }
        if (foes.Count > 0 != _seen.Out) _seen.Out = foes.Count > 0;
        _strike.QueueRedraw();
        _seen.QueueRedraw();
        _plate.QueueRedraw();
    }

    private void Strike()
    {
        if (Aim != null) { On.Game.AimAtNearest(); return; }
        if (_foe != null) On.Game.TapSquare(_foe.X, _foe.Y);
    }

    public override void OnExploring(bool on) => _boots.Chosen = on;

    public override void _Process(double delta)
    {
        base._Process(delta);
        if (_blood.Step(delta) | _body.Step(delta)) _plate.QueueRedraw();
        // The face on the button moves when its owner does.
        if (_strike.Out && _foe != null && On.SpriteOf(_foe.Id)?.Texture is { } now && now != _strike.Picture) { _strike.Picture = now; _strike.QueueRedraw(); }
    }

    private void PaintPlate(Sketch s)
    {
        // The bar starts behind the ring.
        var bar = new Rect2(118, 24, Mathf.Min(330, W - 330), 42);
        s.Stretch(Ink.Frame("trough"), bar, 5, 3);
        s.Fill(new Rect2(bar.Position + new Vector2(12, 9), bar.Size - new Vector2(24, 18)), _blood.Is, _blood.Was);
        var who = State.ControlledEntity;
        s.Write($"{Math.Max(0, On.HealthOf(who))}/{who.Get<Fighter>()?.MaxHp}", bar.GetCenter() + new Vector2(16, 10), Ink.Bone, Ink.Plain, Ink.Side.Middle);
        float x = 160;
        if (Possessing)
        {
            var body = new Rect2(150, 72, 200, 27);
            s.Stretch(Ink.Frame("trough"), body, 5, 3);
            s.Fill(new Rect2(body.Position + new Vector2(12, 6), body.Size - new Vector2(24, 12)), _body.Is, _body.Was);
            s.Write("your body", new Vector2(x, 128), Ink.Sky, Ink.Plain);
            return;
        }
        s.Write($"Floor {State.CurrentDepth}", new Vector2(x, 98), Ink.Dust, Ink.Plain);
        x = 160;
        foreach (var (word, bad) in States(who).Take(2)) { s.Write(word, new Vector2(x, 134), bad ? new Color("ff9a7c") : Ink.Leaf, Ink.Plain); x += Ink.Width(word) + 18; }
    }

    public override int? GetItemIdAtGlobalPosition(Vector2 at) { for (int i = 0; i < Slots; i++) if (_slots[i].GetGlobalRect().HasPoint(at)) return _what[i]; return null; }
}
