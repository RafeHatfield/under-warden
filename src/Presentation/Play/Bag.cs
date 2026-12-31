using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// The bag, open: Sasha with what they wear around them, everything they carry below, and at the foot what the chosen thing is and what can be done
/// with it. One tap chooses and costs nothing. A second tap puts a thing that is worn on or off. A thing can be carried onto Sasha to be used or
/// worn, and a worn thing down into the bag to be taken off.
/// </summary>
internal sealed partial class Bag : Sheet
{
    private const int Across = 7, Deep = 4;

    private sealed partial class Place : Button { public int? Item; public EquipmentSlot? Slot; public bool New; public Texture2D? Empty; public string Word = "";
        protected override void Paint(Vector2 middle, float lift)
        {
            base.Paint(middle, lift);
            if (Picture == null && Empty != null) this.Thing(Empty, middle, Times, new Color(.28f, .27f, .27f, .55f), shade: false);
            int size = Size.X < 104 ? Ink.Small : Ink.Plain;
            if (Picture == null && Word != "") this.Write(Word, middle + new Vector2(0, size / 3), new Color(Ink.Dust, .45f), size, Ink.Side.Middle, edge: false);
            // Not looked at since it came in.
            if (New) foreach (var (r, c) in new[] { (new Rect2(12, 12, 15, 15), Ink.Black), (new Rect2(15, 15, 9, 9), new Color("ffd070")) }) DrawRect(r, c);
        }
    }

    private static readonly (EquipmentSlot Slot, string Word, string Empty)[] Worn =
    {
        (EquipmentSlot.Head, "Head", "leather_helmet"), (EquipmentSlot.Neck, "Neck", ""), (EquipmentSlot.Chest, "Body", "leather_armor"), (EquipmentSlot.Feet, "Feet", "leather_boots"),
        (EquipmentSlot.MainHand, "Right hand", "shortsword"), (EquipmentSlot.OffHand, "Left hand", "shield"), (EquipmentSlot.RightRing, "Ring", "ring_unknown"), (EquipmentSlot.LeftRing, "Ring", "ring_unknown"),
        (EquipmentSlot.Quiver, "Quiver", ""),
    };

    /// <summary>What went into the bag and hasn't been looked at. The number at the portrait counts these.</summary>
    public static readonly HashSet<int> Fresh = new();

    public required Stage On { get; init; }
    private readonly Place[] _worn = new Place[Worn.Length], _places = new Place[Across * Deep];
    private readonly List<Key> _keys = new();
    private Key _cross = null!;
    private readonly Sketch _figure = new(), _hand = new();
    private Rect2 _niche, _grid, _said;
    private int? _chosen;
    private Place? _carried;
    private Vector2 _finger;
    private float _t;

    public override void _Ready()
    {
        _figure.Paint = PaintFigure;
        Body.AddChild(_figure);
        for (int i = 0; i < Worn.Length; i++)
        {
            string empty = Worn[i].Empty;
            _worn[i] = Make();
            _worn[i].Slot = Worn[i].Slot;
            if (empty == "") _worn[i].Word = Worn[i].Word;
            else _worn[i].Empty = Ink.Picture($"res://src/Presentation/assets/cast/items/{empty}.png");
        }
        for (int i = 0; i < _places.Length; i++) _places[i] = Make();
        _cross = Cross();
        _hand.Paint = PaintHand;
        Body.AddChild(_hand);
    }

    private Place Make()
    {
        Place p = null!;
        p = new Place { Tapped = () => Press(p), Held = () => Choose(p), LiftsAtOnce = true, Carried = at => Carry(p, at), Dropped = Drop };
        Body.AddChild(p);
        return p;
    }

    private GameState State => On.State;
    private Equipment? Gear => State.Player.Get<Equipment>();

    /// <summary>It opens at what came in last, if that hasn't been looked at.</summary>
    public override void Open()
    {
        _chosen = State.PlayerInventory?.Items.LastOrDefault(i => Fresh.Contains(i.Id))?.Id;
        base.Open();
        Fill();
    }
    public override void Close() { Fresh.Clear(); base.Close(); }

