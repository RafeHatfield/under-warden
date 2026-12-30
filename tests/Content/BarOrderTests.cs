using NUnit.Framework;
using UnderWarden.Logic.Content;

namespace UnderWarden.Tests.Content;

[TestFixture]
public class BarOrderTests
{
    private const string Boots = BarOrder.Boots, Spirit = BarOrder.Spirit;
    private static string?[] Seat(BarOrder o, params string[] things) => o.Seat(new[] { Boots, Spirit }.Concat(things));

    [Test]
    public void BootsStandFirst_ThingsFillTheFront_AndTheSpiritOpensTheSecondRow()
    {
        var s = Seat(new BarOrder(), "a", "b", "c", "d", "e", "f", "g");
        Assert.That(s[..9], Is.EqualTo(new[] { Boots, "a", "b", "c", "d", "e", "f", Spirit, "g" }));
    }

    [Test]
    public void AThingUsedUp_LeavesItsPlaceEmpty_AndNothingElseMoves()
    {
        var o = new BarOrder(); Seat(o, "a", "b", "c");
        Assert.That(Seat(o, "a", "c")[..4], Is.EqualTo(new[] { Boots, "a", null, "c" }));
        Assert.That(Seat(o, "a", "c", "new")[..4], Is.EqualTo(new[] { Boots, "a", "new", "c" }));
    }

    [Test]
    public void Move_SwapsTwoThings_AndNewOnesDontShuffleThem()
    {
        var o = new BarOrder(); var s = Seat(o, "a", "b", "c");
        o.Move(s, 1, 3);
        Assert.That(s[..4], Is.EqualTo(new[] { Boots, "c", "b", "a" }));
        Assert.That(Seat(o, "new", "a", "b", "c")[..5], Is.EqualTo(new[] { Boots, "c", "b", "a", "new" }));
    }

    [Test]
    public void TheSpiritCanBePutInFront()
    {
        var o = new BarOrder(); var s = Seat(o, "a");
        o.Move(s, BarOrder.Across, 4);
        Assert.That(Array.IndexOf(Seat(o, "a", "b"), Spirit), Is.EqualTo(4));
    }

    [Test]
    public void AChosenPlaceIsKeptForAThingThatRanOut_WhileTheFrontHasOthers()
    {
        var o = new BarOrder(); var s = Seat(o, "potion", "b");
        o.Move(s, 1, 6);
        Assert.That(Seat(o, "b", "c")[6], Is.Null);
        Assert.That(Seat(o, "b", "c", "potion")[6], Is.EqualTo("potion"));
    }

    [Test]
    public void ASaveKeepsEveryPlace_AndANewRunOnlyTheChosenOnes()
    {
        var o = new BarOrder(); o.Begin(5); var s = Seat(o, "a", "b", "c");
        o.Move(s, 3, 6); o.Out = 2; o.Known = true;
        Seat(o, "b", "c");
        var back = BarOrder.Read(o.Write());
        back.Begin(5);
        Assert.That((back.Out, back.Known), Is.EqualTo((2, true)));
        Assert.That(Seat(back, "c", "b")[..7], Is.EqualTo(new[] { Boots, null, "b", null, null, null, "c" }));
        back.Begin(6);
        Assert.That(back.Out, Is.Zero);
        Assert.That(Seat(back, "c", "b")[..7], Is.EqualTo(new[] { Boots, "b", null, null, null, null, "c" }));
    }

    [Test]
    public void AFileThatCantBeRead_IsABarInItsFirstOrder()
    {
        Assert.That(Seat(BarOrder.Read("run x\n99 1 a\nfoo\n-1 0 b\n"), "a")[..2], Is.EqualTo(new[] { Boots, "a" }));
    }

    [Test]
    public void WhatFindsNoPlace_WaitsInTheBag_AndTakesTheFirstThatComesFree()
    {
        var things = Enumerable.Range(0, 25).Select(i => $"t{i}").ToArray();
        var o = new BarOrder();
        var s = Seat(o, things);
        Assert.That(s, Has.None.Null);
        Assert.That(s, Has.Length.EqualTo(21).And.Not.Contains("t19"));
        int free = Array.IndexOf(s, "t4");
        Assert.That(Seat(o, things.Where(t => t != "t4").ToArray())[free], Is.EqualTo("t19"));
    }
}
