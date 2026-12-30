using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Map;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// The whole glass is the dungeon, and everything Sasha owns is where somebody with such a cape would have it: inside.
///
/// Press Sasha, or the hem at the foot of the screen, and the cape sweeps open under the thumb. Slide to a thing and let go, in one movement, or let
/// go at once and it stays open. Pull a thing out of the cape and drop it on whoever it is meant for: Sasha, a monster, a square. Pull the spirit
/// out of Sasha onto a monster to be in it. Rest a finger on the floor to be followed. Tap the dark to go and see what is there.
///
/// Health is a ring at the feet of whoever has it. When it has been lost and still matters, the carved beam comes down with the number on it. The
/// healing potion sticks out of the hem, because a fight is no time to look for it. What is said stands in the dark under the room, with no box.
/// </summary>
internal sealed partial class Cape : PlayScreen
{
    private ColorRect _cloth = null!;
    private Sketch _things = null!, _over = null!;
    private Rings _rings = null!;
    private readonly ChartSheet _sheet = new();
    private Spring _open = new(0), _title = new(1);
    private float _t, _titleAge;

    private Sketch _dark = null!, _beam = null!;
    private Loose _draught = null!;
    private int? _heals;
    private Draining _blood;
    private Spring _beamShown = new(0);
    private float _sinceHurt = 99;

    /// <summary>One thing pinned in the lining.</summary>
    private sealed class Pin
    {
        public int? Item; public string Name = "", Note = "", Count = ""; public Texture2D? Picture; public Action? Do; public bool Dim, Gear; public int Wait;
        public Vector2 At; public Spring Out = new(0), Picked = new(0);
    }
    private List<Pin> _pins = new();
    private Pin? _under;
    /// <summary>He has slid off a thing onto bare cloth: it comes along under the thumb until the thumb is on another one.</summary>
    private Pin? _along;

    private enum Finger { None, Slides, Carries, Pulls, Leads }
    private Finger _finger;
    private Vector2 _thumb, _came;
    private Pin? _carried;
    private float _pressed;
    private bool _onHim, _wasOpen;
    private Spring _lift = new(0);

    public override float Zoom => 3;
    protected override Vector2 WhereItGoes(Entity thing) => OnScreen(Feet(State.Player) - new Vector2(0, 14));

    protected override void Build()
    {
        _rings = new Rings(On);
        On.GameView.AddChild(_rings);
        On.GameView.MoveChild(_rings, On.GameView.GetNode("EntityLayer").GetIndex());
        AddChild(_dark = new Sketch { Paint = PaintDark });
        // Behind the cloth: its foot is tucked into the hem, and the cape covers it when it opens.
        AddChild(_draught = new Loose { Times = 4, CountColor = new Color("ffd070"), Tapped = Heal });
        _draught.Held = () => { if (_heals is { } id) Hold(id); };
        _draught.OutAtOnce(false);
        _cloth = new ColorRect { MouseFilter = MouseFilterEnum.Ignore, Material = new ShaderMaterial { Shader = GD.Load<Shader>("res://src/Presentation/Play/cape.gdshader") } };
        AddChild(_cloth);
        AddChild(_things = new Sketch { Paint = PaintThings });
        Words = new Words { Most = 2 };
        AddChild(Words);
        AddChild(_over = new Sketch { Paint = PaintOver });
        AddChild(Speech = new Speech { His = () => On.SpriteOf(State.Player.Id), Look = Speech.Shape.Bare, Place = () => new Vector2(8, H - Bottom - 152) });
        AddChild(_beam = new Sketch { Paint = PaintHealth });
        _blood.Set(FullOf(State.ControlledEntity), true);
        AddChild(_sheet);
    }

    public override void _ExitTree() { base._ExitTree(); if (IsInstanceValid(_rings)) _rings.SafeFree(); }

