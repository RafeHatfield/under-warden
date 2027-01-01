using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using FileAccess = Godot.FileAccess;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// The room runs to every edge and what Sasha needs sits in its corners, cut from the dungeon's own stone. Picture and health top left (press the
/// picture for the bag), the way out top right, the bar with everything usable along the foot, under the thumb. Whoever can be struck shows up as a
/// button with that one's face on it.
///
/// The bar is the top of a drawer. Its seven places are always the first row; what doesn't fit lies in rows below it, whose upper edge shows at the
/// foot of the screen, and the tab says how many things are down there. Tap the tab, or stroke the bar upwards, and the drawer rises: the first row
/// stays on top and the others come up under it. A row is only there when something lies in it. They stay the way they were left, in a fight too.
/// The room behind it never moves for the drawer; whoever ends up under it looks out over its rim. A finger resting on a thing lifts it: carry it to another place (over the tab, if its row is still down),
/// or let it go where it is to look at it.
///
/// The manners are Shattered Pixel Dungeon's: one thin bar, one toolbar, a button that is only there while there is something to press it for, and a
/// second tap on a thing aims it by itself. The drawing and the rest is ours.
/// </summary>
internal sealed partial class Corners : PlayScreen
{
    private const int Across = BarOrder.Across, Below = BarOrder.Rows - 1;
    /// <summary>How much of the next row shows while it is down.</summary>
    private const float Peek = 21;

    /// <summary>One place on the bar and what lies there.</summary>
    private sealed partial class Place : Button { public string? Name; public int? Item; }

    /// <summary>The tab on the bar's edge. The arrow points where the bar will go, the number is how many things are still out of sight.</summary>
    private sealed partial class Tab : Button
    {
        public int Hidden; public bool Open;
        protected override void Paint(Vector2 middle, float lift)
        {
            var stone = new Rect2(0, Size.Y - 60, Size.X, 72);
            this.Stretch(Ink.Frame(Down ? "slab_down" : "slab"), stone, 9, 9);
            var at = new Vector2(Hidden > 0 ? Size.X / 2 - 30 : Size.X / 2, Size.Y - 32 + (Down ? 3 : 0)).Snapped(new Vector2(3, 3));
            // An arrow head seven dots across, large, with a dark one under it.
            foreach (var (dy, c) in new[] { (6, Ink.Black), (0, Ink.Brass) })
                for (int i = -3; i <= 3; i++)
                {
                    int up = Open ? 3 - Math.Abs(i) : Math.Abs(i);
                    DrawRect(new Rect2(at + new Vector2(i * 6 - 3, up * 6 - 15 + dy), new Vector2(6, 9)), c);
                }
            if (Hidden > 0) this.Write($"+{Hidden}", at + new Vector2(30, 10), new Color("ffd070"), Ink.Plain);
        }
    }

    /// <summary>A way out, with its name on it: home from somebody else's body, or down the stairs.</summary>
    private sealed partial class Way : Button
    {
        public string Word = "";
        protected override void Paint(Vector2 middle, float lift)
        {
            base.Paint(middle - new Vector2(0, 12), lift);
            this.Write(Word, new Vector2(Size.X / 2, Size.Y - 12), Ink.Sky, Ink.Plain, Ink.Side.Middle);
        }
    }

    private Portrait _portrait = null!;
    private Sketch _plate = null!, _foot = null!, _hand = null!;
    private Button _keys = null!, _chart = null!, _strike = null!, _seen = null!;
    private Way _home = null!, _down = null!;
    private Tab _tab = null!;
    /// <summary>Where the button to strike was a moment ago. A tap that was meant for the one who has just died is nobody's, and doesn't send Sasha walking.</summary>
    private readonly Control _guard = new() { MouseFilter = MouseFilterEnum.Stop, Visible = false };
    private float _guards;
    /// <summary>The rows below the first: a strip of stone each, with its places on it.</summary>
    private readonly Sketch[] _rows = new Sketch[Below];
    private readonly Place[] _places = new Place[BarOrder.Places];
    private readonly ChartSheet _sheet = new();
    private Draining _blood, _body;
    private Entity? _foe;

    private string?[] _seats = new string?[BarOrder.Places];
    /// <summary>How many rows are out, and on their way there.</summary>
    private Spring _out = new(0);
    private bool _sliding, _exploring, _looked;
    private float _slideFrom, _side, _pitch, _front, _t, _nudge, _over;
    private int? _carried;
    private int _outBefore;
    private Vector2 _finger;

