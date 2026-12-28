using UnderWarden.Logic.AI;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Combat.StatusEffects;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using NUnit.Framework;

namespace UnderWarden.Tests.Core;

/// <summary>
/// The dead stay in state.Monsters as corpses, without a Fighter. AliveMonsters is cached for the turn, so it can hold
/// one that died a moment ago. Code that asks every monster for its Fighter therefore threw, the turn never ended, and
/// the game stood still. Each test puts a corpse where one of those places meets it.
/// </summary>
[TestFixture]
public class CorpseInTurnTests
{
    private static readonly int[] Seeds = Enumerable.Range(1, 12).ToArray();      // a roll can always miss

    private static MonsterFactory Factory()
    {
        var path = Path.GetFullPath(Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", "entities.yaml"));
        var bundle = new ContentLoader().LoadAllFromFile(path);
        var entities = new EntityFactory();
        return new MonsterFactory(bundle.Monsters, entities, new ItemFactory(bundle.Items, entities));
    }

    /// <summary>The player at 2,2, and the given monsters of the real game, who always hit and fall to one blow.</summary>
    private static GameState Arena(int seed, MonsterFactory factory, params (string Type, int X, int Y)[] placed)
    {
        var rng = new SeededRandom(seed);
        var map = GameMap.CreateArena(20, 20);
        var player = new Entity(0, "Player", 2, 2, blocksMovement: true);
        player.Add(new Fighter(hp: 500, strength: 12, dexterity: 14, constitution: 12, accuracy: 99, evasion: 1, damageMin: 3, damageMax: 3));
        map.RegisterEntity(player);
        var monsters = new List<Entity>();
        foreach (var (type, x, y) in placed)
        {
            var m = factory.Create(type, x, y, 6, rng)!;
            var f = m.Require<Fighter>();
            f.Hp = 1;
            m.GetOrAdd<AlertedState>();
            map.RegisterEntity(m);
            monsters.Add(m);
        }
        return new GameState(player, monsters, map, rng);
    }

    private static void Kill(GameState state, Entity monster, MonsterFactory factory)
    {
        for (int i = 0; i < 40 && !monster.Has<CorpseComponent>(); i++)
            TurnController.ProcessTurn(state, PlayerAction.Attack(monster), factory);
        Assert.That(monster.Has<CorpseComponent>(), Is.True, "the orc should lie dead");
        Assert.That(monster.Get<Fighter>(), Is.Null);
    }

    [Test]
    public void LargeSlimeSplits_WithACorpseOnTheFloor()
    {
        var factory = Factory();
        var state = Arena(7, factory, ("orc", 3, 2), ("large_slime", 2, 3));
        var slime = state.Monsters[1];
        slime.Require<Fighter>().Hp = slime.Require<Fighter>().MaxHp;
        Kill(state, state.Monsters[0], factory);

        slime.Require<Fighter>().Hp = 4;        // the next blow takes it under the mark where it splits
        SplitEvent? split = null;
        for (int i = 0; i < 40 && split == null; i++)
            split = TurnController.ProcessTurn(state, PlayerAction.Attack(slime), factory).Events.OfType<SplitEvent>().FirstOrDefault();

        Assert.That(split, Is.Not.Null, "it should have split");
        Assert.That(split!.ChildIds, Has.Count.GreaterThanOrEqualTo(2));
    }

    /// <summary>An enraged monster kills one that has not moved yet this turn.</summary>
    [Test]
    public void AMonsterKilledByAnother_HasNoTurnOfItsOwn()
    {
        var factory = Factory();
        int kills = 0;
        foreach (int seed in Seeds)
        {
            var state = Arena(seed, factory, ("orc", 12, 12), ("orc", 13, 12));
            Enrage(state.Monsters[0]);
            Assert.DoesNotThrow(() => TurnController.ProcessTurn(state, PlayerAction.Wait, factory), "seed " + seed);
            if (state.Monsters[1].Has<CorpseComponent>()) kills++;
        }
        Assert.That(kills, Is.GreaterThan(0), "no seed made the kill this test is about");
    }

    /// <summary>A second enraged monster looks for the nearest one, and a corpse from this same turn lies next to it.</summary>
    [Test]
    public void AnEnragedMonster_DoesNotAttackACorpse()
    {
        var factory = Factory();
        int kills = 0;
        foreach (int seed in Seeds)
        {
            var state = Arena(seed, factory, ("orc", 13, 12), ("orc", 12, 12), ("orc", 14, 12));
            var (victim, first, second) = (state.Monsters[0], state.Monsters[1], state.Monsters[2]);
            Enrage(first);
            Enrage(second);
            victim.GetOrAdd<SleepEffect>().RemainingTurns = 5;
            TurnResult? result = null;
            Assert.DoesNotThrow(() => result = TurnController.ProcessTurn(state, PlayerAction.Wait, factory), "seed " + seed);
            if (!victim.Has<CorpseComponent>()) continue;
            var died = result!.Events.OfType<DeathEvent>().Single(d => d.ActorId == victim.Id);
            if (died.KillerId != first.Id) continue;
            kills++;
            int after = result.Events.IndexOf(died);
            Assert.That(result.Events.Skip(after).OfType<AttackEvent>().Any(a => a.TargetId == victim.Id), Is.False, "seed " + seed);
        }
        Assert.That(kills, Is.GreaterThan(0), "no seed made the kill this test is about");
    }

    /// <summary>An ally of the player is an enemy of every monster, and a corpse has no side any more.</summary>
    [Test]
    public void AnAllyOfThePlayer_DoesNotAttackACorpse()
    {
        var factory = Factory();
        int kills = 0;
        foreach (int seed in Seeds)
        {
            var state = Arena(seed, factory, ("orc", 13, 12), ("orc", 12, 12), ("orc", 14, 12));
            var victim = state.Monsters[0];
            victim.GetOrAdd<SleepEffect>().RemainingTurns = 5;
            foreach (var ally in state.Monsters.Skip(1))
            {
                ally.Require<AiComponent>().Faction = FactionRegistry.PlayerAllyFaction;
                ally.Require<Fighter>().Accuracy = 99;
            }
            Assert.DoesNotThrow(() => TurnController.ProcessTurn(state, PlayerAction.Wait, factory), "seed " + seed);
            if (victim.Has<CorpseComponent>()) kills++;
        }
        Assert.That(kills, Is.GreaterThan(0), "no seed made the kill this test is about");
    }

    /// <summary>Fire burns on the square where a monster has just been killed by another.</summary>
    [Test]
    public void FireOnTheSquareOfAFreshCorpse_LeavesItAlone()
    {
        var factory = Factory();
        int kills = 0;
        foreach (int seed in Seeds)
        {
            // The victim comes first, so that only the fire meets the corpse.
            var state = Arena(seed, factory, ("orc", 13, 12), ("orc", 12, 12));
            var victim = state.Monsters[0];
            victim.GetOrAdd<SleepEffect>().RemainingTurns = 5;
            Enrage(state.Monsters[1]);
            state.GroundHazards.AddHazard(HazardType.Fire, 13, 12, 10, 5);
            foreach (var h in state.GroundHazards.Hazards.Values) h.JustPlaced = false;
            TurnResult? result = null;
            Assert.DoesNotThrow(() => result = TurnController.ProcessTurn(state, PlayerAction.Wait, factory), "seed " + seed);
            if (result!.Events.OfType<DeathEvent>().Any(d => d.ActorId == victim.Id && d.KillerId == state.Monsters[1].Id)) kills++;
            Assert.That(result.Events.OfType<DeathEvent>().Count(d => d.ActorId == victim.Id), Is.LessThanOrEqualTo(1), "nobody dies twice");
        }
        Assert.That(kills, Is.GreaterThan(0), "no seed made the kill this test is about");
    }

    /// <summary>A possessed corpse can be tapped, so that Spell-Break reaches it. Any other spell must simply fail there.</summary>
    [TestCase("lightning")]
    [TestCase("slow")]
    public void ASpellAimedAtACorpse_Fails(string spellId)
    {
        var factory = Factory();
        var state = Arena(7, factory, ("orc", 3, 2), ("orc", 12, 12));
        var orc = state.Monsters[0];
        Kill(state, orc, factory);
        List<TurnEvent>? events = null;
        Assert.DoesNotThrow(() => events = SpellResolver.Resolve(state.Player, new SpellEffect { SpellId = spellId, Range = 8 }, state, targetEntityId: orc.Id));
        Assert.That(events!.OfType<SpellEvent>().Any(e => e.Success), Is.False);
    }

    private static void Enrage(Entity monster)
    {
        monster.Add(new EnragedEffect { RemainingTurns = 8 });
        var f = monster.Require<Fighter>();
        f.Accuracy = 99;
        f.Hp = f.MaxHp;
    }
}