    protected override void Layout()
    {
        foreach (var c in new Control[] { _dark, _things, _over }) (c.Position, c.Size) = (Vector2.Zero, Size);
        (Words!.Position, Words.Size) = (new Vector2(88, H - Bottom - 140), new Vector2(W - 88 - 136, 84));
        (_beam.Position, _beam.Size) = (new Vector2(W / 2 - 210, Top), new Vector2(420, 130));
        (_draught.Position, _draught.Size) = (new Vector2(W - 132, H - Bottom - 134), new Vector2(120, 134));
        ((ShaderMaterial)_cloth.Material).SetShaderParameter("size", Size);
        _cloth.Position = new Vector2(0, -1);       // measured again in the next frame
        ((ShaderMaterial)_cloth.Material).SetShaderParameter("foot", Bottom);
        Board.Foot = H - Bottom - 160;
        Speech.Widest = W - 60;
        Map.PlayerCamera.ClearTop = Top;
        Map.PlayerCamera.ClearBottom = Bottom + 160;
        Pin_();
    }

    // ── what is in it ────────────────────────────────────────────────────────────────

    protected override void Fill()
    {
        Pin_();
        float full = FullOf(State.ControlledEntity);
        if (full < _blood.Is - .001f) _sinceHurt = 0;
        _blood.Set(full);
        // Only one that is known for what it is, or its place here would give it away.
        var (entry, potion) = QuickSlotModel.Build(State).Select(e => (e, Item: State.PlayerInventory?.FindFirst(i => i.Id == e.ItemId)))
            .FirstOrDefault(p => p.Item?.Get<Consumable>()?.IsHealing == true && Known(p.Item));
        _heals = potion?.Id;
        if (potion != null) (_draught.Picture, _draught.Count, _draught.Wait, _draught.Dim) = (PictureOf(potion), entry.BadgeCount > 1 ? $"{entry.BadgeCount}" : "", entry.CooldownRemaining, !entry.Available);
        _draught.Out = potion != null && !Possessing && Aim == null;
        _draught.QueueRedraw();
    }

    private bool Known(Entity item) => item.Get<IdentifiableItem>() is not { } known || NameOf(item) == known.IdentifiedName;

    /// <summary>The potion in the hem. It is so near the thumb that it is not drunk for nothing.</summary>
    private void Heal()
    {
        if (_heals is not { } id) return;
        if (On.HealthOf(State.Player) >= State.Player.Get<Fighter>()!.MaxHp) { Words!.Add("You aren't hurt.", Ink.Bone); return; }
        _draught.Jump();
        Use(id);
    }

    private void Pin_()
    {
        var was = _pins.ToDictionary(p => p.Name + p.Item, p => p);
        var pins = new List<Pin>();
        foreach (var e in QuickSlotModel.Build(State))
        {
            if (State.PlayerInventory?.FindFirst(i => i.Id == e.ItemId) is not { } item) continue;
            pins.Add(new Pin
            {
                Item = item.Id, Name = NameOf(item), Picture = PictureOf(item), Count = !e.Infinite && e.BadgeCount > 1 ? $"{e.BadgeCount}" : "", Dim = !e.Available, Wait = e.CooldownRemaining,
                Note = !e.Available ? "not yet" : item.Get<SpellEffect>() is { Targeting: TargetingMode.SingleTarget or TargetingMode.Location or TargetingMode.Portal } ? "let go to aim, or pull it onto someone"
                    : item.Get<WandComponent>() != null ? "let go to use it" : item.Get<SpellEffect>() != null && item.Get<Consumable>() == null ? "let go to read it" : "let go to drink, or pull it out to throw",
                Do = () => Use(item.Id),
            });
        }
        int usable = pins.Count;
        pins.Add(new Pin { Name = "Chart", Picture = Ink.Icon("chart"), Do = () => _sheet.Unroll(State) });
        pins.Add(new Pin { Name = "Bag and gear", Picture = Ink.Icon("satchel"), Do = On.Bag });
        pins.Add(new Pin { Name = "What was said", Picture = Ink.Icon("letter"), Do = On.Log });
        pins.Add(new Pin { Name = "The way out", Picture = Ink.Icon("keys"), Do = On.Menu });

        // Rows from the foot up: what he is, then what he uses. The nearest row to the thumb is the one used most.
        float foot = H - Bottom, step = Mathf.Min(142, (W - 40) / 5);
        var rows = new List<List<Pin>>();
        for (int i = 0; i < usable; i += 5) rows.Add(pins.Skip(i).Take(Math.Min(5, usable - i)).ToList());
        rows.Add(pins.Skip(usable).ToList());
        for (int r = 0; r < rows.Count; r++)
        {
            float y = foot - 96 - 138 * (rows.Count - 1 - r);
            for (int i = 0; i < rows[r].Count; i++)
            {
                float off = i - (rows[r].Count - 1) / 2f;
                rows[r][i].At = new Vector2(W / 2 + off * step, y - 16 + 7 * off * off);
                rows[r][i].Gear = r == rows.Count - 1;
            }
        }
        foreach (var p in pins) if (was.TryGetValue(p.Name + p.Item, out var old)) (p.Out, p.Picked) = (old.Out, old.Picked);
        if (_under != null) _under = pins.FirstOrDefault(p => p.Name == _under.Name && p.Item == _under.Item);
        if (_along != null) _along = pins.FirstOrDefault(p => p.Item == _along.Item);
        _pins = pins;
    }

