using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using Godot;

namespace UnderWarden.Presentation.Map;

/// <summary>
/// The look of the normal game: the floor, walls, lamp and shadows that until now only review builds had (<see cref="ReviewBuildMarker"/>,
/// Main.LaunchCorridorScene). What it draws, and in which values, is in <see cref="Path"/>; the pictures are named in
/// config/tile_themes_first_theme.yaml and config/props.yaml.
///
/// A review room is one lit picture. A game floor is bigger, has doors that open and walls that turn out to be doors, and is replaced
/// at every staircase, so this class lays the same families over a floor that <see cref="DungeonRenderer"/> drew, and mends the
/// squares round a hidden door when it is found.
/// </summary>
public sealed class GameLook
{
    public const string Path = "res://src/Presentation/assets/look/first_theme.json";

    /// <summary>For marks that the player must read whatever the lamp does: no light on them, and no darkness either.</summary>
    public static readonly CanvasItemMaterial Unlit = new() { LightMode = CanvasItemMaterial.LightModeEnum.Unshaded };

    private readonly ReviewBuildMarker _set;
    private readonly ReviewLighting _lighting;

    private GameLook(ReviewBuildMarker set)
    {
        _set = set;
        _lighting = new ReviewLighting(set.Light);
    }

    /// <summary>The look, or null with a line in the log: then the game draws config/tile_themes.yaml as it always did.</summary>
    /// <param name="changes">Which of the look's changes to draw, for pictures (<see cref="LookChanges"/>). Null: what the file says.</param>
    public static GameLook? TryLoad(string? changes = null)
    {
        try
        {
            if (ReviewBuildMarker.Read(Path, changes) is { } set) return new GameLook(set);
            GD.PrintErr($"[Look] {Path} is missing: drawing the old look.");
        }
        catch (System.Exception ex)
        {
            GD.PrintErr($"[Look] {Path} is unreadable, drawing the old look: {ex.Message}");
        }
        return null;
    }

    public string ThemeConfigPath => _set.ThemeConfigPath;
    public int? TileSize => _set.TileSize;
    public float? TileScale => _set.TileScale;

    // The floor that is dressed now.
    private GameMap? _paint;
    private TileLayer? _layer;
    private int _seed;
    private TrafficField.Result? _worn;
    private Dictionary<(int X, int Y), FloorIncident> _plan = new();

    /// <summary>
    /// Dress a floor that DungeonRenderer.Render has just drawn, and hand back the lamp, which the caller keeps on the hero.
    /// </summary>
    public ReviewLighting Dress(TileLayer layer, GameState state, Node2D gameView, IMapRenderer renderer, int seed)
    {
        var clock = System.Diagnostics.Stopwatch.StartNew();
        _layer = layer;
        _seed = seed;
        _paint = PaintMap(state.Map);

        // Before anything is painted or shadowed, as in the review rooms: the floor's contact shade and the shadow shapes follow the
        // outlines of the walls that are laid last.
        Tier1BoundaryWall.Active = true;
        Tier1BoundaryWall.Quiet = true;

        _lighting.Detach();
        _lighting.Attach(gameView, renderer.TileWidth, renderer.TileHeight, state.ControlledEntity.X, state.ControlledEntity.Y);

        // Rock with no floor beside it can never be seen, and three quarters of a floor is that.
        foreach (var at in layer.TileSprites.Keys.ToList())
            if (_paint.IsWallTile(at.X, at.Y) && !ReviewLighting.TouchesFloor(_paint, at.X, at.Y) && layer.TileSprites.Remove(at, out var rock))
                rock.SafeFree();

        _worn = TrafficField.ComputeFromMap(_paint);
        var bake = Occlusion(out _plan);
        Report(LayFloor(bake));
        long floor = clock.ElapsedMilliseconds;
        Report(LayWalls());
        long walls = clock.ElapsedMilliseconds;

        string cast = _set.Occluders ?? "all";
        _lighting.AddOccluders(_paint, gameView, cast, edgesOnly: true);
        _lighting.AddPropOccluders(state.Props, layer, gameView, cast, solidOnly: true);
        _lighting.AddFeatureOccluders(layer, gameView, cast);
        foreach (var (x, y) in layer.DoorOverlaySprites.Keys) DoorChanged(state.Map, x, y);
        _lighting.AddPropLights(state.Props, gameView);
        int glows = _lighting.AddGlows(state.Props, layer, gameView, _set.Changes.Glows);
        _lighting.ShadowSoftness = _set.ShadowSoftness ?? 12f;
        _lighting.ShadowDarkness = _set.ShadowDarkness ?? 0.8f;
        _lighting.FireFlicker = _set.FireFlicker ?? true;

        Report($"[Look] dressed {state.Map.Width}x{state.Map.Height}: floor {floor} ms, walls {walls - floor} ms, all {clock.ElapsedMilliseconds} ms, "
               + $"{_lighting.OccluderCount} wall shadows, {_lighting.PropOccluderCount} object shadows, changes: {_set.Changes.Names} ({glows} glows)");
        return _lighting;
    }

