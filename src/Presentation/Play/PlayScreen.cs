using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.AI;
using UnderWarden.Presentation.Input;
using UnderWarden.Presentation.Map;

namespace UnderWarden.Presentation.Play;

/// <summary>Where the things Sasha can use are shown. GameController tells it when they change and hears when one is held.</summary>
public interface IItemRow
{
    event Action<int>? ItemLongPressed;
    void Refresh(GameState state);
    int? GetItemIdAtGlobalPosition(Vector2 at);
}

/// <summary>What the main screen gets to work with. Everything it shows it asks for here, and everything it does goes through Game.</summary>
internal sealed class Stage
{
    public required GameState State;
    public required SpriteMapping Sprites;
    public required Node2D GameView;
    public required IMapRenderer Renderer;
    public required Func<int, Sprite2D?> SpriteOf;
    public required Func<Entity, int> HealthOf;
    public required Action Bag, Menu, Log;
    public required Func<string, string?> ToldOf;
    /// <summary>The picture of what stands on a square: a chest, a sign.</summary>
    public required Func<int, int, Texture2D?> StandingAt;
    public GameController Game = null!;
    public PlayScreen? Screen;

    public Texture2D? PictureOf(Entity item)
        => Sprites.GetItemSpritePath(ItemDisplay.GetSpriteKey(item, State.IdentificationRegistry, State.AppearancePool)) is { } path ? Ink.Picture(path) : null;
    /// <summary>What the books say of a thing of this type.</summary>
    public string? Told(Entity item) => item.Get<ItemTag>()?.TypeId is { } type ? ToldOf(type) : null;
}

/// <summary>
/// The main screen: everything that lies over the room during play. What any such screen needs is
/// here: how a thing is used, where someone's head is on the glass, what Hollowmark says and what a blow writes.
/// </summary>
internal abstract partial class PlayScreen : Control, IItemRow
{
    public event Action<int>? ItemLongPressed;

    protected Stage On = null!;
    protected GameState State => On.State;
    protected Marks Marks = null!;
    protected internal Speech Speech = null!;
    protected Words? Words;
    public readonly Board Board = new();
    private Reach _reach = null!;

    /// <summary>What the phone's own notch and home bar take, in screen units.</summary>
    protected float Top, Bottom;
    protected float W => Size.X;
    protected float H => Size.Y;

    public abstract float Zoom { get; }
    protected abstract void Build();
    protected abstract void Layout();
    /// <summary>What Sasha carries, how Sasha is and what is chosen may have changed.</summary>
    protected abstract void Fill();
    /// <summary>Where on the glass a thing that is picked up flies to, and what happens when it gets there.</summary>
    protected abstract Vector2 WhereItGoes(Entity thing);
    protected virtual void Lands(Entity thing) => Fill();

    public void Open(Stage on)
    {
        On = on;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        MouseFilter = MouseFilterEnum.Ignore;
        _reach = new Reach(on, () => Aim);
        on.GameView.AddChild(_reach);
        on.GameView.MoveChild(_reach, on.GameView.GetNode("EntityLayer").GetIndex());
        Marks = new Marks { OnScreen = OnScreen };
        Build();
        AddChild(Marks);
        AddChild(Board);
        MoveChild(Board, Words!.GetIndex() + 1);
        Resized += Place;
        Place();
        Fill();
    }

    public override void _ExitTree() { if (IsInstanceValid(_reach)) _reach.SafeFree(); }

    private void Place()
    {
        (Top, Bottom) = PlayLook.Insets(GetViewport());
        Layout();
    }

    public void Refresh(GameState state) => Fill();

    // ── whoever can't be seen from here ──────────────────────────────────────────────

    /// <summary>A face at the rim for each one that sees Sasha from under the bar or beyond the glass. Pressing the face is pressing its owner.</summary>
    private readonly Dictionary<int, (Button Face, int Seat)> _faces = new();