    // ── the finger ──────────────────────────────────────────────────────────────────

    private bool Opened => _open.To > .5f;

    private void SetOpen(bool on)
    {
        if (on == Opened) return;
        _open.To = on ? 1 : 0;
        Speech.Waits = on;
        if (on) { Speech.Hush(); _open.Speed = 5; }
        else _under = null;
        _along = null;
    }

    private bool OnHim(Vector2 at)
    {
        var he = OnScreen(Feet(State.ControlledEntity) - new Vector2(0, 18));
        var (x, y) = SquareAt(at);
        if (Foes().Any(f => f.X == x && f.Y == y)) return false;
        return Mathf.Abs(at.X - he.X) < 48 && Mathf.Abs(at.Y - he.Y) < 58;
    }

    public override bool TakesFinger(Vector2 at)
    {
        (_thumb, _came, _pressed) = (at, at, 0);
        _wasOpen = Opened;
        if (Opened) { (_finger, _onHim) = (Finger.Slides, false); Under(at); return true; }
        if (Aim != null || Reaching) return false;
        _onHim = OnHim(at);
        if (at.Y > H - Bottom - 84) { _onHim = false; _finger = Finger.Slides; SetOpen(true); return true; }
        if (_onHim) { _finger = Finger.Pulls; return true; }
        return false;
    }

    public override void FingerMoves(Vector2 at)
    {
        _thumb = at;
        if (_finger == Finger.Slides)
        {
            Under(at);
            // He was pressed, and the thumb goes up or away from the cloth with nothing in it: it isn't a thing it wants, it is his spirit.
            if (_onHim && !Possessing && _under == null && _along == null && at.DistanceTo(_came) > 40 && (at.Y < _came.Y - 30 || Foes().Any(f => SquareAt(at) == (f.X, f.Y))))
            {
                _finger = Finger.Pulls;
                SetOpen(false);
                return;
            }
            // Out of the cloth with something in hand: it comes along.
            if ((_under ?? _along) is not { Item: not null } taken || !OutOfCloth(at)) return;
            (_carried, _finger, _along) = (taken, Finger.Carries, null);
            _lift = new Spring(0) { To = 1 };
            SetOpen(false);
        }
    }

    public override void FingerLifts(Vector2 at)
    {
        _thumb = at;
        var finger = _finger;
        _finger = Finger.None;
        switch (finger)
        {
            case Finger.Slides:
                if (_under is { } pin) { SetOpen(false); if (!pin.Dim || pin.Item != null) pin.Do?.Invoke(); }
                else if (_along != null) _along = null;                              // put back
                else if (_wasOpen || at.DistanceTo(_came) > 60) SetOpen(false);     // else it was a tap that opened it, and it stays
                break;
            case Finger.Carries when _carried?.Item is { } id:
                _carried = null;
                var (x, y) = SquareAt(at);
                if (at.Y < H - Bottom - 60) On.Game.UseOn(id, x, y);
                break;
            case Finger.Pulls:
                var (px, py) = SquareAt(at);
                bool still = px == State.ControlledEntity.X && py == State.ControlledEntity.Y || OnHim(at);
                if (still && State.PlayerOnStairDown && !Possessing) On.Game.TapSquare(px, py);
                else if (still && Possessing) On.Game.ExitPossessionAction();
                else if (still) SetOpen(true);
                else On.Game.PossessAt(px, py);
                break;
            case Finger.Leads: break;
        }
    }

