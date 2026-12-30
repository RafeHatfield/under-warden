using Godot;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Knowledge;

namespace UnderWarden.Presentation.Play;

/// <summary>What there is to say about a thing, a creature or a spot: its picture, its name, what kind it is, and a few lines in plain words.</summary>
internal sealed record Facts(Texture2D? Picture, bool Somebody, string Name, string Kind, IReadOnlyList<(string Text, Color Color)> Lines)
{
    private static readonly Color Warn = new("ff9a7c");

    public static Facts Of(string name, string text) => new(null, false, name, "", text == "" ? [] : [(text, Ink.Bone)]);

    /// <summary>A thing. `worn` is what is worn in its place now, to weigh it against. `told` is what the books say of its type.</summary>
    public static Facts Of(Entity item, GameState state, Texture2D? picture, string? told = null, Entity? worn = null)
    {
        var view = ItemInspectView.From(item, state.IdentificationRegistry, state.AppearancePool);
        string name = ItemDisplay.GetDisplayName(item, state.IdentificationRegistry, state.AppearancePool);
        bool known = item.Get<IdentifiableItem>() == null || item.Get<ItemTag>() is not { } tag || state.IdentificationRegistry?.IsIdentified(tag.TypeId) != false;
        string kind = item.Get<Equippable>() is { Slot: EquipmentSlot.OffHand, IsWeapon: false } ? "Shield" : view.Category;
        var lines = new List<(string, Color)>();
        if (!known) return new(picture, false, name, kind, [("Nobody knows what it does yet. Use it and find out.", Ink.Bone)]);
        if (!string.IsNullOrEmpty(told)) lines.Add((told, Ink.Bone));
        if (item.Get<Equippable>() is { } gear)
        {
            var mine = worn != null && worn != item ? worn.Get<Equippable>() : null;
            string Than(int was) => mine == null ? "" : $", {was} now";
            if (gear.IsWeapon)
            {
                // As Sasha would swing it, so that it agrees with what the bag says of Sasha.
                int arm = state.PlayerFighter.StrengthMod;
                string now = mine is { IsWeapon: true } ? $", {mine.DamageMin + arm} to {mine.DamageMax + arm} now" : "";
                lines.Add(($"Damage {gear.DamageMin + arm} to {gear.DamageMax + arm}{now}", Better(gear.DamageMin + gear.DamageMax, mine is { IsWeapon: true } ? mine.DamageMin + mine.DamageMax : null)));
                if (gear.TwoHanded) lines.Add(("Takes both hands", Ink.Dust));
            }
            if (gear.ArmorClassBonus != 0) lines.Add(($"Armor {gear.ArmorClassBonus:+0;-0}{Than(mine?.ArmorClassBonus ?? 0)}", Better(gear.ArmorClassBonus, mine?.ArmorClassBonus)));
            if (gear.ToHitBonus != 0) lines.Add(($"Aim {gear.ToHitBonus:+0;-0}{Than(mine?.ToHitBonus ?? 0)}", Better(gear.ToHitBonus, mine?.ToHitBonus)));
        }
        if (item.Get<Consumable>() is { HealAmount: > 0 } heals) lines.Add(($"Gives back {heals.HealAmount} health", Ink.Leaf));
        if (item.Get<WandComponent>() is { Infinite: false } wand) lines.Add((wand.Charges > 0 ? $"{wand.Charges} of {wand.MaxCharges} charges left" : "It is spent", wand.Charges > 0 ? Ink.Brass : Warn));
        if (item.Get<Consumable>() is { StackSize: > 1 } pile) lines.Add(($"You have {pile.StackSize}", Ink.Dust));
        return new(picture, false, name, kind, lines);
    }

    private static Color Better(int it, int? now) => now == null || it == now ? Ink.Bone : it > now ? Ink.Leaf : Warn;

    /// <summary>A creature, as far as Sasha knows its kind.</summary>
    public static Facts Of(MonsterInfoView who, Texture2D? picture)
    {
        var lines = new List<(string, Color)>();
        void Say(Color c, params string?[] parts) { var said = parts.Where(p => !string.IsNullOrEmpty(p)).ToList(); if (said.Count > 0) { string all = string.Join(", ", said).ToLowerInvariant(); lines.Add((char.ToUpperInvariant(all[0]) + all[1..], c)); } }
        if (who.Tier == KnowledgeTier.Unknown) lines.Add(("Nothing is known about it. Watch it, or fight it, and you'll learn.", Ink.Bone));
        else
        {
            Say(Ink.Bone, who.RoleLabel, who.SpeedLabel is null or "Normal" ? null : who.SpeedLabel);
            Say(Ink.Bone, who.DurabilityLabel, who.DamageLabel == null ? null : $"{who.DamageLabel} blows");
            Say(Ink.Bone, who.AccuracyLabel, who.EvasionLabel);
            foreach (var w in who.SpecialWarnings) lines.Add((w, Warn));
            if (who.AdviceLine != null) lines.Add((who.AdviceLine, Ink.Brass));
        }
        string tier = who.Tier switch { KnowledgeTier.Observed => "Seen before", KnowledgeTier.Battled => "Fought before", KnowledgeTier.Understood => "Known well", _ => "" };
        return new(picture, true, who.Name, string.Join(", ", new[] { who.FactionLabel == who.Name ? null : who.FactionLabel, tier == "" ? null : who.FactionLabel == null || who.FactionLabel == who.Name ? tier : tier.ToLowerInvariant() }.Where(s => !string.IsNullOrEmpty(s))), lines);
    }

    private const float Recess = 132, Gap = 21;

    private List<(string Row, Color Color)> Rows(float width) => Lines.SelectMany(l => Ink.Lines(l.Text, width, Ink.Plain, Ink.Sans).Select(r => (r, l.Color))).ToList();
    private float Beside => Picture == null ? 0 : Recess + Gap;

    /// <summary>How tall it is on a slab this wide.</summary>
    public float Height(float width)
    {
        float text = Ink.Lines(Name, width - Beside, Ink.Big).Count * 42 + (Kind == "" ? 0 : 36) + (Lines.Count == 0 ? 0 : 12 + Rows(width - Beside).Count * 36);
        return Mathf.Max(Picture == null ? 0 : Recess, text);
    }

    public void Paint(CanvasItem on, Vector2 at, float width, float alpha = 1)
    {
        if (Picture != null)
        {
            var recess = new Rect2(at, new Vector2(Recess, Recess));
            on.Stretch(Ink.Frame("slab_down"), recess, 9, 9);
            var part = PictureBounds.DrawnPart(Picture).Size;
            on.Thing(Picture, recess.GetCenter(), Mathf.Clamp((int)(114 / Mathf.Max(part.X, part.Y)), 1, 5), Somebody ? Ink.Lamplit : null);
        }
        float x = at.X + Beside, y = at.Y + 30;
        foreach (var row in Ink.Lines(Name, width - Beside, Ink.Big)) { on.Write(row, new Vector2(x, y), Ink.Bone, Ink.Big); y += 42; }
        if (Kind != "") { on.Write(Kind, new Vector2(x, y - 6), Ink.Dust); y += 36; }
        y += 6;
        foreach (var (row, color) in Rows(width - Beside)) { on.Write(row, new Vector2(x, y), color, Ink.Plain, font: Ink.Sans, edge: false); y += 36; }
    }
}