    // The screen is made anew on every floor; this outlives it.
    private static BarOrder? _kept;
    private const string KeptIn = "user://bar.txt";
    private static BarOrder Order => _kept ??= BarOrder.Read(FileAccess.FileExists(KeptIn) ? FileAccess.GetFileAsString(KeptIn) : "");
    private static void Keep() { using var f = FileAccess.Open(KeptIn, FileAccess.ModeFlags.Write); f?.StoreString(Order.Write()); }

    public override float Zoom => 3;
    /// <summary>The upper edge of the bar, and of the tab on it.</summary>
    private float _rim, _edge;
    public override float Edge => _edge;

    protected override bool Covers(Vector2 at) => at.Y > _rim || new[] { _tab, _strike, _home, _down }.Any(b => b.Out && new Rect2(b.Position + new Vector2(0, b == _tab ? 30 : 0), b.Size).HasPoint(at));

    /// <summary>On the bar's rim, on both sides of the tab, up to whatever stands on the right.</summary>
    protected override IEnumerable<Vector2> Seats()
    {
        float right = _home.Out ? _home.Position.X : _down.Out ? _down.Position.X : _strike.Out ? _strike.Position.X : W;
        foreach (float x in new[] { 51f, 138, 225, W - 225, W - 138, W - 51 }) if (x + 39 < right) yield return new Vector2(x, _rim - 42);
    }

    protected override void Build()
    {
        var stone = Ink.Frame("slab");
        Button Cut(string icon, Action tapped) { var b = new Button { Picture = Ink.Icon(icon), Stone = stone, Tapped = tapped }; AddChild(b); return b; }

        int run = State.Rng.Seed - State.CurrentDepth * 1_000_003;
        if (run != Order.Run) { Order.Begin(run); Bag.Fresh.Clear(); }

        AddChild(_plate = new Sketch { Paint = PaintPlate });
        AddChild(_portrait = new Portrait { Of = () => On.SpriteOf(State.ControlledEntity.Id), Tapped = On.Bag, New = Bag.Fresh.Count });
        _keys = Cut("keys", On.Menu);
        _chart = Cut("chart", () => _sheet.Unroll(State));
        _keys.Times = _chart.Times = 2;
        AddChild(_seen = new Button { Somebody = true, Stone = stone, Times = 2, CountColor = new Color("ff9a7c"), Tapped = () => { if (Foes().FirstOrDefault() is { } f) On.Game.LookAt(OnScreen(Feet(f))); } });
        Words = new Words();
        AddChild(Words);

        AddChild(_tab = new Tab { Tapped = Toggle, Slid = Slide });
        AddChild(_foot = new Sketch { Paint = Strip, MouseFilter = MouseFilterEnum.Stop });
        for (int r = 0; r < Below; r++) AddChild(_rows[r] = new Sketch { Paint = Strip, MouseFilter = MouseFilterEnum.Stop });
        for (int i = 0; i < _places.Length; i++)
        {
            int n = i;
            var p = _places[i] = new Place { Stone = stone, Tapped = () => Press(n), Held = () => Look(n), Slid = Slide, Carried = at => Carry(n, at), Dropped = Drop };
            (i < Across ? _foot : _rows[i / Across - 1]).AddChild(p);
        }
        AddChild(_guard);
        // Whoever goes on tapping is still fighting in their head.
        _guard.GuiInput += e => { if (e is InputEventMouseButton { Pressed: true } or InputEventScreenTouch { Pressed: true }) _guards = .7f; };
        AddChild(_strike = new Button { Somebody = true, Stone = Ink.Frame("slab_hot"), Tapped = Strike });
        AddChild(_down = new Way { Word = "go down", Picture = Ink.Icon("steps"), Times = 3, Stone = Ink.Frame("slab_hot"), Tapped = () => On.Game.TapSquare(State.Player.X, State.Player.Y) });
        AddChild(_home = new Way { Word = "go back", Somebody = true, Times = 2, Stone = Ink.Frame("slab_hot"), Tapped = Spirit });
        foreach (var b in new[] { _strike, _home, _down, _seen }) b.OutAtOnce(false);
        AddChild(_hand = new Sketch { Paint = PaintHand });
        AddChild(Speech = new Speech { Sasha = () => On.SpriteOf(State.Player.Id), Place = () => new Vector2(12, Top + 172), Below = () => Words!.Position.Y - 6, Hides = Hidden });
        AddChild(_sheet);
        _blood.Set(FullOf(State.Player), true);
        _out = new Spring(Order.Out);
    }