    /// <summary>A finger resting on bare floor: he comes after it. On anything worth a look, it is a look.</summary>
    public override bool FingerRests(Vector2 at)
    {
        var (x, y) = SquareAt(at);
        if (!State.Map.InBounds(x, y) || !State.Map.IsWalkable(x, y) || !State.Map.IsVisible(x, y) || On.Game.AnythingAt(x, y)) return false;
        (_finger, _thumb, _pressed) = (Finger.Leads, at, 0);
        _seenWhenLed = Foes().Count();
        return true;
    }
    private int _seenWhenLed;

    /// <summary>Nothing is there to walk to: off to look around.</summary>
    public override bool Tap(Vector2 at)
    {
        var (x, y) = SquareAt(at);
        if (Aim != null || Reaching) return false;
        // A wall is as good as the dark: a big room leaves little dark to tap.
        if (State.Map.InBounds(x, y) && State.Map.IsExplored(x, y) && (State.Map.IsWalkable(x, y) || On.Game.AnythingAt(x, y))) return false;
        On.Game.StartAutoExplore();
        return true;
    }

    private void Under(Vector2 at)
    {
        var best = _pins.Where(p => p.At.DistanceTo(at) < 74).MinBy(p => p.At.DistanceTo(at));
        if (best == _under || _open.At <= .3f) return;
        _along = best == null && _under?.Item != null ? _under : best != null ? null : _along;
        _under = best;
        if (best != null) best.Picked.Speed += 5;
    }

    private bool OutOfCloth(Vector2 at) => at.Y < _pins.Min(p => p.At.Y) - 78;

    // ── every frame ──────────────────────────────────────────────────────────────────

    public override void _Process(double delta)
    {
        base._Process(delta);
        _t += (float)delta;
        _titleAge += (float)delta;
        _pressed += (float)delta;
        // He is pressed and the finger stays: open. It moves away first: his spirit comes along.
        if (_finger == Finger.Pulls && !Possessing && _pressed > .13f && _thumb.DistanceTo(_came) < 14) { _finger = Finger.Slides; SetOpen(true); }
        if (_finger == Finger.Leads) Lead();

        _open.Step(delta, 15, Opened ? .62f : 1);
        _lift.Step(delta, 26, .55f);
        foreach (var p in _pins)
        {
            // They come out one after another, the way the cloth reaches them.
            float late = Mathf.Clamp((p.At - OnScreen(Feet(State.ControlledEntity))).Length() / H * .5f + .25f, .3f, .7f);
            p.Out.To = Opened && _open.At > late ? 1 : 0;
            p.Out.Step(delta, 24, Opened ? .5f : 1);
            p.Picked.To = p == _under ? 1 : 0;
            p.Picked.Step(delta, 28, .45f);
        }
        var cloth = (ShaderMaterial)_cloth.Material;
        // Closed, it is the hem and nothing more. A phone needn't work out a whole screen of cloth to show that.
        float from = _open.At < .01f ? H - Bottom - 120 : 0;
        if (_cloth.Position.Y != from) { (_cloth.Position, _cloth.Size) = (new Vector2(0, from), new Vector2(W, H - from)); cloth.SetShaderParameter("top", from); }
        cloth.SetShaderParameter("open", Mathf.Clamp(_open.At, 0, 1.12f));
        cloth.SetShaderParameter("t", _t);
        cloth.SetShaderParameter("pull", _open.Speed * .12f);
        cloth.SetShaderParameter("from", OnScreen(Feet(State.ControlledEntity)));
        cloth.SetShaderParameter("thumb", _finger == Finger.Slides ? _thumb : new Vector2(-999, -999));
        Words!.Modulate = new Color(1, 1, 1, 1 - Mathf.Clamp(_open.At * 2, 0, 1));
        if (Opened) _draught.MouseFilter = MouseFilterEnum.Ignore; else if (_draught.Out) _draught.MouseFilter = MouseFilterEnum.Stop;
        float full = FullOf(State.ControlledEntity);
        // Low: it bobs, so that the eye finds it.
        _draught.Nudge = new Vector2(0, -12 - (full < .34f && !Possessing ? Mathf.Round(3 * Mathf.Abs(Mathf.Sin(_t * 4))) * 3 : 0));
        if (full < .34f || _draught.Nudge.Y != -12) _draught.QueueRedraw();
        // The beam: when blood has just been lost, for as long as somebody could take more, and for good below half.
        _sinceHurt += (float)delta;
        _beamShown.To = Possessing || (full < 1 && (full <= .5f || _sinceHurt < 4 || Opened || Foes().Any())) ? 1 : 0;
        if (_beamShown.Step(delta, 18, .7f) | _blood.Step(delta) | _beamShown.To > .5f) _beam.QueueRedraw();
        _dark.QueueRedraw();
        _things.QueueRedraw();
        _over.QueueRedraw();
    }

