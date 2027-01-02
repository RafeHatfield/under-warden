using System.Text.RegularExpressions;
using NUnit.Framework;
using UnderWarden.Logic.Persistence;
using UnderWarden.Logic.Story;
using UnderWarden.Tests.Persistence;

namespace UnderWarden.Tests.Story;

/// <summary>The scenes the game ships, and the part of the save that remembers which have been told.</summary>
[TestFixture]
public class StorySceneTests
{
    private static IReadOnlyDictionary<string, StoryScene> Shipped() => StoryScene.LoadFromYaml(File.ReadAllText(
        Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", "story", "scenes.yaml")));

    [Test]
    public void TheOpening_IsFiveTaps_WordForWord()
    {
        // Settled by Rafe on January 1, 2027. A change here is a change to what was settled.
        var said = Shipped()[StoryScene.Opening].Screens.Select(s => string.Join(" / ", s.Select(t => $"{t.By}: {t.Words}")));
        Assert.That(said, Is.EqualTo(new[]
        {
            "Lady: No more procrastination, dearest. You owe me a soul, and time is now officially running short.",
            "Sasha: I'm not ready. / Lady: Four years among the vines, learning the way down to the dead. You were never here for the grapes.",
            "Lady: You took Anik with you on a small job of mine, and you came home alone. They've nearly finished with her. Bring her home and we're even.",
            "Wand: She didn't say please. / Sasha: She said dearest. That's worse.",
            "Wand: So we're going, then. / Sasha: Get your coat. / Wand: I'm a wand.",
        }));
    }

    [Test]
    public void TheFirstFiveFloors_HaveOnePieceEach_WordForWord()
    {
        // Settled by Rafe on December 31, 2026.
        var shipped = Shipped();
        var said = Enumerable.Range(1, FloorStory.LastFloor).Select(f => string.Join(" | ", shipped[FloorStory.IdFor(f)].Screens
            .Select(s => string.Join(" / ", s.Select(t => $"{t.By}: {t.Words}")))));
        Assert.That(said, Is.EqualTo(new[]
        {
            "Wand: Gods don't ask, Boss. People ask them. / Sasha: She seemed to manage.",
            "Sasha: Anik used to do the reading. / Wand: I know, Boss. You're doing fine.",
            "Sasha: Who are they guarding this from? Us? / Wand: Everything underneath us, Boss.",
            "Notice: To all staff: our count is one higher than it should be. Kindly check your floors.",
            "Wand: If it was her job, why is it your debt? / Sasha: Because I came home.",
        }));
    }

    [Test]
    public void TheFirstDeath_IsFourExchangesAndALetter_WordForWord()
    {
        // Settled by Rafe on December 31, 2026. The letter's own words are held in MemoDeliveryEvaluatorTests.
        var said = Shipped()[StoryScene.FirstDeath].Screens.Select(s => string.Join(" / ", s.Select(t => $"{t.By}: {t.Words}")));
        Assert.That(said, Is.EqualTo(new[]
        {
            "Sasha: How long was I out? / Wand: Long enough. Eat something.",
            "Sasha: I died. / Wand: You did. You're not finished, so you don't get to stay dead.",
            "Sasha: You sound tired. / Wand: I'm a wand, Boss.",
            $"Letter: {UnderWarden.Logic.Content.MemoDeliveryEvaluator.FirstLetter}",
            "Wand: Are you going to answer that? / Sasha: It'll light the stove.",
        }));
    }

    [Test]
    public void APiece_IsEitherSaidOrWrittenUp()
    {
        var shipped = Shipped();
        Assert.That(shipped["floor_2"].AsVoiceLine(), Is.EqualTo("- Anik used to do the reading.\nI know, Boss. You're doing fine."));
        Assert.That(shipped["floor_2"].Notice, Is.Null);
        Assert.That(shipped["floor_4"].Notice, Does.StartWith("To all staff"));
        Assert.That(() => shipped["floor_4"].AsVoiceLine(), Throws.InvalidOperationException);
        Assert.That(() => shipped[StoryScene.Opening].AsVoiceLine(), Throws.InvalidOperationException, "the Lady isn't in the Paths");
    }

    [Test]
    public void TheLady_NeverAcknowledgesTheWand()
    {
        // Her tell, in every scene there will ever be: they never share a screen, and she never says a word about her.
        foreach (var (id, scene) in Shipped())
            foreach (var screen in scene.Screens.Where(s => s.Any(t => t.By == StorySpeaker.Lady)))
            {
                Assert.That(screen.Any(t => t.By == StorySpeaker.Wand), Is.False, id);
                Assert.That(screen.Where(t => t.By == StorySpeaker.Lady).Any(t => Regex.IsMatch(t.Words, "wand|Hollowmark|brass", RegexOptions.IgnoreCase)), Is.False, id);
            }
    }

    [Test]
    public void Scenes_HaveNoTypographicTells()
    {
        foreach (var (id, scene) in Shipped())
            foreach (var turn in scene.Screens.SelectMany(s => s).Where(t => t.By != StorySpeaker.Letter))   // that is a key, not words
                Assert.That(Regex.IsMatch(turn.Words, "[\u2014\u2013\u2026*`_#]"), Is.False, $"{id}: {turn.Words}");
    }

    [TestCase("x:\n  - \"Anik: Twelve years.\"")]
    [TestCase("x:\n  - \"Twelve years.\"")]
    [TestCase("x:\n  - \"\"")]
    public void ARowThatNobodySays_IsAMistake(string yaml) => Assert.That(() => StoryScene.LoadFromYaml(yaml), Throws.TypeOf<FormatException>());

    // ── remembering ──────────────────────────────────────────────────────────────────

    private string _dir = "";
    [SetUp] public void SetUp() => Directory.CreateDirectory(_dir = Path.Combine(Path.GetTempPath(), "uw_story_" + Guid.NewGuid()));
    [TearDown] public void TearDown() => Directory.Delete(_dir, recursive: true);

    [Test]
    public void WhatWasTold_IsRemembered_AndToldOnlyOnce()
    {
        var where = new FakePersistencePathProvider(_dir);
        var state = PersistentRunState.LoadFromDisk(where);
        Assert.That(state.Story.WasTold(StoryScene.Opening), Is.False);
        Assert.That(state.Story.MarkTold(StoryScene.Opening), Is.True);
        Assert.That(state.Story.MarkTold(StoryScene.Opening), Is.False);
        state.Flush(where);

        var again = PersistentRunState.LoadFromDisk(where);
        Assert.That(again.Story.WasTold(StoryScene.Opening), Is.True);
        again.Story.Forget();
        again.Flush(where);
        Assert.That(PersistentRunState.LoadFromDisk(where).Story.WasTold(StoryScene.Opening), Is.False);
    }

    [Test]
    public void ASaveFromBeforeTheStory_KeepsItsRuns_AndHasBeenToldNothing()
    {
        var where = new FakePersistencePathProvider(_dir);
        File.WriteAllText(where.GetMainSaveFilePath(),
            """{"schema_version":1,"saved_at":"2026-12-31T00:00:00+00:00","namespaces":{"run_counter":{"schema_version":1,"data":{"total_runs":7}}}}""");
        var complaints = new List<string>();
        var state = PersistentRunState.LoadFromDisk(where, complaints.Add);
        Assert.That(complaints, Is.Empty);
        Assert.That(state.RunCounter.TotalRuns, Is.EqualTo(7));
        Assert.That(state.Story.Told, Is.Empty);
    }
}