    private static void Strip(Sketch s) => s.Stretch(Ink.Frame("slab_down"), new Rect2(Vector2.Zero, s.Size + new Vector2(0, 90)), 9, 9);

    private static void Put(Control c, float x, float y, float w, float h) => (c.Position, c.Size) = (new Vector2(x, y).Round(), new Vector2(w, h).Round());

    protected override void Layout()
    {
        Put(_portrait, 8, Top + 8, 144, 144);
        Put(_plate, 0, Top, W, 168);
        Put(_keys, W - 100, Top + 12, 88, 88);
        Put(_chart, W - 196, Top + 12, 88, 88);
        Put(_seen, W - 100, Top + 112, 88, 88);
        Put(_hand, 0, 0, W, H);

        const float gap = 4;
        _side = Mathf.Min(102, Mathf.Floor((W - 16 - (Across - 1) * gap) / Across));
        _pitch = _side + 8;
        _front = H - Mathf.Max(Bottom, Peek) - _pitch - 3;
        float x0 = (W - Across * _side - (Across - 1) * gap) / 2;
        _foot.Size = new Vector2(W, _pitch);
        for (int i = 0; i < _places.Length; i++) Put(_places[i], x0 + i % Across * (_side + gap), 6, _side, _side);
        foreach (var r in _rows) r.Size = new Vector2(W, _pitch);
        Speech.Widest = W - 124;
        // The room is framed for the drawer when it is down, and stays there.
        (Map.PlayerCamera.ClearTop, Map.PlayerCamera.ClearBottom) = (Top + 40, H - _front);
        Rise();
    }

    /// <summary>The whole drawer in one piece, and everything that stands on it.</summary>
    private void Rise()
    {
        // When the last row is up there is nothing left to show below it.
        float last = Mathf.Clamp(_out.At - (Furthest - 1), 0, 1), edge = Mathf.Round(_front - _pitch * _out.At + (Mathf.Max(Bottom, Peek) - Bottom) * last);
        _foot.Position = new Vector2(0, edge);
        for (int r = 0; r < Below; r++)
        {
            _rows[r].Position = new Vector2(0, edge + _pitch * (r + 1));
            _rows[r].Visible = r < Furthest;
            // Still down: in the shade.
            float up = Mathf.Clamp(_out.At - r, 0, 1);
            _rows[r].Modulate = Colors.White.Darkened(.55f * (1 - up));
        }
        Put(_tab, W / 2 - 90, edge - 51 - 30, 180, 90);
        Put(_strike, W - 132, edge - 136, 120, 120);
        Put(_guard, W - 132, edge - 136, 120, 120);
        Put(_home, _strike.Out ? W - 300 : W - 168, edge - 136, 156, 120);
        Put(_down, W - 168, edge - 136, 156, 120);
        Put(Words!, 16, edge - (_looked ? 90 : 54) - 128, W - (_home.Out ? _strike.Out ? 330 : 196 : _down.Out ? 196 : 170), 128);
        Board.Foot = _edge = edge - 60;
        _rim = edge;
    }

    // ── what lies where ──────────────────────────────────────────────────────────────