    private void Lead()
    {
        // Someone new walked into the light: he stops, whatever the thumb says.
        if (Foes().Count() > _seenWhenLed) { _finger = Finger.None; return; }
        var (x, y) = SquareAt(_thumb);
        if (State.Map.InBounds(x, y) && (x, y) != (State.ControlledEntity.X, State.ControlledEntity.Y) && State.Map.IsWalkable(x, y)) On.Game.LeadTo(x, y);
    }

    private void PaintHealth(Sketch s)
    {
        if (_beamShown.At < .02f) return;
        float y = 12 - 100 * (1 - _beamShown.At);
        Beam(s, new Vector2(s.Size.X / 2, y), _blood);
        if (Possessing) s.Write($"your body {On.HealthOf(State.Player)}", new Vector2(s.Size.X / 2, y + 100), Ink.Sky, Ink.Plain, Ink.Side.Middle);
    }

    /// <summary>The dark comes up a little from under the room while somebody talks, in steps, as the lamp's own edge does.</summary>
    private void PaintDark(Sketch s)
    {
        float a = Speech.Shown;
        if (a < .02f) return;
        const int bands = 9;
        float from = H - Bottom - 300, high = 180f / bands;
        for (int i = 0; i < bands; i++) s.DrawRect(new Rect2(0, from + i * high, W, high + 1), new Color(Night, a * Mathf.Min(.85f, .1f * (i + 1))));
        s.DrawRect(new Rect2(0, from + 181, W, H - from - 181), new Color(Night, a * .85f));
    }
    /// <summary>The dark round the room.</summary>
    private static readonly Color Night = new("0b0a09");

    private void PaintThings(Sketch s)
    {
        if (_open.At < .05f && _pins.All(p => p.Out.At < .02f)) return;
        foreach (var p in _pins)
        {
            float o = p.Out.At;
            if (o < .02f || p.Picture == null) continue;
            if (p == _along) { s.DrawSetTransform(Vector2.Zero); s.Thing(p.Picture, _thumb - new Vector2(0, 66), 4); continue; }
            var at = p.At - new Vector2(0, 16 * p.Picked.At);
            // Pinned: a brass head over it and its own shadow on the cloth.
            s.DrawSetTransform(at, 0, new Vector2(o, o) * (1 + .3f * p.Picked.At));
            var tint = p.Dim ? new Color(.42f, .42f, .46f) : Colors.White;
            s.Thing(p.Picture, new Vector2(6, 9), 3, new Color(0, 0, 0, .32f), false);
            s.Thing(p.Picture, Vector2.Zero, 3, tint);
            s.DrawRect(new Rect2(-6, -54, 12, 12), Ink.Black);
            s.DrawRect(new Rect2(-3, -51, 6, 6), Ink.Brass);
            s.DrawRect(new Rect2(-3, -51, 3, 3), new Color("ecc876"));
            if (p.Wait > 0) s.Write($"{p.Wait}", new Vector2(0, 14), Ink.Bone, Ink.Big, Ink.Side.Middle);
            else if (p.Count != "") s.Write(p.Count, new Vector2(38, 44), new Color("ffd070"), Ink.Plain, Ink.Side.Middle);
        }
        s.DrawSetTransform(Vector2.Zero);
        if (_under is { } u && u.Picked.At > .2f)
        {
            // Over the thumb, where it can be read.
            float half = Mathf.Max(Ink.Width(u.Name), Ink.Width(u.Note, Ink.Small, Ink.Sans)) / 2 + 16;
            var name = new Vector2(Mathf.Clamp(u.At.X, half, W - half), u.At.Y - 92);
            float a = Mathf.Clamp(u.Picked.At, 0, 1);
            s.Write(u.Name, name - new Vector2(0, u.Note != "" ? 26 : 0), new Color(Ink.Bone, a), Ink.Plain, Ink.Side.Middle);
            if (u.Note != "") s.Write(u.Note, name, new Color(Ink.Bone.Darkened(.12f), a), Ink.Small, Ink.Side.Middle, Ink.Sans);
        }
        else if (_open.At > .8f) s.Write($"Floor {State.CurrentDepth}", new Vector2(W / 2, _pins.Min(p => p.At.Y) - 84), new Color(Ink.Dust, .9f), Ink.Plain, Ink.Side.Middle);
    }

