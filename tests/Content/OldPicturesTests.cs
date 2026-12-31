using System.Text.RegularExpressions;
using UnderWarden.Logic.Balance;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using NUnit.Framework;

namespace UnderWarden.Tests.Content;

/// <summary>
/// The bought pictures the game began with stay in the repo and out of the app. So nothing that a game places may still ask for one: on a phone
/// it would only be a hole and a line in the log.
/// </summary>
[TestFixture]
public class OldPicturesTests
{
    private static readonly string Root = Path.GetFullPath(
        Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", ".."));
    private static string Read(params string[] path) => File.ReadAllText(Path.Combine([Root, "config", .. path]));

    /// <summary>Below this a picture comes from the old sheet (old_below in tile_themes_first_theme.yaml).</summary>
    private const int Old = 9000;

    private static readonly string[] Bought = ["src/Presentation/assets/sprites/", "src/Presentation/assets/sprites_16bf/", "src/Presentation/assets/tiles/"];

    [Test]
    public void TheAppIsPackedWithoutThem()
    {
        var left = Regex.Match(File.ReadAllText(Path.Combine(Root, "export_presets.cfg")), "^exclude_filter=\"(.*)\"$", RegexOptions.Multiline).Groups[1].Value
            .Split(',', StringSplitOptions.TrimEntries);
        foreach (var folder in Bought) Assert.That(left, Does.Contain(folder + "*"));
        // Two pictures of somebody else's game lie among the notes.
        Assert.That(left, Does.Contain("docs/*"));
    }

    [Test]
    public void TheGamesOwnSettingsDontNameThem()
    {
        Assert.That(Regex.Match(Read("game_settings.yaml"), "^tileset: \"(.*)\"", RegexOptions.Multiline).Groups[1].Value, Is.EqualTo("under_warden"));
        foreach (var text in new[] { Read("tilesets", "under_warden.yaml"), File.ReadAllText(Path.Combine(Root, "src/Presentation/assets/look/first_theme.json")) })
            foreach (var folder in Bought) Assert.That(text, Does.Not.Contain(folder));
    }

    [Test]
    public void NoFloorPlacesAnythingThatWearsOne()
    {
        var loader = new ContentLoader();
        var content = loader.LoadAll(Read("entities.yaml"));
        var entities = new EntityFactory();
        var items = new ItemFactory(content.Items, entities);
        var builder = new DungeonFloorBuilder(LevelTemplateRegistry.FromYaml(Read("level_templates.yaml")), new MonsterFactory(content.Monsters, entities, items),
            items, new ConsumableFactory(content.Consumables, entities), content.FloorItemPool, spellItemFactory: new SpellItemFactory(content.SpellItems, entities),
            boonTable: loader.LoadBoons(Read("depth_boons.yaml")), propRegistry: loader.LoadProps(Read("props.yaml")),
            signpostRegistry: SignpostMessageRegistry.FromYaml(Read("signpost_messages.yaml")), muralRegistry: MuralRegistry.FromYaml(Read("murals_inscriptions.yaml")),
            lootTagRegistry: LootTagRegistry.FromYaml(Read("loot_tags.yaml")), lootPolicy: LootPolicyConfig.FromYaml(Read("loot_policy.yaml")));

        var seen = new HashSet<string>();
        foreach (int seed in Enumerable.Range(1, 12))
            foreach (int depth in Enumerable.Range(1, 6))
            {
                var state = builder.Build(depth, new SeededRandom(seed * 7919 + depth));
                foreach (var p in state.Props)
                {
                    seen.Add(p.PropId);
                    foreach (int id in (p.TileLayout ?? []).Append(p.TileId).Append(p.OverlayTileId ?? 0).Where(id => id != 0))
                        Assert.That(id, Is.GreaterThanOrEqualTo(Old), $"{p.PropId} on floor {depth}, seed {seed}");
                }
            }
        Assert.That(seen, Has.Count.GreaterThan(15), "it hardly placed anything, so it proved nothing");
        TestContext.Out.WriteLine(string.Join(", ", seen.Order()));
    }
}