    /// <summary>Is that spot of the glass covered by something of the screen's own?</summary>
    protected virtual bool Covers(Vector2 at) => at.Y > H - Bottom;
    /// <summary>Where faces can stand along the foot, by their middles.</summary>
    protected virtual IEnumerable<Vector2> Seats() => Enumerable.Range(0, 7).Select(i => new Vector2(60 + i * 105, Edge - 45));

    /// <summary>Somebody's face stands along the foot now.</summary>
    protected bool Looked { get; private set; }

    public override void _Process(double delta) { Faces(); Find(); }

    private void Faces()
    {
        const float half = 39, Strip = 100;      // the strip along the top, where health and the keys lie
        var seats = Seats().ToList();
        var away = Foes().Select(f => (Foe: f, At: OnScreen((Feet(f) + Head(f)) / 2))).Where(f => f.At.Y < Top + Strip || f.At.X < 0 || f.At.X > W || Covers(f.At)).ToList();
        foreach (var (id, (face, _)) in _faces.ToList())
            if (away.All(f => f.Foe.Id != id)) { face.Out = false; if (!face.Visible) { _faces.Remove(id); face.SafeFree(); } }
        var taken = new HashSet<int>();
        foreach (var (foe, at) in away)
        {
            if (On.SpriteOf(foe.Id)?.Texture is not { } picture) continue;
            if (!_faces.TryGetValue(foe.Id, out var known))
            {
                var made = new Button { Somebody = true, Stone = Ink.Frame("slab_hot"), Times = 2, Size = new Vector2(2 * half, 2 * half) };
                made.Tapped = () => On.Game.TapSquare(foe.X, foe.Y);
                made.Held = () => On.Game.LookAt(OnScreen(Feet(foe)));
                AddChild(made);
                MoveChild(made, 0);
                made.OutAtOnce(false);
                known = (made, -1);
            }
            var (button, seat) = known;
            Vector2 to;
            if (at.X >= 0 && at.X <= W && at.Y >= Top + Strip)
            {
                // It keeps its seat while it has one, or it would hop about under the thumb.
                if (seat < 0 || seat >= seats.Count || taken.Contains(seat))
                    seat = Enumerable.Range(0, seats.Count).Where(i => !taken.Contains(i)).OrderBy(i => Math.Abs(seats[i].X - at.X)).FirstOrDefault(-1);
                if (seat < 0) { button.Out = false; _faces[foe.Id] = (button, seat); continue; }
                taken.Add(seat);
                to = seats[seat];
            }
            else (seat, to) = (-1, at.Clamp(new Vector2(half + 7, Top + 210), new Vector2(W - half - 7, Edge - 130)));
            button.Position = (to - new Vector2(half, half)).Round();
            if (!button.Out) button.Out = true;
            if (button.Picture != picture) { button.Picture = picture; button.QueueRedraw(); }
            _faces[foe.Id] = (button, seat);
        }
        Looked = taken.Count > 0;
    }

    // ── what the boots stopped for ───────────────────────────────────────────────────

    private (int X, int Y)? _found;
    private Button? _find;

    /// <summary>
    /// The walk has stopped for something on this square. The words name it, this shows it: brackets close round it, and if it lies beyond the glass its
    /// picture stands at the rim on that side. Pressing that is pressing the thing: Sasha goes there.
    /// </summary>
    public void Point(int x, int y) => _found = (x, y);