    private void PaintOver(Sketch s)
    {
        if (_titleAge is > .3f and < 3.2f)
        {
            float a = Mathf.Clamp((_titleAge - .3f) / .5f, 0, 1) * Mathf.Clamp((3.2f - _titleAge) / .7f, 0, 1);
            s.Write($"Floor {State.CurrentDepth}", new Vector2(W / 2, H * .24f), new Color(Ink.Bone, a), Ink.Title, Ink.Side.Middle);
        }
        if (_finger == Finger.Carries && _carried?.Picture is { } picture)
        {
            var (x, y) = SquareAt(_thumb);
            Square(s, x, y, On.Game.CanUseOn(_carried.Item!.Value, x, y) ? Ink.Bone : new Color(Ink.Blood, .8f));
            s.Thing(picture, _thumb - new Vector2(0, 40 + 50 * _lift.At), 4);
        }
        else if (_finger == Finger.Pulls && _thumb.DistanceTo(_came) > 24)
        {
            var (x, y) = SquareAt(_thumb);
            bool can = State.Monsters.Any(m => m.X == x && m.Y == y && PossessionSystem.IsValidTarget(m, State.Player, State));
            Square(s, x, y, can ? Ink.Sky : new Color(Ink.Dust, .6f));
            // His spirit, drawn out of him like smoke after the finger.
            var him = OnScreen(Feet(State.Player) - new Vector2(0, 18));
            for (int i = 0; i < 26; i++)
            {
                float k = i / 25f, sway = Mathf.Sin(k * 9 - _t * 7) * 16 * k * (1 - k) * 3;
                var along = him.Lerp(_thumb, k) + (_thumb - him).Orthogonal().Normalized() * sway;
                float r = 4 + 9 * Mathf.Sin(k * Mathf.Pi * .85f + .3f);
                s.DrawRect(new Rect2((along - new Vector2(r, r)).Snapped(new Vector2(3, 3)), new Vector2(2 * r, 2 * r).Snapped(new Vector2(3, 3))), new Color(Ink.Sky, .28f + .3f * k));
            }
            s.Thing(Ink.Icon("spirit"), _thumb - new Vector2(0, 62), 3, new Color(1, 1, 1, .92f));
        }
        else if (_finger == Finger.Leads)
        {
            float r = 34 + 5 * Mathf.Sin(_t * 6);
            s.Stretch(Ink.Frame("bracket"), new Rect2(_thumb - new Vector2(r, r), new Vector2(2 * r, 2 * r)), 7, 7);
        }
        if (Aim is { } aim && State.PlayerInventory?.FindFirst(i => i.Id == aim.Item.Id) is { } held && PictureOf(held) is { } inHand)
        {
            // It lies where the potion was, and the potion makes room for it.
            var at = _draught.Position + _draught.Size / 2 + new Vector2(0, -12);
            float b = 60 + 3 * Mathf.Sin(_t * 5);
            s.Thing(inHand, at, 4);
            s.Stretch(Ink.Frame("bracket"), new Rect2(at - new Vector2(b, b), new Vector2(2 * b, 2 * b)), 7, 7);
        }
    }