    protected override void Layout()
    {
        const float side = 16, gap = 4;
        float place = Mathf.Floor((W - 2 * side - (Across - 1) * gap) / Across), step = place + gap;
        Put(_cross, W - side - 88, Top + 12, 88, 88);
        // From the foot up: what is said (room for the longest any thing has to say, on a narrow screen too), the bag, and Sasha gets what is left.
        float said = W < 700 ? 480 : 404, y = H - Bottom - 12 - said;
        _said = new Rect2(side, y, W - 2 * side, said);
        y -= Deep * step + 12;
        _grid = new Rect2(side, y, W - 2 * side, Deep * step);
        for (int i = 0; i < _places.Length; i++) Put(_places[i], side + i % Across * step, y + i / Across * step, place, place);
        float top = Top + 112, high = y - 12 - top;
        float slot = Mathf.Min(104, Mathf.Floor((high - 3 * gap) / 4)), apart = Mathf.Min(slot + 14, (high - slot) / 3);
        float start = top + (high - slot - 3 * apart) / 2;
        for (int i = 0; i < 8; i++) Put(_worn[i], i < 4 ? side : W - side - slot, start + i % 4 * apart, slot, slot);
        _niche = new Rect2(side + slot + 12, start, W - 2 * (side + slot + 12), slot + 3 * apart);
        Put(_worn[8], _niche.End.X - slot - 12, _niche.End.Y - slot - 12, slot, slot);
        Put(_figure, _niche.Position.X, _niche.Position.Y, _niche.Size.X, _niche.Size.Y);
        Put(_hand, 0, 0, W, H);
        LayKeys();
    }

    private void LayKeys()
    {
        float gap = 12, each = (_said.Size.X - 48 - gap * (_keys.Count - 1)) / Mathf.Max(1, _keys.Count);
        for (int i = 0; i < _keys.Count; i++) Put(_keys[i], _said.Position.X + 24 + i * (each + gap), _said.End.Y - 24 - 88, each, 88);
    }

    /// <summary>What Sasha carries or wears may have changed.</summary>
    public void Refresh(GameState _) { if (Up) Fill(); }

    private void Fill()
    {
        var stone = Ink.Frame("slab");
        var hollow = Ink.Frame("slab_down");
        var worn = Worn.Select(w => Gear?.GetSlot(w.Slot)).ToArray();
        var kept = (State.PlayerInventory?.Items ?? []).Where(i => !worn.Contains(i)).ToList();
        if (_chosen is { } c && !worn.Concat(kept).Any(i => i?.Id == c)) _chosen = null;
        for (int i = 0; i < _worn.Length; i++) Show(_worn[i], worn[i]);
        _worn[8].Visible = worn[8] != null;
        for (int i = 0; i < _places.Length; i++) Show(_places[i], i < kept.Count ? kept[i] : null);

        void Show(Place p, Entity? item)
        {
            (p.Item, p.Picture, p.Chosen, p.New) = (item?.Id, item == null ? null : PictureOf(item), item != null && item.Id == _chosen, item != null && Fresh.Contains(item.Id));
            p.Count = item?.Get<Consumable>() is { StackSize: > 1 } pile ? $"{pile.StackSize}" : "";
            p.Stone = item == null ? hollow : stone;
            p.QueueRedraw();
        }
        Offer();
        Body.QueueRedraw();
    }

    private Texture2D? PictureOf(Entity item) => On.PictureOf(item);
    private Entity? Find(int? id) => id is { } n ? State.PlayerInventory?.FindFirst(i => i.Id == n) ?? Worn.Select(w => Gear?.GetSlot(w.Slot)).FirstOrDefault(i => i?.Id == n) : null;
    private bool IsWorn(Entity item) => Worn.Any(w => Gear?.GetSlot(w.Slot) == item);

    // ── choosing ────────────────────────────────────────────────────────────────────