    private void Find()
    {
        const float half = 39;
        if (_found is not { } at) { if (_find is { Out: true }) _find.Out = false; return; }
        var middle = OnScreen(On.Renderer.GridToScreenCenter(at.X, at.Y));
        var room = new Rect2(24, Top + 100, W - 48, Edge - Top - 130);
        if (room.HasPoint(middle))
        {
            // Not while the room still slides under it: the brackets go where it comes to rest.
            Marks.Round(() => OnScreen(On.Renderer.GridToScreenCenter(at.X, at.Y)), 48);
            _found = null;
            return;
        }
        // Whoever stands beyond the glass has a face there already.
        var item = State.FloorItems.FirstOrDefault(i => i.X == at.X && i.Y == at.Y);
        if ((item != null ? On.PictureOf(item) : On.StandingAt(at.X, at.Y)) is not { } picture || Foes().Any(f => f.X == at.X && f.Y == at.Y)) { _found = null; return; }
        if (_find == null)
        {
            AddChild(_find = new Button { Stone = Ink.Frame("slab_hot"), Size = new Vector2(2 * half, 2 * half) });
            MoveChild(_find, 0);
            _find.Tapped = () => { if (_found is { } to) On.Game.TapSquare(to.X, to.Y); };
            _find.OutAtOnce(false);
        }
        var part = PictureBounds.DrawnPart(picture).Size;
        (_find.Picture, _find.Times) = (picture, Mathf.Clamp((int)(66 / Mathf.Max(part.X, part.Y)), 1, 3));
        _find.Position = (middle.Clamp(new Vector2(half + 7, Top + 210), new Vector2(W - half - 7, Edge - 130)) - new Vector2(half, half)).Round();
        if (!_find.Out) { _find.Out = true; _find.QueueRedraw(); }
    }

    // ── what the game tells it ────────────────────────────────────────────────────────

    /// <summary>One thing in the turn has been shown. `change` is whom it hurt or healed.</summary>
    public virtual void OnBeat(TurnEvent e, (int Id, int Change)? change)
    {
        if (e.ActorId == State.ControlledEntity.Id) { Speech.SashaActs(); Board.SomebodyActs(); }
        if (change is { } c && Someone(c.Id) is { } who && Seen(who))
            Marks.Hurt(Head(who), c.Change, who == State.Player, e is AttackEvent { IsCritical: true });
        else if (e is AttackEvent { Hit: false } miss && Someone(miss.TargetId) is { } spared && Seen(spared))
            Marks.Say(Head(spared), "miss", Ink.Dust, .6f);
        if (e is PickUpEvent pick && pick.ActorId == State.Player.Id && State.PlayerInventory?.FindFirst(i => i.Id == pick.ItemId) is { } got && PictureOf(got) is { } picture)
            Marks.Fly(picture, OnScreen(Feet(State.Player)), () => WhereItGoes(got), () => Lands(got));
        Fill();
    }

    public virtual void Told(string text, UI.ToastCategory kind, TurnEvent? about)
    {
        if (text.StartsWith("Sign: ")) { Board.Show("The sign says", Plain(text["Sign: ".Length..])); return; }
        // The number over the head has said it already.
        if (about is AttackEvent or HealEvent or DotDamageEvent or HotHealEvent) return;
        Words?.Add(Plain(text).Replace('_', ' '), kind switch { UI.ToastCategory.Positive => Ink.Bone, UI.ToastCategory.Danger => new Color("ff9a7c"), _ => Ink.Bone });
    }

    public void Speak(string line) => Speech.Talk(Said.Read(line));
    /// <summary>A piece of the story, said to its end.</summary>
    public void Tell(string line, Action told) => Speech.Tell(Said.Read(line), told);
    public bool Tells => Speech.Tells;
    public virtual void OnSettled() => Fill();
    public virtual void OnExploring(bool on) { if (on) _found = null; }
    private static string Plain(string marked) => System.Text.RegularExpressions.Regex.Replace(marked, @"\[/?[a-z]+(=[^\]]*)?\]", "");

    // ── what it can ask ──────────────────────────────────────────────────────────────

    /// <summary>What is in the hand and waits for a target.</summary>
    protected TargetingState? Aim => On.Game?.Aiming;
    protected bool Reaching => On.Game?.IsPossessionTargetingActive == true;
    protected bool Possessing => !ReferenceEquals(State.ControlledEntity, State.Player);

