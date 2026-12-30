using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using NUnit.Framework;

namespace UnderWarden.Tests.Content;

/// <summary>
/// The signs and murals the game ships. A sign type with nothing to say at some depth would fall back to
/// "The signpost is worn smooth.", and a floor with no mural to choose from would leave a blank wall.
/// </summary>
[TestFixture]
public class SignsAndMuralsContentTests
{
    private static string Config(string name) =>
        Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", name);

    [Test]
    public void EverySignType_HasSomethingToSay_AtEveryDepth()
    {
        var signs = SignpostMessageRegistry.FromFile(Config("signpost_messages.yaml"));
        for (int depth = 1; depth <= 25; depth++)
            foreach (var type in signs.SignTypes)
                Assert.That(signs.GetRandomMessage(type, depth, new SeededRandom(depth)).Message,
                    Is.Not.EqualTo("The signpost is worn smooth."), $"{type} at depth {depth}");
    }

    [Test]
    public void EveryDepth_HasAFewMuralsToChooseFrom()
    {
        var murals = MuralRegistry.FromFile(Config("murals_inscriptions.yaml"));
        for (int depth = 1; depth <= 25; depth++)
            Assert.That(murals.GetAllForDepth(depth).Count, Is.GreaterThanOrEqualTo(3), $"depth {depth}");
        Assert.That(murals.GetAllForDepth(3).Select(m => m.Id).Distinct().Count(), Is.EqualTo(murals.GetAllForDepth(3).Count));
    }

    [Test]
    public void MuralText_LeavesTheWrappingToThePanel()
    {
        // A line break in the text shows up as a broken line in the panel, which is narrower than the file.
        var murals = MuralRegistry.FromFile(Config("murals_inscriptions.yaml"));
        for (int depth = 1; depth <= 25; depth++)
            foreach (var (id, text) in murals.GetAllForDepth(depth))
                Assert.That(text, Does.Not.Contain("\n"), id);
    }

    [TestCase("signpost_messages.yaml")]
    [TestCase("murals_inscriptions.yaml")]
    public void NothingIsLeftOfTheOlderStory_AndNoTypographicTells(string file)
    {
        var read = string.Join("\n", File.ReadAllLines(Config(file)).Where(l => !l.TrimStart().StartsWith('#')));
        Assert.That(Regex.IsMatch(read, "dragon|Crimson|Ruby|amulet|adventurer|Achievement", RegexOptions.IgnoreCase), Is.False);
        Assert.That(Regex.IsMatch(read, "[\u2014\u2013\u2026]"), Is.False);
    }
}
