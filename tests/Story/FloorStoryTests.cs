using NUnit.Framework;
using UnderWarden.Logic.Balance;
using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Persistence.Namespaces;
using UnderWarden.Logic.Story;

namespace UnderWarden.Tests.Story;

/// <summary>When the story piece of a floor is due, and that the floors hold what two of the pieces need.</summary>
[TestFixture]
public class FloorStoryTests
{
    private static GameState Floor(int depth, string? species = null, bool seen = true, bool onStairs = false, bool dungeon = true)
    {
        var map = new GameMap(12, 12);
        for (int x = 0; x < 12; x++)
            for (int y = 0; y < 12; y++) map.SetTile(x, y, TileKind.Floor);
        var player = new Entity(1, "Player", 5, 5, blocksMovement: true);
        player.Add(new Fighter(50));
        var monsters = new List<Entity>();
        if (species != null)
        {
            var monster = new Entity(2, species, 7, 5, blocksMovement: true);
            monster.Add(new Fighter(10));
            monster.Add(new SpeciesTag(species));
            monsters.Add(monster);
            if (seen) map.SetVisible(7, 5);
        }
        return new GameState(player, monsters, map, new SeededRandom(1), turnLimit: 1000)
        {
            IsDungeonMode = dungeon, CurrentDepth = depth, StairDown = onStairs ? new Entity(3, "Stairs", 5, 5) : new Entity(3, "Stairs", 1, 1),
        };
    }

    private static TurnResult Turn(params TurnEvent[] events) => new() { Events = [.. events] };
    private static readonly StoryData Nothing = new();

    private static StoryData Knows(params int[] floors)
    {
        var story = new StoryData();
        foreach (int f in floors) story.MarkTold(FloorStory.IdFor(f));
        return story;
    }

    [Test]
    public void Floor1_WaitsForALookRound_AndForQuiet()
    {
        var story = new FloorStory();
        for (int i = 1; i < FloorStory.TurnsToLookRound; i++) Assert.That(story.Read(Turn(), Floor(1), Nothing), Is.Null);
        Assert.That(story.Read(Turn(), Floor(1, "rat"), Nothing), Is.Null, "not with something coming at them");
        Assert.That(story.Read(Turn(), Floor(1, "rat", seen: false), Nothing), Is.EqualTo("floor_1"));
    }

    [Test]
    public void Floor2_IsToldOverAScroll()
    {
        var story = new FloorStory();
        Assert.That(story.Read(Turn(new PlayerItemUseEvent { Verb = "drink" }), Floor(2), Nothing), Is.Null);
        Assert.That(story.Read(Turn(new PlayerItemUseEvent { Verb = "read" }), Floor(2), Nothing), Is.EqualTo("floor_2"));
    }

    [TestCase("orc_grunt", true, "floor_3")]
    [TestCase("orc_grunt", false, null)]
    [TestCase("zombie", true, null)]
    public void Floor3_IsToldAtTheSightOfAnOrc(string species, bool seen, string? due) =>
        Assert.That(new FloorStory().Read(Turn(), Floor(3, species, seen), Nothing), Is.EqualTo(due));

    [Test]
    public void Floor4_IsReadOffTheNotice_AndNotOffAnyOtherSign()
    {
        var story = new FloorStory();
        Assert.That(story.Read(Turn(new SignpostReadEvent { SignType = "humor" }), Floor(4), Nothing), Is.Null);
        Assert.That(story.Read(Turn(new SignpostReadEvent { SignType = FloorStory.NoticeType }), Floor(4), Nothing), Is.EqualTo("floor_4"));
    }

    [Test]
    public void EveryFloor_TellsItOnTheStairsAtTheLatest([Values(1, 2, 3, 4, 5)] int depth) =>
        Assert.That(new FloorStory().Read(Turn(), Floor(depth, "rat", onStairs: true), Nothing), Is.EqualTo($"floor_{depth}"));

    [Test]
    public void OnceDue_ItStaysDue_UntilItHasBeenTold()
    {
        var story = new FloorStory();
        story.Read(Turn(new PlayerItemUseEvent { Verb = "read" }), Floor(2), Nothing);
        Assert.That(story.Read(Turn(), Floor(2), Nothing), Is.EqualTo("floor_2"), "something was in the way");
        Assert.That(story.Read(Turn(), Floor(2), Knows(2)), Is.Null);
    }

    [Test]
    public void WhatIsDueOnOneFloor_IsNotCarriedToTheNext_OrIntoANewRun()
    {
        var story = new FloorStory();
        story.Read(Turn(), Floor(2, onStairs: true), Nothing);
        Assert.That(story.Read(Turn(), Floor(3), Nothing), Is.Null);
        story.Read(Turn(), Floor(3, "orc_grunt"), Nothing);
        story.Reset();
        Assert.That(story.Read(Turn(), Floor(3), Nothing), Is.Null);
    }