    protected override void Fill()
    {
        var things = BarOrder.Name(State);
        _seats = Order.Seat(things.Select(t => t.Name).Prepend(BarOrder.Spirit).Prepend(BarOrder.Boots));
        for (int i = 0; i < _places.Length; i++)
        {
            var p = _places[i];
            (p.Name, p.Item, p.Count, p.Wait, p.Dim, p.Chosen) = (_seats[i], null, "", 0, false, false);
            switch (p.Name)
            {
                case null: p.Picture = null; break;
                case BarOrder.Boots: (p.Picture, p.Chosen) = (Ink.Icon("boots"), _exploring); break;
                case BarOrder.Spirit: (p.Picture, p.Chosen) = (Ink.Icon("spirit"), Reaching || Possessing); break;
                default:
                    var e = things.First(t => t.Name == p.Name).Entry;
                    if (State.PlayerInventory?.FindFirst(t => t.Id == e.ItemId) is not { } item) { p.Picture = null; break; }
                    (p.Item, p.Picture, p.Wait, p.Dim, p.Chosen) = (item.Id, PictureOf(item), e.CooldownRemaining, !e.Available, Aim?.Item.Id == item.Id);
                    p.Count = !e.Infinite && e.BadgeCount > 1 ? $"{e.BadgeCount}" : "";
                    break;
            }
            p.Stone = Ink.Frame(p.Picture != null ? "slab" : "slab_down");
            p.QueueRedraw();
        }
        Count();
        _portrait.New = Bag.Fresh.Count;

        _blood.Set(FullOf(State.ControlledEntity));
        _body.Set(FullOf(State.Player));
        var foes = Foes().ToList();
        // The one being struck stays on the button while it lives. Nobody wants the button to change its mind under the thumb.
        _foe = Aim != null ? foes.FirstOrDefault() : foes.Contains(_foe!) && InReach(_foe!) ? _foe : foes.FirstOrDefault(InReach);
        if (_foe != null) (_strike.Picture, _strike.Times) = (On.SpriteOf(_foe.Id)?.Texture, 3);
        if (_foe != null || Possessing) Board.Away();
        if (_foe != null != _strike.Out) { _strike.Out = _foe != null; if (!_strike.Out) _guards = .7f; }
        if (Possessing) _home.Picture = On.SpriteOf(State.Player.Id)?.Texture;
        if (Possessing != _home.Out) _home.Out = Possessing;
        if (foes.Count > 0) { _seen.Picture = On.SpriteOf(foes[0].Id)?.Texture; _seen.Count = $"{foes.Count}"; }
        if (foes.Count > 0 != _seen.Out) _seen.Out = foes.Count > 0;
        foreach (var b in new[] { _strike, _home, _seen }) b.QueueRedraw();
        _plate.QueueRedraw();
        Rise();
    }

    /// <summary>The last row that has something in it, counted from the first (0).</summary>
    private int Needed => Array.FindLastIndex(_seats, s => s != null) / Across;
    /// <summary>As far as the rows go: as far as there are things, and always one, so that there is somewhere to put something away.</summary>
    private int Furthest => Mathf.Clamp(_carried != null ? Needed + (_seats.Skip(Needed * Across).Take(Across).All(s => s != null) ? 1 : 0) : Needed, 1, Below);

    private void Count()
    {
        int seen = (Mathf.RoundToInt(_out.To) + 1) * Across;
        // Only what is carried is counted. A +1 beside empty places, on the first floor, would be a riddle.
        (_tab.Hidden, _tab.Open) = (_seats.Skip(seen).Count(s => s is not (null or BarOrder.Spirit)), seen > Needed * Across && _out.To > .5f);
        _tab.QueueRedraw();
    }

    protected override Vector2 WhereItGoes(Entity thing) => Spot(thing).GetGlobalRect().GetCenter();

    /// <summary>Where a thing is to be found now: its place, or the tab if its row is down, or the bag at the portrait's rim if it isn't for the bar.</summary>
    private Button Spot(Entity thing)
    {
        int at = Array.FindIndex(_places, p => p.Item == thing.Id);
        return at < 0 ? _portrait : at / Across > Mathf.RoundToInt(_out.To) ? _tab : _places[at];
    }

    protected override void Lands(Entity thing)
    {
        Fill();
        var spot = Spot(thing);
        if (spot == _portrait) { Bag.Fresh.Add(thing.Id); _portrait.New = Bag.Fresh.Count; _portrait.Hop(); }
        else spot.Jump();
    }

    private void Press(int n)
    {
        // The edge of a row that is still down.
        if (IsDown(n)) { Toggle(); return; }
        var p = _places[n];
        if (p.Name == BarOrder.Boots) On.Game.StartAutoExplore();
        else if (p.Name == BarOrder.Spirit) Spirit();
        else if (p.Item is { } id) Use(id);
    }

    private bool IsDown(int n) => n / Across > Mathf.RoundToInt(_out.To);

    private void Look(int n)
    {
        if (IsDown(n)) { Toggle(); return; }
        var p = _places[n];
        if (p.Item is { } id) Hold(id);
        else if (Caption(p) is { } says) Words!.Add(says, Ink.Bone);
    }