    protected Entity? Someone(int id) => State.Player.Id == id ? State.Player : State.Monsters.FirstOrDefault(m => m.Id == id);
    protected bool Seen(Entity who) => who == State.Player || State.Map.IsVisible(who.X, who.Y);

    protected internal IEnumerable<Entity> Foes()
    {
        var me = State.ControlledEntity;
        return State.Monsters.Where(m => m != me && m.Get<Fighter>()?.IsAlive == true && State.Map.IsVisible(m.X, m.Y)
                && !(m.Get<AiComponent>() is { } ai && FactionRegistry.IsPlayerSide(ai.Faction)))
            .OrderBy(m => Math.Max(Math.Abs(m.X - me.X), Math.Abs(m.Y - me.Y))).ThenBy(m => m.Get<Fighter>()!.Hp);
    }

    protected bool InReach(Entity foe) => Math.Max(Math.Abs(foe.X - State.ControlledEntity.X), Math.Abs(foe.Y - State.ControlledEntity.Y)) <= 1;

    protected Texture2D? PictureOf(Entity item) => On.PictureOf(item);
    /// <summary>The upper edge of what lies along the foot of the screen. A card stands on it.</summary>
    public virtual float Edge => H - Bottom - 200;

    protected string NameOf(Entity item) => ItemDisplay.GetDisplayName(item, State.IdentificationRegistry, State.AppearancePool);

    protected float FullOf(Entity who) => who.Get<Fighter>() is { MaxHp: > 0 } f ? Mathf.Clamp((float)On.HealthOf(who) / f.MaxHp, 0, 1) : 0;

    /// <summary>The spot of the room under someone's feet, in the room's own units.</summary>
    protected Vector2 Feet(Entity who) => (On.Game?.StandOf(who.Id) ?? On.SpriteOf(who.Id)?.Position ?? On.Renderer.GridToScreenCenter(who.X, who.Y)) + new Vector2(0, 10);

    protected Vector2 Head(Entity who)
    {
        if (On.SpriteOf(who.Id) is not { Texture: { } texture } sprite) return Feet(who) - new Vector2(0, 34);
        float top = (sprite.Offset.Y - texture.GetHeight() / 2f + PictureBounds.DrawnPart(texture).Position.Y) * sprite.Scale.Y;
        return sprite.Position + new Vector2(0, top);
    }

    /// <summary>How many of those who matter, and of the numbers that jump off them, a thing laid over this part of the glass would hide.</summary>
    protected int Hides(Rect2 part) => Foes().Append(State.ControlledEntity).Append(State.Player).Distinct().Count(m => part.Intersects(new Rect2(OnScreen(Feet(m) - new Vector2(13, m == State.ControlledEntity ? 30 : 74)), new Vector2(26, m == State.ControlledEntity ? 30 : 74) * On.GameView.Scale)));

    protected Vector2 OnScreen(Vector2 inRoom) => On.GameView.GetGlobalTransformWithCanvas() * inRoom;
    protected (int X, int Y) SquareAt(Vector2 onScreen) => On.Renderer.ScreenToGrid(On.GameView.GetGlobalTransformWithCanvas().AffineInverse() * onScreen);

    /// <summary>Tap a thing: use it. Tap one that waits for a target again: it goes at whoever is nearest.</summary>
    protected void Use(int itemId)
    {
        if (Aim?.Item.Id == itemId) { On.Game.AimAtNearest(); return; }
        if (Aim != null) On.Game.CancelTargeting();
        On.Game.HandleInventoryTap(itemId);
        Fill();
    }

    protected void Hold(int itemId) => ItemLongPressed?.Invoke(itemId);

    protected void Spirit()
    {
        if (Possessing) On.Game.ExitPossessionAction();
        else if (Reaching) On.Game.CancelPossessionTargeting();
        else On.Game.StartPossessionTargeting();
        Fill();
    }

