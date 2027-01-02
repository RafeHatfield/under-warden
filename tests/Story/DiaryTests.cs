using System.Text.RegularExpressions;
using NUnit.Framework;
using UnderWarden.Logic.Persistence;
using UnderWarden.Logic.Persistence.Namespaces;
using UnderWarden.Logic.Story;
using UnderWarden.Tests.Persistence;

namespace UnderWarden.Tests.Story;

/// <summary>Sasha's diary as the game ships it, and the letters that are copied into it.</summary>
[TestFixture]
public class DiaryTests
{
    private static string Repo(params string[] path) => File.ReadAllText(Path.Combine([TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", .. path]));
    private static Diary Shipped() => Diary.LoadFromYaml(Repo("config", "story", "diary.yaml"));
    private static PendingMemo Letter(string key, int n) => new(key, $"Subject {n}", $"Body {n}", n);

    [Test]
    public void ThePages_AreTheSettledOnes_WordForWord()
    {
        // Rafe settled them on December 31, 2026, and the story document has them as he did. There Hollowmark is in italics.
        var document = Repo("docs", "story", "THE_UNDER_WARDEN_story.md").Replace("\r", "");
        int from = document.IndexOf("### Sasha's diary\n", StringComparison.Ordinal), until = document.IndexOf("\n---", from, StringComparison.Ordinal);
        var settled = Regex.Matches(document[from..until], @"^#### (.+)\n\n((?:>.*\n?)+)", RegexOptions.Multiline)
            .Select(m => m.Groups[1].Value + ": " + string.Join(" / ", m.Groups[2].Value.Split('\n').Select(r => r.TrimStart('>').Trim()).Where(r => r != "")));
        var inTheGame = Shipped().All.Select(p => p.Heading + ": " + string.Join(" / ", p.Rows.Select(r => r.By == StorySpeaker.Wand ? $"*{r.Words}*" : r.Words)));
        Assert.That(inTheGame, Is.EqualTo(settled));
        Assert.That(Shipped().All, Has.Count.EqualTo(1 + FloorStory.LastFloor));
    }

    [Test]
    public void APage_IsThereOnceItsPieceHasBeenTold_AndInTheOrderOfTheBook()
    {
        var (diary, story) = (Shipped(), new StoryData());
        Assert.That(diary.Written(story), Is.Empty);
        story.MarkTold(FloorStory.IdFor(2));
        story.MarkTold(StoryScene.Opening);
        story.MarkTold("something later");
        Assert.That(diary.Written(story).Select(p => p.Heading), Is.EqualTo(new[] { "Home", "Floor 2" }));
    }

    [Test]
    public void EveryPiece_HasItsPage_AndEveryPageItsPiece()
    {
        Assert.That(Shipped().All.Select(p => p.Id), Is.EquivalentTo(StoryScene.LoadFromYaml(Repo("config", "story", "scenes.yaml")).Keys.Where(k => k != StoryScene.FirstDeath)),
            "the first death has no page, only its letter");
    }

    [Test]
    public void ALetterThatWasRead_IsKept_AndIsStillThereAfterASave()
    {
        string dir = Path.Combine(Path.GetTempPath(), "uw_diary_" + Guid.NewGuid());
        Directory.CreateDirectory(dir);
        try
        {
            var where = new FakePersistencePathProvider(dir);
            var state = PersistentRunState.LoadFromDisk(where);
            state.UnderWarden.PendingMemos.AddRange([Letter("a", 1), Letter("b", 2)]);
            state.UnderWarden.Keep(Letter("a", 1));
            state.MarkDirty();
            state.Flush(where);

            var again = PersistentRunState.LoadFromDisk(where).UnderWarden;
            Assert.That(again.KeptMemos, Is.EqualTo(new[] { Letter("a", 1) }));
            Assert.That(again.PendingMemos, Is.EqualTo(new[] { Letter("b", 2) }));
        }
        finally { Directory.Delete(dir, recursive: true); }
    }

    [Test]
    public void ALetterThatSaysTheSameAgain_IsNotCopiedInTwice()
    {
        var data = new UnderWardenData();
        data.PendingMemos.AddRange([Letter("a", 1), Letter("a", 1) with { DeliveredRun = 9 }, Letter("a", 2)]);
        while (data.PendingMemos.Count > 0) data.Keep(data.PendingMemos[0]);
        data.Keep(Letter("a", 3));   // never came
        Assert.That(data.PendingMemos, Is.Empty);
        Assert.That(data.KeptMemos.Select(k => k.Subject), Is.EqualTo(new[] { "Subject 1", "Subject 2" }));
    }

    [Test]
    public void WhenThereAreTooMany_TheFirstOfEachKindStays()
    {
        var data = new UnderWardenData();
        data.PendingMemos.Add(Letter("once", 0));
        for (int i = 1; i <= UnderWardenData.MostKept + 10; i++) data.PendingMemos.Add(Letter("often", i));
        while (data.PendingMemos.Count > 0) data.Keep(data.PendingMemos[0]);
        Assert.That(data.KeptMemos, Has.Count.EqualTo(UnderWardenData.MostKept));
        Assert.That(data.KeptMemos.Take(3).Select(k => k.DeliveredRun), Is.EqualTo(new[] { 0, 1, 13 }));
        Assert.That(data.KeptMemos[^1].DeliveredRun, Is.EqualTo(UnderWardenData.MostKept + 10));
    }
}