    private void Square(Sketch s, int x, int y, Color c)
    {
        var a = OnScreen(On.Renderer.GridToScreen(x, y));
        var b = OnScreen(On.Renderer.GridToScreen(x + 1, y + 1));
        s.DrawRect(new Rect2(a, b - a), new Color(c, .22f * c.A));
        s.Stretch(Ink.Frame("bracket"), new Rect2(a, b - a).Grow(6), 7, 7, tint: new Color(c.Lerp(Colors.White, .4f), 1));
    }

    /// <summary>Taps the thing in his hand again: it goes at whoever is nearest.</summary>
    public override int? GetItemIdAtGlobalPosition(Vector2 at) => null;
}

/// <summary>Health as a ring on the floor under whoever has it: his always, a monster's once it is hurt. It empties like a clock and beats when it is low.</summary>
internal sealed partial class Rings : Node2D
{
    private readonly Stage _on = null!;
    private readonly Dictionary<int, One> _rings = new();
    private static List<(Vector2I At, float Turn)>? _path;

    public Rings() { }
    public Rings(Stage on) => _on = on;

    /// <summary>An oval of single dots, 32 by 12, begun at the front and going round with the clock.</summary>
    private static List<(Vector2I At, float Turn)> Oval()
    {
        var path = new List<(Vector2I, float)>();
        var seen = new HashSet<Vector2I>();
        for (int i = 0; i < 720; i++)
        {
            float turn = i / 720f, a = Mathf.Pi / 2 + turn * Mathf.Tau;
            var p = new Vector2I(Mathf.RoundToInt(Mathf.Cos(a) * 15.4f), Mathf.RoundToInt(Mathf.Sin(a) * 5.6f));
            if (seen.Add(p)) path.Add((p, turn));
        }
        return path;
    }

    private sealed partial class One : Node2D
    {
        public Draining Full; public bool His; private float _t;
        public override void _Process(double delta) { _t += (float)delta; if (Full.Step(delta) || (His && Full.Is < .34f)) QueueRedraw(); }
        public override void _Draw()
        {
            var blood = His ? new Color("d2452f") : new Color("b0342a");
            if (His && Full.Is < .34f) blood = blood.Lerp(new Color("ff9068"), .5f + .5f * Mathf.Sin(_t * 7));
            // Two dots thick with a dark one round it, so that it reads on pale floor and on black.
            foreach (var (p, _) in _path!) DrawRect(new Rect2(p - new Vector2(1, 1), new Vector2(3, 4)), new Color(.04f, .03f, .04f, .85f));
            foreach (var (p, turn) in _path!) DrawRect(new Rect2(p, new Vector2(1, 2)), turn <= Full.Is ? blood : turn < Full.Was ? new Color("e8c088") : new Color("3a2422"));
        }
    }

    public override void _Process(double delta)
    {
        if (_on == null) return;
        var state = _on.State;
        var wanted = new HashSet<int>();
        Show(state.Player, true);
        foreach (var m in state.AliveMonsters)
            if (state.Map.IsVisible(m.X, m.Y) && (m == state.ControlledEntity || _on.HealthOf(m) < m.Get<Fighter>()!.MaxHp)) Show(m, m == state.ControlledEntity);
        foreach (var id in _rings.Keys.Where(id => !wanted.Contains(id)).ToList()) { _rings[id].SafeFree(); _rings.Remove(id); }

        void Show(Entity who, bool his)
        {
            if (_on.SpriteOf(who.Id) is not { } sprite || !IsInstanceValid(sprite) || who.Get<Fighter>() is not { MaxHp: > 0 } f) return;
            wanted.Add(who.Id);
            float full = Mathf.Clamp((float)_on.HealthOf(who) / f.MaxHp, 0, 1);
            _path ??= Oval();
            if (!_rings.TryGetValue(who.Id, out var ring)) { AddChild(ring = _rings[who.Id] = new One { Material = Map.GameLook.Unlit, His = his }); ring.Full.Set(full, true); ring.QueueRedraw(); }
            ring.Full.Set(full);
            ring.Position = ((_on.Game?.StandOf(who.Id) ?? sprite.Position) + new Vector2(0, 9)).Round();
            // On its own square's floor and under every figure on it.
            ring.ZIndex = sprite.ZIndex - 1;
        }
    }
}
