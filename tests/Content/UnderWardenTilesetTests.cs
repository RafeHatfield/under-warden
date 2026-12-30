using System.Text.RegularExpressions;
using UnderWarden.Logic.Content;
using NUnit.Framework;

namespace UnderWarden.Tests.Content;

/// <summary>
/// The game's own art, config/tilesets/under_warden.yaml: every monster and every item in config/entities.yaml has a picture in it, and
/// every picture is there with its shade. On a phone a missing one is only a line in the log, and a monster nobody can see.
/// </summary>
[TestFixture]
public class UnderWardenTilesetTests
{
    private static readonly string Root = Path.GetFullPath(
        Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", ".."));
    private static readonly string Cast = Path.Combine(Root, "src/Presentation/assets/cast");

    // Neither the old set nor this one has ever had a picture for these. They show as a tied bundle.
    private static readonly string[] NoPicture = { "shortbow", "longbow", "fire_arrow", "net_arrow" };

    /// <summary>The "key: value" lines indented under a top-level key. The same plain reading as TilesetLoader's.</summary>
    private static Dictionary<string, string> Section(string file, string section)
    {
        var found = new Dictionary<string, string>();
        bool inside = false;
        foreach (var line in File.ReadLines(Path.Combine(Root, file)))
        {
            if (line.Length > 0 && !char.IsWhiteSpace(line[0]) && line[0] != '#') inside = line.StartsWith(section + ":");
            else if (inside && Regex.Match(line, @"^  ([A-Za-z0-9_]+):\s*""?([^""#]*)""?") is { Success: true } m)
                found.Add(m.Groups[1].Value, m.Groups[2].Value.Trim());
        }
        Assert.That(found, Is.Not.Empty, $"{file}: {section}");
        return found;
    }

    private static Dictionary<string, string> Tileset(string section) => Section("config/tilesets/under_warden.yaml", section);

    [Test]
    public void TheGameUsesIt()
        => Assert.That(File.ReadAllText(Path.Combine(Root, "config/game_settings.yaml")), Does.Match(@"(?m)^tileset: ""under_warden"""));

    [Test]
    public void EveryMonsterHasItsPictures()
    {
        var looks = Tileset("entities");
        // The troll probes are balance experiments that run without a screen.
        foreach (var monster in Section("config/entities.yaml", "monsters").Keys.Where(m => !m.StartsWith("troll_probe_")))
            Assert.That(looks, Does.ContainKey(monster));
        foreach (var look in looks.Values.SelectMany(MonsterLooks.All).Distinct())
            foreach (var part in new[] { "_1", "_1_contact", "_dead", "_dead_contact" })
                Assert.That(File.Exists(Path.Combine(Cast, "figures", look + part + ".png")), Is.True, look + part);
        Assert.That(File.Exists(Path.Combine(Cast, "figures/sasha_1.png")), Is.True);
    }

    [Test]
    public void TheHeroHasEveryPictureHeMovesWith()
    {
        var yaml = File.ReadAllText(Path.Combine(Root, "config/tilesets/under_warden.yaml"));
        int Count(string key) => Regex.Match(yaml, $@"(?m)^{key}:\s*(\d+)") is { Success: true } m ? int.Parse(m.Groups[1].Value) : 0;
        int all = Math.Max(1, Count("player_idle_frames") + Count("player_walk_frames") + Count("player_attack_frames") + Count("player_hit_frames"));
        for (int i = 1; i <= all; i++)
            foreach (var part in new[] { "", "_contact" })
                Assert.That(File.Exists(Path.Combine(Cast, $"figures/sasha_{i}{part}.png")), Is.True, $"sasha_{i}{part}");

        // The feather in his hat: a sheet with a square for each way it can lie, and where his head is in each of his pictures.
        var sheet = File.ReadAllBytes(Path.Combine(Cast, "figures", Regex.Match(yaml, @"(?m)^player_plume:\s*""(\w+)""").Groups[1].Value + ".png"));
        int Side(int at) => sheet[at] << 24 | sheet[at + 1] << 16 | sheet[at + 2] << 8 | sheet[at + 3];
        Assert.That((Side(16), Side(20)), Is.EqualTo((64 * FeatherSway.Bends.Length, 64 * FeatherSway.Curls.Length)));
        Assert.That(Regex.Match(yaml, @"(?m)^player_head_points:\s*""([^""]*)""").Groups[1].Value.Split(' ').Length, Is.EqualTo(all));
    }

    [Test]
    public void EveryItemHasItsPicture()
    {
        var items = Tileset("items");
        foreach (var kind in new[] { "weapons", "armor", "consumables", "scrolls", "wands", "rings" })
            foreach (var item in Section("config/entities.yaml", kind).Keys.Except(NoPicture))
                Assert.That(items, Does.ContainKey(item), kind);
        foreach (var picture in items.Values.Append("bundle").Distinct())
            foreach (var part in new[] { "", "_contact" })
                Assert.That(File.Exists(Path.Combine(Cast, "items", picture + part + ".png")), Is.True, picture + part);
    }

    [Test]
    public void WhatYouHaveNotWorkedOutHasOnePictureForEachCategory()
    {
        var items = Tileset("items");
        var kinds = new List<(string, ItemCategory)>();
        for (int i = 0; i < 6; i++) { kinds.Add(($"potion_{i}", ItemCategory.Potion)); kinds.Add(($"ring_{i}", ItemCategory.Ring)); }
        var pool = new AppearancePool(kinds, seed: 7);

        Assert.That(Enumerable.Range(0, 6).Select(i => items[pool.GetMysterySprite($"potion_{i}")]), Is.All.EqualTo("potion_unknown"));
        Assert.That(Enumerable.Range(0, 6).Select(i => items[pool.GetMysterySprite($"ring_{i}")]), Is.All.EqualTo("ring_unknown"));
        Assert.That(items[AppearancePool.ScrollMysterySprite], Is.EqualTo("scroll_unknown"));
        Assert.That(items[AppearancePool.WandMysterySprite], Is.EqualTo("wand_unknown"));
        // A run saved before today remembers its unknown rings by these.
        foreach (var old in new[] { "76", "77", "78", "79", "80" }) Assert.That(items[old], Is.EqualTo("ring_unknown"));
    }

    [Test]
    public void TheEffectsAreThere()
    {
        var ways = new[] { "E", "SE", "S", "SW", "W", "NW", "N", "NE" };
        var names = new[] { "fire_1", "fire_2", "gas_1", "gas_2", "portal_in", "portal_out", "lightning_1", "lightning_2", "lightning_3", "lightning_4", "lightning_strike" }
            .Concat(ways.Select(w => "fireball_" + w)).Concat(ways.Select(w => "dragon_fart_" + w));
        foreach (var name in names) Assert.That(File.Exists(Path.Combine(Cast, "effects", name + ".png")), Is.True, name);
    }

    [Test]
    public void AMonsterKeepsItsLook()
    {
        const string two = "orc|orc_capped";
        Assert.That(MonsterLooks.Pick("troll", 12), Is.EqualTo("troll"));

        // Both are common, and a room of neighbors in number is not one of each in turn.
        var row = Enumerable.Range(1, 200).Select(id => MonsterLooks.Pick(two, id)).ToList();
        Assert.That(Enumerable.Range(1, 200).Select(id => MonsterLooks.Pick(two, id)), Is.EqualTo(row));
        Assert.That(row.Count(l => l == "orc"), Is.InRange(70, 130));
        Assert.That(row.Zip(row.Skip(1)).Count(p => p.First == p.Second), Is.InRange(60, 140));
    }
}