    private static string? Caption(Place p) => p.Name switch { BarOrder.Boots => "Explore", BarOrder.Spirit => "Slip into a monster's body", _ => null };

    // ── the rows ────────────────────────────────────────────────────────────────────

    /// <summary>All of it up, or, if it is, all of it down.</summary>
    private void Toggle() => Set(_out.To > Furthest - .5f ? 0 : Furthest);

    private void Set(int rows)
    {
        _out.To = rows;
        if (rows > 0) Order.Known = true;
        Order.Out = rows;
        Keep();
        Count();
    }

    /// <summary>A stroke on the bar or its tab: the rows go with the finger, and on to the next whole one when it lifts.</summary>
    private void Slide(Vector2 far, bool over)
    {
        if (!_sliding) (_sliding, _slideFrom) = (true, _out.At);
        float at = _slideFrom - far.Y / _pitch, most = Furthest;
        // It gives a little past the end.
        at = at > most ? most + (1 - 1 / (1 + (at - most))) * .3f : Mathf.Max(0, at);
        (_out.At, _out.Speed) = (at, 0);
        if (!over) { _out.To = at; return; }
        _sliding = false;
        Set(Mathf.Clamp(at > _slideFrom ? Mathf.CeilToInt(at - .25f) : Mathf.FloorToInt(at + .25f), 0, Furthest));
    }

    /// <summary>How many people stand under a part of the glass.</summary>
    private int Hidden(Rect2 glass) => State.AliveMonsters.Where(m => State.Map.IsVisible(m.X, m.Y)).Append(State.Player)
        .Count(who => glass.Intersects(new Rect2(OnScreen(Feet(who)) - new Vector2(36, 100), new Vector2(72, 100))));

    // ── putting things in order ──────────────────────────────────────────────────────

    private void Carry(int n, Vector2 at)
    {
        if (_places[n].Picture == null || _carried == null && IsDown(n)) return;
        if (_carried == null)
        {
            _outBefore = Mathf.RoundToInt(_out.To);
            _carried = n;
            _places[n].Away = true;
            _places[n].QueueRedraw();
            _over = 0;
        }
        _finger = at;
    }

    private void Drop(Vector2 at)
    {
        if (_carried is not { } from) return;
        // Let go on the tab: put away, in the first empty place below.
        int? to = Under(at) ?? (OverTab(at) && Array.FindIndex(_seats, Across, s => s == null) is >= 0 and var free ? free : null);
        _carried = null;
        _places[from].Away = false;
        if (to is { } t && t != from)
        {
            Order.Move(_seats, from, t);
            Order.Known = true;
        }
        Set(_outBefore);
        Fill();
        _places[to ?? from].Jump();
        if (to is { } gone && gone / Across > _outBefore) _tab.Jump();
    }

    private bool OverTab(Vector2 at) => _tab.GetGlobalRect().Grow(12).HasPoint(at);

    /// <summary>A thing held over the tab brings the next row up, so that it can go anywhere.</summary>
    private void Hover(float delta)
    {
        if (_carried == null || !OverTab(_finger) || Mathf.RoundToInt(_out.To) >= Furthest) { _over = 0; return; }
        if ((_over += delta) < .22f) return;
        _over = -.25f;
        _out.To = Mathf.RoundToInt(_out.To) + 1;
        _tab.Jump();
        Count();
    }

    private int? Under(Vector2 at)
    {
        int rows = Mathf.RoundToInt(_out.To);
        for (int i = 0; i < (rows + 1) * Across && i < _places.Length; i++) if (_places[i].GetGlobalRect().Grow(4).HasPoint(at)) return i;
        return null;
    }