    private void Press(Place p)
    {
        if (p.Item is { } id && id == _chosen && Find(id) is { } item && item.Get<Equippable>() != null) { Do(item, Card.Deeds(item, IsWorn(item)).First().Deed); return; }
        Choose(p);
    }

    private void Choose(Place p)
    {
        _chosen = p.Item;
        if (p.Item is { } id) Fresh.Remove(id);
        Fill();
    }

    private void Offer()
    {
        foreach (var k in _keys) k.SafeFree();
        _keys.Clear();
        if (Find(_chosen) is not { } item) return;
        foreach (var (deed, word) in Card.Deeds(item, IsWorn(item)))
        {
            var key = new Key { Word = word, Warm = _keys.Count == 0, Tapped = () => Do(item, deed) };
            Body.AddChild(key);
            Body.MoveChild(key, _hand.GetIndex());
            _keys.Add(key);
        }
        LayKeys();
    }

    private void Do(Entity item, Deed deed)
    {
        // What happens to Sasha or in the room is worth seeing. Clothes can be changed with the bag open.
        if (deed is Deed.Use or Deed.Throw) Close();
        On.Game.Do(item.Id, deed);
    }

    // ── carrying ────────────────────────────────────────────────────────────────────

    private void Carry(Place p, Vector2 at)
    {
        if (p.Picture == null) return;
        if (_carried == null) { _carried = p; p.Away = true; _chosen = p.Item; Fill(); }
        _finger = at;
    }

    private void Drop(Vector2 at)
    {
        if (_carried is not { } p) return;
        _carried = null;
        p.Away = false;
        Fill();
        if (Find(p.Item) is not { } item || Meant(p, item, at) is not { } deed) { p.Jump(); return; }
        Do(item, deed);
    }

    /// <summary>What letting go here would do.</summary>
    private Deed? Meant(Place from, Entity item, Vector2 at)
    {
        bool worn = from.Slot != null;
        if (worn) return _grid.Grow(8).HasPoint(at) ? Deed.TakeOff : null;
        if (!new Rect2(0, _niche.Position.Y - 12, W, _niche.Size.Y + 16).HasPoint(at)) return null;
        var deed = Card.Deeds(item, false).First().Deed;
        return deed is Deed.Use or Deed.Wear ? deed : null;
    }

    // ── drawing ─────────────────────────────────────────────────────────────────────

    public override void _Process(double delta)
    {
        base._Process(delta);
        if (!Visible) return;
        _t += (float)delta;
        _figure.QueueRedraw();
        _hand.QueueRedraw();
    }

    protected override void Paint(Sketch on)
    {
        on.Stretch(Ink.Frame("slab"), new Rect2(6, Top + 6, W - 12, _grid.End.Y - Top + 2), 9, 9);
        on.Stretch(Ink.Frame("slab"), _said.Grow(6), 9, 9);
        var f = State.PlayerFighter;
        var blade = Gear?.MainHand?.Get<Equippable>() is { IsWeapon: true } w ? (w.DamageMin, w.DamageMax) : (f.DamageMin, f.DamageMax);
        float y = Top + 68, x = 34;
        var numbers = new[] { ("Health", $"{Math.Max(0, f.Hp)} of {f.MaxHp}"), ("Damage", $"{blade.Item1 + f.StrengthMod} to {blade.Item2 + f.StrengthMod}"), ("Armor", $"{f.BaseArmorClass + (Gear?.TotalArmorClassBonus ?? 0)}") };
        float apart = Mathf.Min(48, (_cross.Position.X - 12 - x - numbers.Sum(n => Mathf.Max(Ink.Width(n.Item1), Ink.Width(n.Item2)))) / 2);
        foreach (var (word, value) in numbers)
        {
            on.Write(word, new Vector2(x, y - 20), Ink.Dust);
            on.Write(value, new Vector2(x, y + 14), Ink.Bone);
            x += Mathf.Max(Ink.Width(word), Ink.Width(value)) + apart;
        }
        // Changing clothes takes time, and somebody may be coming.
        if (On.Screen?.Foes().ToList() is { Count: > 0 } foes && On.SpriteOf(foes[0].Id)?.Texture is { } face)
        {
            var by = new Vector2(W - 170, Top + 56);
            on.Somebody(face, by, new Vector2(110, 92), 2, Ink.Lamplit);
            on.Write($"{foes.Count}", by + new Vector2(36, 36), new Color("ff9a7c"), Ink.Plain, Ink.Side.Middle);
        }
        var at = _said.Position + new Vector2(18, 18);
        if (Find(_chosen) is { } item)
        {
            var slot = item.Get<Equippable>()?.Slot;
            Facts.Of(item, State, PictureOf(item), On.Told(item), slot is { } s ? Gear?.GetSlot(s) : null).Paint(on, at, _said.Size.X - 36);
        }
        else foreach (var (row, i) in Ink.Lines("Tap a thing to look at it. Carry it onto Sasha to use it or wear it.", _said.Size.X - 60, Ink.Plain, Ink.Sans).Select((r, i) => (r, i)))
            on.Write(row, at + new Vector2(12, 36 + i * 36), Ink.Dust, Ink.Plain, font: Ink.Sans, edge: false);
    }

