using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.AI;
using UnderWarden.Presentation.Input;
using UnderWarden.Presentation.Map;

namespace UnderWarden.Presentation.Play;

/// <summary>Where the things he can use are shown. GameController tells it when they change and hears when one is held.</summary>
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
    public GameController Game = null!;
    public PlayScreen? Screen;

    public Texture2D? PictureOf(Entity item)
        => Sprites.GetItemSpritePath(ItemDisplay.GetSpriteKey(item, State.IdentificationRegistry, State.AppearancePool)) is { } path ? Ink.Picture(path) : null;
    /// <summary>What the books say of a thing of this type.</summary>
    public string? Told(Entity item) => item.Get<ItemTag>()?.TypeId is { } type ? ToldOf(type) : null;
}

/// <summary>
/// The main screen: everything that lies over the room while he plays. There are three of these to choose from (PlayLook), and they share what is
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
    /// <summary>What he carries, how he is and what is chosen may have changed.</summary>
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
        AddChild(_edges = new Sketch { Paint = PaintEdges });
        MoveChild(_edges, 0);
        Resized += Place;
        Place();
        Fill();
    }

    public override void _ExitTree() { if (IsInstanceValid(_reach)) _reach.SafeFree(); }

    private void Place()
    {
        (Top, Bottom) = PlayLook.Insets(GetViewport());
        (_edges.Position, _edges.Size) = (Vector2.Zero, Size);
        Layout();
    }

    public void Refresh(GameState state) => Fill();

    private Sketch _edges = null!;

    public override void _Process(double delta) => _edges.QueueRedraw();

    /// <summary>Whoever sees him from beyond the edge of the glass looks in at that edge.</summary>
    private void PaintEdges(Sketch s)
    {
        foreach (var foe in Foes())
        {
            var at = OnScreen(Feet(foe) - new Vector2(0, 14));
            if (new Rect2(0, Top, W, H - Top).HasPoint(at) || On.SpriteOf(foe.Id)?.Texture is not { } picture) continue;
            var edge = at.Clamp(new Vector2(46, Top + 210), new Vector2(W - 46, H - Bottom - 330));
            s.Stretch(Ink.Frame("speech"), new Rect2(edge - new Vector2(39, 39), new Vector2(78, 78)), 5, 5, tint: new Color(1.1f, .5f, .4f));
            s.Thing(picture, edge, 2, Ink.Lamplit);
        }
    }

    // ── what the game tells it ────────────────────────────────────────────────────────

    /// <summary>One thing in the turn has been shown. `change` is whom it hurt or healed.</summary>
    public virtual void OnBeat(TurnEvent e, (int Id, int Change)? change)
    {
        if (e.ActorId == State.ControlledEntity.Id) { Speech.HeActs(); Board.SomebodyActs(); }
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
        // Hers, by its color: the rules say a few of her lines themselves.
        if (text.StartsWith("[color=#b090d0]")) { Speak(Plain(text)); return; }
        if (text.StartsWith("Sign: ")) { Board.Show("The sign says", Plain(text["Sign: ".Length..])); return; }
        // The number over his head has said it already.
        if (about is AttackEvent or HealEvent or DotDamageEvent or HotHealEvent) return;
        Words?.Add(Plain(text).Replace('_', ' '), kind switch { UI.ToastCategory.Positive => Ink.Bone, UI.ToastCategory.Danger => new Color("ff9a7c"), _ => Ink.Bone });
    }

    public void Speak(string line) => Speech.Talk(Said.Read(line));
    public virtual void OnSettled() => Fill();
    public virtual void OnExploring(bool on) { }
    /// <summary>A finger came down on the room. True takes it: the room hears nothing more of it.</summary>
    public virtual bool TakesFinger(Vector2 at) => false;
    public virtual void FingerMoves(Vector2 at) { }
    public virtual void FingerLifts(Vector2 at) { }
    /// <summary>A finger rests on a spot. True if the screen did something with it, or else it is a look.</summary>
    public virtual bool FingerRests(Vector2 at) => false;
    public virtual bool Tap(Vector2 at) => false;

    private static string Plain(string marked) => System.Text.RegularExpressions.Regex.Replace(marked, @"\[/?[a-z]+(=[^\]]*)?\]", "");

    // ── what it can ask ──────────────────────────────────────────────────────────────

    /// <summary>What is in his hand and waits for a target.</summary>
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

    /// <summary>The carved beam that holds the health of whoever the player moves. `at` is the middle of its top edge.</summary>
    protected void Beam(Sketch s, Vector2 at, Draining blood)
    {
        var beam = new Rect2(at - new Vector2(192, 0), new Vector2(384, 66));
        s.Stretch(Ink.Frame("lintel"), beam, 18, 9);
        s.Fill(new Rect2(beam.Position + new Vector2(45, 21), new Vector2(294, 24)), blood.Is, blood.Was);
        s.Write($"{Math.Max(0, On.HealthOf(State.ControlledEntity))}", beam.GetCenter() + new Vector2(0, 10), Ink.Bone, Ink.Plain, Ink.Side.Middle);
    }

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

    /// <summary>What ails or helps him, in a word and the turns left. The worst first.</summary>
    protected IEnumerable<(string Word, bool Bad)> States(Entity who) => who.GetAllComponents().OfType<IStatusEffect>()
        .Where(e => e.EffectName is not ("possessed" or "possession"))
        .Select(e => (Word: e.IsPermanent ? e.EffectName : $"{e.EffectName} {e.RemainingTurns}", Bad: !Good.Contains(e.EffectName))).OrderByDescending(s => s.Bad);

    private static readonly HashSet<string> Good = new() { "shield", "protection", "barkskin", "regeneration", "speed", "focused", "invisibility", "heroism" };
}

/// <summary>
/// The squares that count while something is in his hand, laid on the floor for as long as that lasts: red under whom it can hit, pale where it can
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
