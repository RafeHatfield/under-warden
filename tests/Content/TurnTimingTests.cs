using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Map;
using NUnit.Framework;

namespace UnderWarden.Tests.Content;

[TestFixture]
public class TurnTimingTests
{
    private const int Sasha = 1;
    private static MoveEvent Move(int id) => new() { ActorId = id, FromX = 0, FromY = 0, ToX = 1, ToY = 0 };
    private static AttackEvent Hit(int from, int to, int damage = 3) => new() { ActorId = from, TargetId = to, Hit = true, Damage = damage };

    [Test]
    public void EveryoneWhoOnlyWalksDoesSoAtOnce()
    {
        var score = TurnTiming.Of(new TurnEvent[] { Move(Sasha), Move(2), Move(3), Move(4) }, Sasha);
        Assert.That(score.Total, Is.EqualTo(TurnTiming.Step).Within(1e-5));
        Assert.That(score.Events, Has.All.Matches<TurnTiming.Timed>(t => t.Start == 0));
    }

    [Test]
    public void AFastOneTakesHisSecondStepAfterHisFirst()
    {
        var score = TurnTiming.Of(new TurnEvent[] { Move(2), Move(2) }, Sasha);
        Assert.That(score.Events[1].Start, Is.EqualTo(TurnTiming.Step).Within(1e-5));
        Assert.That(score.Total, Is.EqualTo(2 * TurnTiming.Step).Within(1e-5));
    }

    [Test]
    public void ThreeBlowsOverlapAndKeepTheirOrder()
    {
        var score = TurnTiming.Of(new TurnEvent[] { Hit(Sasha, 2), Hit(2, Sasha), Hit(3, Sasha) }, Sasha);
        Assert.That(score.Total, Is.LessThan(3 * TurnTiming.Blow));
        Assert.That(score.Events[0].Beat, Is.LessThan(score.Events[1].Beat));
        Assert.That(score.Events[1].Beat, Is.LessThan(score.Events[2].Beat));
        // Nobody starts to answer before the blow being answered has landed.
        Assert.That(score.Events[1].Start, Is.GreaterThan(score.Events[0].Beat));
    }

    [Test]
    public void WhoeverStrikesTwiceWaitsForHimself()
    {
        var score = TurnTiming.Of(new TurnEvent[] { Hit(Sasha, 2), Hit(Sasha, 2) }, Sasha);
        Assert.That(score.Events[1].Start, Is.GreaterThanOrEqualTo(TurnTiming.Blow));
    }

    [Test]
    public void AKillIsShownAfterItsBlowAndDoesNotHoldThePlayer()
    {
        var score = TurnTiming.Of(new TurnEvent[] { Hit(Sasha, 2), new DeathEvent { ActorId = 2, KillerId = Sasha } }, Sasha);
        Assert.That(score.Events[1].Start, Is.GreaterThanOrEqualTo(score.Events[0].Beat));
        Assert.That(score.Total, Is.EqualTo(TurnTiming.Blow).Within(1e-5));
    }

    [Test]
    public void HisOwnDeathIsWaitedFor()
    {
        var score = TurnTiming.Of(new TurnEvent[] { Hit(2, Sasha), new DeathEvent { ActorId = Sasha, KillerId = 2 } }, Sasha);
        Assert.That(score.Total, Is.GreaterThanOrEqualTo(score.Events[1].Start + TurnTiming.Fade));
    }

    [Test]
    public void HurryingShortensAWalkAndABlowAlike()
    {
        var events = new TurnEvent[] { Move(Sasha), Hit(2, Sasha) };
        Assert.That(TurnTiming.Of(events, Sasha, 0.5f).Total, Is.EqualTo(TurnTiming.Of(events, Sasha).Total / 2).Within(1e-5));
    }

    [Test]
    public void NothingToShowTakesNoTime() => Assert.That(TurnTiming.Of(Array.Empty<TurnEvent>(), Sasha).Total, Is.Zero);
}

[TestFixture]
public class ShownHealthTests
{
    [Test]
    public void FallsWhenTheBlowIsShownAndNotWhenItIsDecided()
    {
        var orc = new Entity(2, "Orc", 1, 0);
        var fighter = new Fighter(hp: 20);
        orc.Add(fighter);
        var player = new Entity(1, "Sasha", 0, 0);
        player.Add(new Fighter(hp: 30));
        var state = new GameState(player, new List<Entity> { orc }, new GameMap(5, 5), new SeededRandom(1));
        var shown = new ShownHealth();
        shown.Settle(state);

        int before = shown.Of(orc);
        fighter.TakeDamage(5);
        Assert.That(shown.Of(orc), Is.EqualTo(before));
        Assert.That(shown.Apply(new AttackEvent { ActorId = 1, TargetId = 2, Hit = true, Damage = 5 }), Is.EqualTo((2, -5)));
        Assert.That(shown.Of(orc), Is.EqualTo(before - 5));

        // Something that no event told of is put right at the end of the turn.
        fighter.TakeDamage(2);
        shown.Settle(state);
        Assert.That(shown.Of(orc), Is.EqualTo(fighter.Hp));
    }
}