    private void PaintHand(Sketch s)
    {
        if (_carried is { } n && _places[n].Picture is { } picture)
        {
            if (Under(_finger) is null && OverTab(_finger)) s.Stretch(Ink.Frame("bracket"), new Rect2(_tab.GlobalPosition + new Vector2(0, 30), new Vector2(_tab.Size.X, 60)).Grow(3 + 3 * Mathf.Sin(_t * 7)), 7, 7);
            if (Under(_finger) is { } to) s.Stretch(Ink.Frame("bracket"), _places[to].GetGlobalRect().Grow(3 + 3 * Mathf.Sin(_t * 7)), 7, 7);
            s.Thing(picture, _finger - new Vector2(0, 58), 4);
            return;
        }
        // Loose under a finger that hasn't moved yet: what it is.
        if (_places.FirstOrDefault(p => p.IsLoose && p.Picture != null && !IsDown(Array.IndexOf(_places, p))) is not { } held) return;
        string name = Caption(held) ?? (State.PlayerInventory?.FindFirst(i => i.Id == held.Item) is { } item ? NameOf(item) : "");
        float half = Ink.Width(name) / 2 + 14;
        var at = held.GetGlobalRect();
        var foot = new Vector2(Mathf.Clamp(at.GetCenter().X, half + 6, W - half - 6), at.Position.Y - 60);
        s.Stretch(Ink.Frame("slab"), new Rect2(foot - new Vector2(half, 33), new Vector2(2 * half, 48)), 9, 9);
        s.Write(name, foot, Ink.Bone, Ink.Plain, Ink.Side.Middle);
    }

    // ── the rest ────────────────────────────────────────────────────────────────────

    private void Strike()
    {
        if (Aim != null) { On.Game.AimAtNearest(); return; }
        if (_foe != null) On.Game.TapSquare(_foe.X, _foe.Y);
    }

    public override void OnExploring(bool on) { base.OnExploring(on); _exploring = on; Fill(); }

    public override void _Process(double delta)
    {
        base._Process(delta);
        _t += (float)delta;
        if (_blood.Step(delta) | _body.Step(delta)) _plate.QueueRedraw();
        // The face on the button moves when its owner does.
        if (_strike.Out && _foe != null && On.SpriteOf(_foe.Id)?.Texture is { } now && now != _strike.Picture) { _strike.Picture = now; _strike.QueueRedraw(); }
        Hover((float)delta);
        _guard.Visible = !_strike.Out && (_guards -= (float)delta) > 0;
        // On the stairs, with nobody to fight, the way down is offered where the thumb is. Not at once after a fight: that thumb means the enemy.
        bool stairs = State.PlayerOnStairDown && _foe == null && !Possessing && !_exploring && _guards <= 0 && !Tells;
        if (stairs != _down.Out) { _down.Out = stairs; _down.QueueRedraw(); Rise(); }
        // The words make room for the faces on the rim.
        if (_out.Step(_sliding ? 0 : delta, 24, .72f) || _sliding || Looked != _looked) { _looked = Looked; Rise(); }
        _hand.QueueRedraw();
        // Until the rows have been out once, the tab draws the eye when there is something behind it that would help now.
        if (Order.Known || _tab.Open || !Foes().Any(f => PossessionSystem.IsValidTarget(f, State.Player, State)) || (_nudge += (float)delta) < 1.8f) return;
        _nudge = 0;
        _tab.Jump();
    }

    private void PaintPlate(Sketch s)
    {
        // The bar starts behind the ring.
        var bar = new Rect2(118, 24, Mathf.Min(330, W - 330), 42);
        s.Stretch(Ink.Frame("trough"), bar, 5, 3);
        s.Fill(new Rect2(bar.Position + new Vector2(12, 9), bar.Size - new Vector2(24, 18)), _blood.Is, _blood.Was);
        var who = State.ControlledEntity;
        s.Write($"{Math.Max(0, On.HealthOf(who))}/{who.Get<Fighter>()?.MaxHp}", bar.GetCenter() + new Vector2(16, 10), Ink.Bone, Ink.Plain, Ink.Side.Middle);
        float x = 172;
        if (Possessing)
        {
            var body = new Rect2(162, 72, 200, 27);
            s.Stretch(Ink.Frame("trough"), body, 5, 3);
            s.Fill(new Rect2(body.Position + new Vector2(12, 6), body.Size - new Vector2(24, 12)), _body.Is, _body.Was);
            s.Write("your body", new Vector2(x, 128), Ink.Sky, Ink.Plain);
            return;
        }
        s.Write($"Floor {State.CurrentDepth}", new Vector2(x, 98), Ink.Dust, Ink.Plain);
        foreach (var (word, bad) in States(who).Take(2)) { s.Write(word, new Vector2(x, 134), bad ? new Color("ff9a7c") : Ink.Leaf, Ink.Plain); x += Ink.Width(word) + 18; }
    }

    // A finger on a place is the place's own business, and a resting mouse looks at what is under it.
    public override int? GetItemIdAtGlobalPosition(Vector2 at) => Under(at) is { } n ? _places[n].Item : null;
}