    [Test]
    public void ItNeverBegins_OnTheWayDown_BelowFloor5_InATestRoom_OrTwice()
    {
        Assert.That(new FloorStory().Read(Turn(new DescendEvent { NewDepth = 3 }), Floor(2, onStairs: true), Nothing), Is.Null);
        Assert.That(new FloorStory().Read(Turn(), Floor(6, "orc_grunt", onStairs: true), Nothing), Is.Null);
        Assert.That(new FloorStory().Read(Turn(), Floor(3, "orc_grunt", dungeon: false), Nothing), Is.Null);
        Assert.That(new FloorStory().Read(Turn(), Floor(3, "orc_grunt", onStairs: true), Knows(3)), Is.Null);
    }

    // ── the floors themselves ────────────────────────────────────────────────────────

    private static string Read(string file) => File.ReadAllText(Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", file));

    private static DungeonFloorBuilder Builder(IReadOnlyDictionary<int, string>? notices)
    {
        var loader = new ContentLoader();
        var content = loader.LoadAll(Read("entities.yaml"));
        var entities = new EntityFactory();
        var items = new ItemFactory(content.Items, entities);
        return new DungeonFloorBuilder(LevelTemplateRegistry.FromYaml(Read("level_templates.yaml")), new MonsterFactory(content.Monsters, entities, items),
            items, new ConsumableFactory(content.Consumables, entities), content.FloorItemPool, spellItemFactory: new SpellItemFactory(content.SpellItems, entities),
            propRegistry: loader.LoadProps(Read("props.yaml")), signpostRegistry: SignpostMessageRegistry.FromYaml(Read("signpost_messages.yaml")), notices: notices);
    }

    [Test]
    public void Floor4_AlwaysHasItsNotice_ByTheStairs_AndIsTheSameFloorOtherwise()
    {
        var with = Builder(new Dictionary<int, string> { [4] = "Count your floors." });
        var without = Builder(null);
        for (int seed = 1; seed <= 25; seed++)
        {
            var floor = with.Build(4, new SeededRandom(seed));
            var plain = without.Build(4, new SeededRandom(seed));
            var notice = floor.Features.Single(f => f.Get<SignpostComponent>()?.SignType == FloorStory.NoticeType);
            Assert.That(notice.Get<SignpostComponent>()!.Message, Is.EqualTo("Count your floors."));
            Assert.That(Math.Max(Math.Abs(notice.X - floor.StairDown!.X), Math.Abs(notice.Y - floor.StairDown.Y)), Is.InRange(1, 4), $"seed {seed}");
            Assert.That(floor.Features.Where(f => f != notice).Select(f => (f.Name, f.X, f.Y)), Is.EqualTo(plain.Features.Select(f => (f.Name, f.X, f.Y))), $"seed {seed}");
            Assert.That(floor.Monsters.Select(m => (m.Name, m.X, m.Y)), Is.EqualTo(plain.Monsters.Select(m => (m.Name, m.X, m.Y))), $"seed {seed}");
        }
    }

    [Test]
    public void TheNotice_NeverBlocksTheWay()
    {
        for (int seed = 1; seed <= 300; seed++)
        {
            var map = MapGenerator.Generate(50, 50, 20, 5, 10, new SeededRandom(seed), null, 4);
            int before = Reachable(map, null);
            var notice = EntityPlacer.PlaceNotice(map, new EntityIdAllocator(1000), [map.PlayerSpawn, map.StairDownPos!.Value], "x");
            Assert.That(notice, Is.Not.Null, $"seed {seed}");
            Assert.That(Reachable(map, (notice!.X, notice.Y)), Is.EqualTo(before - 1), $"seed {seed}");
        }
    }

    [Test]
    public void Floor2_AlwaysHasAScroll()
    {
        var builder = Builder(null);
        for (int seed = 1; seed <= 25; seed++)
            Assert.That(builder.Build(2, new SeededRandom(seed)).FloorItems.Select(i => i.Name), Does.Contain("Scroll of Light"), $"seed {seed}");
    }

    private static int Reachable(GeneratedMap map, (int, int)? blocked)
    {
        var seen = new HashSet<(int X, int Y)> { map.PlayerSpawn };
        var next = new Queue<(int X, int Y)>(seen);
        while (next.TryDequeue(out var at))
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                {
                    var to = (X: at.X + dx, Y: at.Y + dy);
                    if (to == blocked || !map.Map.InBounds(to.X, to.Y)) continue;
                    bool door = map.Map.GetTileKind(to.X, to.Y) is TileKind.Door or TileKind.LockedDoor or TileKind.SecretDoor;
                    if ((door || map.Map.IsWalkable(to.X, to.Y)) && seen.Add(to)) next.Enqueue(to);
                }
        return seen.Count;
    }
}