    private void PaintFigure(Sketch s)
    {
        s.Stretch(Ink.Frame("slab_down"), new Rect2(Vector2.Zero, s.Size), 9, 9);
        if (On.SpriteOf(State.Player.Id) is not { Texture: { } figure } host || !IsInstanceValid(host)) return;
        // The figure's square is 64 dots with the feet near the 54th.
        int dot = Mathf.Clamp((int)(s.Size.Y / 56), 3, 9);
        var foot = new Vector2(s.Size.X / 2, s.Size.Y - 42);
        for (int i = 5; i >= 1; i--) Pool(s, foot, new Vector2(i * 34, i * 11), new Color(.95f, .62f, .32f, .055f));
        var corner = (foot - new Vector2(32, 59) * dot).Snapped(new Vector2(3, 3));
        s.DrawTextureRect(figure, new Rect2(corner, figure.GetSize() * dot), false, Ink.Lamplit);
        if (host.GetNodeOrNull<Sprite2D>("HeroPlume") is { } plume)
        {
            var cell = plume.Texture.GetSize() / new Vector2(plume.Hframes, plume.Vframes);
            s.DrawTextureRectRegion(plume.Texture, new Rect2(corner + plume.Position / plume.Scale * dot, cell * dot), new Rect2(new Vector2(plume.Frame % plume.Hframes, plume.Frame / plume.Hframes) * cell, cell), Ink.Lamplit);
        }
        if (_carried is { } p && Find(p.Item) is { } item && Meant(p, item, _finger) is { } deed && p.Slot == null)
        {
            s.Stretch(Ink.Frame("bracket"), new Rect2(Vector2.Zero, s.Size).Grow(-12 + 3 * Mathf.Sin(_t * 7)), 7, 7);
            s.Write(deed == Deed.Use ? "Let go to use it" : item.Get<Equippable>()?.IsWeapon == true ? "Let go to wield it" : "Let go to wear it", new Vector2(s.Size.X / 2, 48), Ink.Brass, Ink.Plain, Ink.Side.Middle);
        }
    }

    private static void Pool(Sketch s, Vector2 at, Vector2 r, Color c)
    {
        for (float y = -r.Y; y < r.Y; y += 3) { float half = Mathf.Round(r.X * Mathf.Sqrt(1 - y * y / (r.Y * r.Y)) / 3) * 3; s.DrawRect(new Rect2((at + new Vector2(-half, y)).Snapped(new Vector2(3, 3)), new Vector2(2 * half, 3)), c); }
    }

    private void PaintHand(Sketch s)
    {
        if (_carried is not { Picture: { } picture } p) return;
        if (p.Slot != null && _grid.Grow(8).HasPoint(_finger)) s.Stretch(Ink.Frame("bracket"), _grid.Grow(3 * Mathf.Sin(_t * 7)), 7, 7);
        s.Thing(picture, _finger - new Vector2(0, 58), 4);
    }
}