    /// <summary>A door was opened, unlocked or found: it stops the light only while it is shut.</summary>
    public void DoorChanged(GameMap map, int x, int y)
        => _lighting.SetDoor(x, y, map.GetTileKind(x, y) != TileKind.DoorOpen, DungeonRenderer.RunsUpScreen(map, x, y));

    /// <summary>
    /// A piece of wall turned out to be a door. Its square becomes floor, and the walls and floor round it are laid again, because a
    /// wall's faces, ends and sides depend on what is beside it. The rest of the floor keeps its own paint.
    /// </summary>
    public void WallBecameDoor(int x, int y)
    {
        if (_paint == null || _layer == null) return;
        _paint.SetTile(x, y, TileKind.Floor);
        if (_layer.TileSprites.TryGetValue((x, y), out var node) && node is Sprite2D s)
        {
            foreach (var child in s.GetChildren()) child.SafeFree();
            s.LightMask = 1;
        }
        bool Near(int cx, int cy) => System.Math.Abs(cx - x) <= 2 && System.Math.Abs(cy - y) <= 2;
        Report(LayFloor(Occlusion(out _), Near));
        Report(LayWalls(Near));
    }

    /// <summary>
    /// The map as the painters should see it. They ask "wall or floor?", and a shut door is neither: it can't be walked through and it
    /// isn't wall, so its square would keep its placeholder and no worn path would lead to it. Here it is floor. A door that nobody has
    /// found yet is still wall. Squares under furniture stay marked, because paths go round them.
    /// </summary>
    private static GameMap PaintMap(GameMap map)
    {
        var paint = new GameMap(map.Width, map.Height, allWalls: true);
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
                if (!map.IsWallTile(x, y)) paint.SetTile(x, y, TileKind.Floor);
        foreach (var (x, y) in map.PropCells) paint.MarkPropCell(x, y);
        return paint;
    }

    private OcclusionBake Occlusion(out Dictionary<(int X, int Y), FloorIncident> plan)
    {
        // Null: the shade at a wall's foot is laid once. The review rooms lay it up to three times where the lamp doesn't reach from
        // where the hero starts, and here the lamp walks on while the paint stays.
        Tier1FloorOverlays.UseLighting(null);
        Report(Tier1FloorOverlays.Attach(_layer!, _paint!, _set.FloorOverlays!, _seed, out plan, out var bake,
                                         drawChannel: false, drawMarks: false, drawOcclusion: false));
        return bake;
    }

    private string LayFloor(OcclusionBake bake, System.Func<int, int, bool>? only = null)
        => Tier1AshlarFloor.Apply(_layer!, _paint!, _set.AshlarFloor!,
                                  (x, y) => _plan.TryGetValue((x, y), out var inc) && inc.Channel != ChannelKind.None,
                                  bake, only, _worn, _set.Changes.WornPath);

    private string LayWalls(System.Func<int, int, bool>? only = null)
        => Tier1BoundaryWall.Apply(_layer!, _paint!, _set.BoundaryWall!, _set.VoidChoice ?? 0,
                                   _set.WallBindings, _set.WallCap, _set.VoidRing, only, _worn);

    /// <summary>The families report in maps and tables, for review builds. The game logs their first line, and anything they refused.</summary>
    private static void Report(string text)
    {
        string first = text.Split('\n')[0];
        if (first.Contains("REFUSED") || first.Contains("NOT A")) GD.PrintErr(first);
        else GD.Print(first);
        Diag.Log(first);
    }
}
