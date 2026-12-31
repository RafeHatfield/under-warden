using NUnit.Framework;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Tests.Logic;

/// <summary>The words name what the walk stopped for. StoppedAt tells the screen where it is.</summary>
[TestFixture]
public class AutoExploreStoppedAtTests
{
    private static GameState Room(List<Entity> monsters)
    {
        var map = new GameMap(25, 25, allWalls: true);
        for (int x = 1; x < 24; x++) for (int y = 1; y < 24; y++) map.SetTile(x, y, TileKind.Floor);
        var player = new Entity(0, "Player", 2, 2, blocksMovement: true);
        player.Add(new Fighter(hp: 20, strength: 10, dexterity: 10, constitution: 10, accuracy: 2, evasion: 1, damageMin: 1, damageMax: 4));
        map.RegisterEntity(player);
        var state = new GameState(player, monsters, map, new SeededRandom(42)) { IsDungeonMode = true, CurrentDepth = 1 };
        state.RecomputeFov();
        return state;
    }

    private static void Stand(GameState state, int x, int y) { (state.Player.X, state.Player.Y) = (x, y); state.RecomputeFov(); }

    [Test]
    public void SaysWhereAThingLies_AndNothingOnceItIsKnown()
    {
        var state = Room(new());
        var sword = new Entity(5, "Sword", 20, 20);
        sword.Add(new Equippable(EquipmentSlot.MainHand));
        state.FloorItems.Add(sword);
        AutoExploreSystem.Activate(state);
        Assert.That(AutoExploreSystem.StoppedAt(state), Is.Null, "it is far away and in the dark");

        Stand(state, 17, 20);
        Assert.That(AutoExploreSystem.GetNextAction(state), Is.Null, "the walk stops for it");
        Assert.That(AutoExploreSystem.StoppedAt(state), Is.EqualTo((20, 20)));

        AutoExploreSystem.Activate(state);
        Assert.That(AutoExploreSystem.StoppedAt(state), Is.Null, "the next walk knows it");
    }

    [Test]
    public void AMonsterComesBeforeAThing()
    {
        var orc = new Entity(1, "Orc", 19, 20, blocksMovement: true);
        orc.Add(new Fighter(hp: 10, strength: 10, dexterity: 10, constitution: 10, accuracy: 2, evasion: 1, damageMin: 1, damageMax: 2));
        var state = Room(new() { orc });
        var sword = new Entity(5, "Sword", 20, 20);
        sword.Add(new Equippable(EquipmentSlot.MainHand));
        state.FloorItems.Add(sword);
        AutoExploreSystem.Activate(state);
        Stand(state, 17, 20);
        Assert.That(AutoExploreSystem.StoppedAt(state), Is.EqualTo((19, 20)));
    }
}
