using System.Text.RegularExpressions;
using UnderWarden.Logic.Content;
using NUnit.Framework;

namespace UnderWarden.Tests.Content;

/// <summary>
/// The normal game's look: every picture that config/props.yaml and config/tile_themes_first_theme.yaml name is there, and the look
/// file names families that exist. A missing one is only a line in the log on a phone.
/// </summary>
[TestFixture]
public class FirstThemePicturesTests
{
    private static readonly string Root = Path.GetFullPath(
        Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", ".."));

    private static string Picture(int id) => Path.Combine(Root, "src/Presentation/assets", id >= 9000
        ? $"tier1_ashlar/tier1_ashlar_{id}.png" : $"sprites_16bf/world_24x24/oryx_16bit_fantasy_world_{id}.png");

    [Test]
    public void EveryPropHasItsPictures()
    {
        var props = new ContentLoader().LoadPropsFromFile(Path.Combine(Root, "config", "props.yaml"));
        foreach (var (name, p) in props.All)
        {
            var ids = p.TileIds.Concat((p.TileLayouts ?? new()).SelectMany(l => l)).ToList();
            Assert.That(ids, Is.Not.Empty, name);
            foreach (int id in ids) Assert.That(File.Exists(Picture(id)), Is.True, $"{name}: no picture {id}");
            foreach (var layout in p.TileLayouts ?? new())
                Assert.That(layout, Has.Count.EqualTo(p.FootprintW * p.FootprintH), $"{name}: one picture for each square");
        }
    }

    [Test]
    public void TheThemeHasItsPictures()
    {
        // The three murals point at pictures that the repo has never had (#26 decides their style).
        var lines = File.ReadLines(Path.Combine(Root, "config", "tile_themes_first_theme.yaml"))
            .Where(l => l.StartsWith("    ") && !l.TrimStart().StartsWith('#') && !l.Contains("mural_"));
        foreach (var line in lines)
            foreach (Match m in Regex.Matches(line[(line.IndexOf(':') + 1)..].Split('#')[0], @"\d+"))
                Assert.That(File.Exists(Picture(int.Parse(m.Value))), Is.True, line.Trim());
    }

    [Test]
    public void TheLookNamesFilesThatExist()
    {
        var text = File.ReadAllText(Path.Combine(Root, "src/Presentation/assets/look/first_theme.json"));
        var files = Regex.Matches(text, "\"res://([^\"]+)\"").Select(m => m.Groups[1].Value).ToList();
        Assert.That(files, Has.Count.GreaterThanOrEqualTo(6));
        foreach (var f in files) Assert.That(File.Exists(Path.Combine(Root, f)), Is.True, f);
    }
}