    public virtual int? GetItemIdAtGlobalPosition(Vector2 at) => null;

    /// <summary>What ails or helps somebody, in a word and the turns left. The worst first.</summary>
    protected IEnumerable<(string Word, bool Bad)> States(Entity who) => who.GetAllComponents().OfType<IStatusEffect>()
        .Where(e => e.EffectName is not ("possessed" or "possession"))
        .Select(e => (Word: e.EffectName.Replace('_', ' ') + (e.IsPermanent || e.RemainingTurns > 99 ? "" : $" {e.RemainingTurns}"), Bad: !Good.Contains(e.EffectName))).OrderByDescending(s => s.Bad);

    private static readonly HashSet<string> Good = new() { "shield", "protection", "barkskin", "regeneration", "speed", "focused", "invisibility", "heroism" };
}

/// <summary>
/// The squares that count while something is in the hand, laid on the floor for as long as that lasts: red under whom it can hit, pale where it can
/// be thrown. It is a light on the floor and changes nothing of it.
/// </summary>
internal sealed partial class Reach : Node2D
{
    private readonly Stage _on = null!;
    private readonly Func<TargetingState?> _aim = null!;
    private float _shown, _t;

    public Reach() { }
    public Reach(Stage on, Func<TargetingState?> aim) => (_on, _aim, Material, ZIndex) = (on, aim, GameLook.Unlit, 4000);

    public override void _Process(double delta)
    {
        bool any = _on != null && (_aim() != null || _on.Game?.IsPossessionTargetingActive == true);
        float was = _shown;
        _shown = Mathf.MoveToward(_shown, any ? 1 : 0, (float)delta * 6);
        _t += (float)delta;
        if (_shown > 0 || was > 0) QueueRedraw();
    }

    public override void _Draw()
    {
        if (_on == null || _shown <= 0) return;
        var state = _on.State;
        var me = state.ControlledEntity;
        bool spirit = _on.Game?.IsPossessionTargetingActive == true;
        var aim = _aim();
        float beat = .5f + .5f * Mathf.Sin(_t * 5);
        if (aim is { Mode: TargetingMode.Location })
            for (int y = me.Y - 7; y <= me.Y + 7; y++)
                for (int x = me.X - 7; x <= me.X + 7; x++)
                    if (state.Map.InBounds(x, y) && state.Map.IsVisible(x, y) && state.Map.IsWalkable(x, y) && (aim.Range <= 0 || me.DistanceTo(x, y) <= aim.Range))
                        Square(x, y, new Color(Ink.Sky, .13f), .3f);
        foreach (var m in state.Monsters)
        {
            if (m == me || m.Get<Fighter>()?.IsAlive != true || !state.Map.IsVisible(m.X, m.Y)) continue;
            bool can = spirit ? PossessionSystem.IsValidTarget(m, state.Player, state) : aim != null && (aim.Range <= 0 || me.DistanceTo(m.X, m.Y) <= aim.Range);
            if (can) Square(m.X, m.Y, new Color(spirit ? Ink.Sky : new Color("e0402c"), .14f + .14f * beat), .95f);
        }
    }

    private void Square(int x, int y, Color c, float edge)
    {
        var at = _on.Renderer.GridToScreen(x, y);
        float w = _on.Renderer.TileWidth, h = _on.Renderer.TileHeight;
        c.A *= _shown;
        DrawRect(new Rect2(at + new Vector2(1, 1), new Vector2(w - 2, h - 2)), c);
        var e = new Color(c.Lightened(.35f), edge * _shown);
        foreach (var r in new[] { new Rect2(1, 1, w - 2, 1), new Rect2(1, h - 2, w - 2, 1), new Rect2(1, 1, 1, h - 2), new Rect2(w - 2, 1, 1, h - 2) }) DrawRect(new Rect2(at + r.Position, r.Size), e);
    }
}
