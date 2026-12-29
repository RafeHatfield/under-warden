using NUnit.Framework;
using UnderWarden.Logic.Content;

namespace UnderWarden.Tests.Content;

/// <summary>Which of the hero's four pictures shows: 1 and 2 standing, 3 and 4 walking. The files are counted the same way.</summary>
[TestFixture]
public class HeroGaitTests
{
    private const double Frame = 1 / 60.0;

    /// <summary>The pictures shown over so many seconds at so many squares a second, each with how long it stayed.</summary>
    private static List<(int Picture, double Held)> Shown(HeroGait gait, double seconds, double speed)
    {
        var runs = new List<(int, double)>();
        for (double t = 0; t < seconds - 1e-9; t += Frame)
        {
            int p = gait.Next(Frame, speed * Frame);
            if (runs.Count > 0 && runs[^1].Item1 == p) runs[^1] = (p, runs[^1].Item2 + Frame); else runs.Add((p, Frame));
        }
        return runs;
    }

    [Test]
    public void StandingHeBreathes()
    {
        var runs = Shown(new HeroGait(2, 2), HeroGait.Breath * 2, 0);
        Assert.That(runs.Select(r => r.Picture), Is.EqualTo(new[] { 1, 2, 1, 2 }).Or.EqualTo(new[] { 1, 2, 1, 2, 1 }));
        Assert.That(runs[0].Held, Is.GreaterThan(runs[1].Held), "he rests on the first");
    }

    [Test]
    public void AtWalkingSpeedEverySquareIsAStep()
    {
        var runs = Shown(new HeroGait(2, 2), 1.5, 1 / .15);                      // ten squares, .15 s each
        Assert.That(runs.Select(r => r.Picture), Is.EqualTo(new[] { 3, 4, 3, 4, 3, 4, 3, 4, 3, 4 }).Or.EqualTo(new[] { 3, 4, 3, 4, 3, 4, 3, 4, 3, 4, 3 }));
    }

    [Test]
    public void OnExploreHisFeetDoNotFlicker()
    {
        var runs = Shown(new HeroGait(2, 2), 1.5, 1 / .0375);
        Assert.That(runs.Count, Is.GreaterThan(6), "he does walk");
        Assert.That(runs.SkipLast(1).Min(r => r.Held), Is.GreaterThanOrEqualTo(HeroGait.ShortestStep - Frame / 2));
    }

    [Test]
    public void OneSquareAtATimeHeChangesFeet()
    {
        var gait = new HeroGait(2, 2);
        var first = Shown(gait, .15, 1 / .15); Shown(gait, .5, 0); var second = Shown(gait, .15, 1 / .15);
        Assert.That(second[0].Picture, Is.Not.EqualTo(first[0].Picture));
        Assert.That(new[] { first[0].Picture, second[0].Picture }, Is.All.GreaterThan(2));
    }

    [Test]
    public void HeStandsUpSoonAfterTheLastSquare()
    {
        var gait = new HeroGait(2, 2);
        Shown(gait, .15, 1 / .15);
        var after = Shown(gait, .5, 0);
        Assert.That(after[0].Picture, Is.GreaterThan(2)); Assert.That(after[0].Held, Is.LessThan(.1)); Assert.That(after[1].Picture, Is.EqualTo(1));
    }

    [Test]
    public void WithoutWalkingPicturesHeOnlyBreathes()
        => Assert.That(Shown(new HeroGait(2, 0), 2, 5).Select(r => r.Picture), Is.All.LessThan(3));

    [Test]
    public void EveryPictureIsShown()
    {
        var gait = new HeroGait(3, 3);
        var seen = Shown(gait, 3, 0).Concat(Shown(gait, 3, 1 / .15)).Select(r => r.Picture).Distinct().Order();
        Assert.That(seen, Is.EqualTo(new[] { 1, 2, 3, 4, 5, 6 }));
    }
}
