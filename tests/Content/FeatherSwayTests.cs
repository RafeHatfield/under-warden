using NUnit.Framework;
using UnderWarden.Logic.Content;

namespace UnderWarden.Tests.Content;

/// <summary>The feather in the hero's hat, by what shows: how far it is bent (0 hangs, 3 is rest, 9 lies over the crown) and which way its tip curls.</summary>
[TestFixture]
public class FeatherSwayTests
{
    private const double Frame = 1 / 60.0, Walk = 32 / .15;

    /// <summary>The bends shown over so many seconds with his head moving like this.</summary>
    private static List<int> Bends(FeatherSway sway, double seconds, double right = 0, double up = 0)
    {
        var shown = new List<int>();
        for (double t = 0; t < seconds - 1e-9; t += Frame) { sway.Next(Frame, right, up); shown.Add(sway.Bend); }
        return shown;
    }

    [Test]
    public void StandingItDriftsAndNoMore()
    {
        var sway = new FeatherSway(); var tips = new HashSet<int>();
        for (double t = 0; t < 10; t += Frame) { sway.Next(Frame, 0, 0); tips.Add(sway.Curl); Assert.That(sway.Bend, Is.InRange(FeatherSway.RestBend - 1, FeatherSway.RestBend + 1)); }
        Assert.That(tips.Count, Is.GreaterThan(1), "the tip moves");
    }

    [Test]
    public void WalkingItTrailsBehindHim()
    {
        Assert.That(Bends(new FeatherSway(), .6, right: Walk).Max(), Is.GreaterThanOrEqualTo(7), "to our right: over the crown");
        Assert.That(Bends(new FeatherSway(), .6, right: -Walk).Max(), Is.LessThanOrEqualTo(FeatherSway.RestBend), "to our left: out behind");
        Assert.That(Bends(new FeatherSway(), .6, up: Walk).Min(), Is.Zero, "up the screen: down");
        Assert.That(Bends(new FeatherSway(), .6, up: -Walk).Max(), Is.GreaterThanOrEqualTo(5), "down the screen: up");
    }

    [Test]
    public void WhenHeStopsItSwingsPastAndSettles()
    {
        var sway = new FeatherSway(); Bends(sway, .6, right: Walk);
        var after = Bends(sway, 3);
        Assert.That(after.Take(60).Min(), Is.LessThan(FeatherSway.RestBend), "past");
        Assert.That(after.Skip(120), Is.All.InRange(FeatherSway.RestBend - 1, FeatherSway.RestBend + 1), "settled");
    }

    [Test]
    public void AKnockThrowsItUp()
    {
        var sway = new FeatherSway(); Bends(sway, .5); sway.Knock();
        Assert.That(Bends(sway, .4).Max(), Is.GreaterThanOrEqualTo(5));
    }

    [Test]
    public void AWhipGoesTheWayHeTurns()
    {
        var left = new FeatherSway(); left.Whip(false); var right = new FeatherSway(); right.Whip(true);
        Assert.That(Bends(left, .15).Max(), Is.GreaterThan(Bends(right, .15).Max()));
    }

    /// <summary>Explore, a slow phone, a frame that took a second: always a picture that is drawn, and never stuck.</summary>
    [Test]
    public void NothingThrowsItOff([Values(1 / 120.0, 1 / 30.0, 1 / 8.0, 1.0)] double frame)
    {
        var sway = new FeatherSway(); var luck = new Random(3);
        for (int i = 0; i < 2000; i++)
        {
            sway.Next(frame, luck.Next(-3000, 3000), luck.Next(-3000, 3000)); if (i % 7 == 0) sway.Knock();
            Assert.That(sway.Bend, Is.InRange(0, FeatherSway.Bends.Length - 1)); Assert.That(sway.Curl, Is.InRange(0, FeatherSway.Curls.Length - 1));
        }
        for (double t = 0; t < 6; t += frame) sway.Next(frame, 0, 0);
        Assert.That(sway.Bend, Is.InRange(FeatherSway.RestBend - 1, FeatherSway.RestBend + 1));
    }

    /// <summary>However many frames a second, he looks much the same.</summary>
    [Test]
    public void ItKeepsTimeAtAnyFrameRate()
    {
        int Furthest(double frame) { var s = new FeatherSway(); int most = 0; for (double t = 0; t < .45; t += frame) { s.Next(frame, Walk, 0); most = Math.Max(most, s.Bend); } return most; }
        Assert.That(Furthest(1 / 30.0), Is.EqualTo(Furthest(1 / 120.0)).Within(1));
    }
}
