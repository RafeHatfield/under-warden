using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using NUnit.Framework;

namespace UnderWarden.Tests.ECS;

/// <summary>
/// Every object is drawn from its front, with its back to the wall behind it, so RoomPropPlacer must put each kind where its picture
/// fits (props.yaml wall_side): furniture never with its back to the room, hung things on the front of a wall, cobwebs in a top corner.
/// </summary>
[TestFixture]
public class PropWallSideTests
{
    private static readonly PropRegistry Registry = new ContentLoader().LoadPropsFromFile(Path.GetFullPath(
        Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", "props.yaml")));

    /// <summary>Every kind of room, several sizes, many seeds, with a corridor on the south side.</summary>
    private static IEnumerable<(string What, Room Room, GameMap Map, List<PlacedProp> Props)> Rooms()
    {
        foreach (var archetype in Enum.GetValues<RoomArchetype>())
            foreach (var (w, h) in new[] { (8, 8), (12, 7), (7, 12) })
                for (int seed = 0; seed < 25; seed++)
                {
                    var map = new GameMap(w + 6, h + 6, allWalls: true);
                    var room = new Room(3, 3, w, h) { Archetype = archetype };
                    for (int x = 3; x < 3 + w; x++)
                        for (int y = 3; y < 3 + h; y++)
                            map.SetTile(x, y, TileKind.Floor);
                    map.SetTile(room.CenterX, 3 + h, TileKind.Corridor);
                    var props = RoomPropPlacer.PlaceProps(room, map, depth: 2, Registry, new SeededRandom(seed));
                    yield return ($"{archetype} {w}x{h} seed {seed}", room, map, props);
                }
    }

    [Test]
    public void FurnitureNeverStandsAgainstASouthWallAlone()
    {
        int behind = 0;
        foreach (var (what, _, map, props) in Rooms())
            foreach (var p in props.Where(p => Registry.Get(p.PropId)!.WallSide == PropWallSide.Back))
            {
                bool north = Enumerable.Range(p.X, p.FootprintW).All(x => map.IsWallTile(x, p.Y - 1));
                bool side = map.IsWallTile(p.X - 1, p.Y) || map.IsWallTile(p.X + p.FootprintW, p.Y);
                bool south = map.IsWallTile(p.X, p.Y + p.FootprintH);
                Assert.That(north || side || !south, Is.True, $"{what}: {p.PropId} at {p.X},{p.Y} turns its back to the room");
                if (north) behind++;
            }
        Assert.That(behind, Is.GreaterThan(100), "furniture against the wall behind it");
    }

    [Test]
    public void HungThingsAreOnAWallFrontWithNothingStoodBeforeThem()
    {
        int hung = 0, webs = 0;
        foreach (var (what, room, map, props) in Rooms())
            foreach (var p in props)
            {
                var side = Registry.Get(p.PropId)!.WallSide;
                Assert.That(p.OnWallTop, Is.EqualTo(side is PropWallSide.Hung or PropWallSide.HungCorner), $"{what}: {p.PropId}");
                if (!p.OnWallTop) continue;
                hung++;
                Assert.That(map.GetTileKind(p.X, p.Y), Is.EqualTo(TileKind.Wall), $"{what}: {p.PropId} at {p.X},{p.Y} is not on a wall");
                Assert.That(map.IsWallTile(p.X, p.Y + 1), Is.False, $"{what}: {p.PropId} at {p.X},{p.Y} hangs where nobody sees it");
                Assert.That(props.Any(q => q != p && !q.OnWallTop && q.BlocksMovement
                                           && p.X >= q.X && p.X < q.X + q.FootprintW && q.Y <= p.Y + 1 && q.Y + q.FootprintH > p.Y + 1),
                            Is.False, $"{what}: something stands in front of {p.PropId} at {p.X},{p.Y}");
                if (side != PropWallSide.HungCorner) continue;
                webs++;
                Assert.That(p.X == room.X || p.X == room.X + room.Width - 1, Is.True, $"{what}: cobweb at {p.X},{p.Y} is not in a corner");
                Assert.That(p.FlipH, Is.EqualTo(p.X == room.X + room.Width - 1), $"{what}: cobweb at {p.X},{p.Y} faces out of its corner");
            }
        Assert.That(hung, Is.GreaterThan(100));
        Assert.That(webs, Is.GreaterThan(20));
    }

    [Test]
    public void NothingIsHungOnASecretDoor()
    {
        for (int seed = 0; seed < 40; seed++)
        {
            var map = new GameMap(14, 14, allWalls: true);
            var room = new Room(3, 3, 8, 8) { Archetype = RoomArchetype.ThroneRoom };
            for (int x = 3; x < 11; x++)
                for (int y = 3; y < 11; y++)
                    map.SetTile(x, y, TileKind.Floor);
            map.SetTile(room.CenterX, 11, TileKind.Corridor);
            for (int x = 3; x < 11; x += 2) map.SetTile(x, 2, TileKind.SecretDoor);
            foreach (var p in RoomPropPlacer.PlaceProps(room, map, depth: 2, Registry, new SeededRandom(seed)).Where(p => p.OnWallTop))
                Assert.That(map.GetTileKind(p.X, p.Y), Is.EqualTo(TileKind.Wall), $"seed {seed}: {p.PropId} hangs on a secret door");
        }
    }
}
