using System;
using System.Collections.Generic;
using System.Linq;
using Godot;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Map;

namespace UnderWarden.Presentation.Map;

/// <summary>
/// The wall's narrow right side, and lone wall squares drawn as round columns — ART-BIBLE §3.2.
///
/// THE SIDE. Every wall with floor to its east shows a strip <see cref="SideW"/> px wide, inside its
/// own cell, made from the wall's own face turned: courses run along the wall, lip at the cap, foot at
/// the floor. Both open ends are cut on ONE slope, the line from the roof's corner down to the floor
/// (half a cell down across the strip), so front and back are parallel. Where the wall runs into
/// another wall's face instead, the roof turns at the strip's inner edge and the same slope is the
/// corner between the two faces (<see cref="AddInsideCorner"/>).
///
/// Nothing here touches the floor's stones or their layout. Two things follow the new outline: the soft
/// contact shade beside a cut back corner (<see cref="ContactFade"/>), and the floor seen past that
/// corner, which is the same world-keyed bond run on (<see cref="ShowsFloorBehind"/>).
/// </summary>
public static partial class Tier1BoundaryWall
{
    /// <summary>Strip width, native px of a 32 px cell.</summary>
    private const int SideW = 6;
    /// <summary>
    /// Rows the cut falls per column. The true slope is 16 rows in 6 columns; three rows for every
    /// column is the same line in EQUAL steps, and equal steps are what make a steep pixel edge read
    /// as an edge: 3,3,2,3,3,2 reads as a chipped one.
    /// </summary>
    private const int CutStep = 3;
    /// <summary>An end stone is this many rows deep, in one tone: no joint or lit block may cross a cut.</summary>
    private const int EndStone = 17;
    private const float EdgeTone = 0.62f, JointTone = 0.7f;

    private const string SideNode = "Tier1Side", SideFloorNode = "Tier1SideFloor";
    private const string CornerFaceNode = "Tier1CornerFace", CornerSideNode = "Tier1CornerSide";
    private const string ColumnNode = "Tier1Column", ColumnShadeNode = "Tier1ColumnShade";
    private static readonly string[] SideNodes =
        { SideNode, SideFloorNode, CornerFaceNode, CornerSideNode, ColumnNode, ColumnShadeNode };

    private const string ColumnStem = "res://src/Presentation/assets/tier1_walls/tier1_wall_column";
    private const string SideShader = "res://src/Presentation/assets/shaders/wall_side.gdshader";

    /// <summary>
    /// Is the tier-1 boundary wall being laid? Set before the floor is painted, because the floor's
    /// contact shade and the shadow shapes have to agree with walls that are laid after them.
    /// </summary>
    public static bool Active { get; set; }

    private static bool Wall(GameMap map, int x, int y) => map.InBounds(x, y) && map.IsWallTile(x, y);
    private static bool Floor(GameMap map, int x, int y) => map.InBounds(x, y) && !map.IsWallTile(x, y);

    /// <summary>
    /// A wall square with floor on all four sides is drawn as a round column. Drawing only: the map
    /// still says Wall, so blocking, sight and pathing are what they were.
    /// </summary>
    public static bool IsColumn(GameMap map, int x, int y) => Active && Wall(map, x, y)
        && Floor(map, x, y - 1) && Floor(map, x, y + 1) && Floor(map, x - 1, y) && Floor(map, x + 1, y);

    /// <summary>Does this wall end on open floor at the back, so that its strip's back corner is cut?</summary>
    private static bool CutAtBack(GameMap map, int x, int y) => Active && Wall(map, x, y)
        && Floor(map, x, y - 1) && Floor(map, x + 1, y) && !IsColumn(map, x, y);

    /// <summary>Wall cells where floor shows: round a column, and past a cut back corner.</summary>
    public static bool ShowsFloorBehind(GameMap map, int x, int y) => IsColumn(map, x, y) || CutAtBack(map, x, y);

    /// <summary>Row where the side begins in strip column i when the back is open, and where it ends when the front is.</summary>
    private static int BackRow(int i) => i * CutStep;
    private static int FrontRow(int i) => T - (SideW - 1 - i) * CutStep;

    /// <summary>
    /// Beside a cut back corner the soft contact shade follows the cut instead of the old square
    /// outline. Shade only; null (no change) everywhere else.
    /// </summary>
    public static Func<int, int, int, double>? ContactFade(GameMap map, int x, int y)
    {
        bool south = CutAtBack(map, x, y + 1), west = CutAtBack(map, x - 1, y);
        if (!south && !west) return null;
        const double fall = SideW * CutStep;
        return (side, px, py) => side == 2 && south && px >= T - SideW ? 1.0 - (px - (T - SideW) + 1) / (double)SideW
                               : side == 3 && west && py < fall ? py / fall : 1.0;
    }

    /// <summary>The strip. False when the family has no face to turn.</summary>
    private static bool AddSide(Sprite2D s, Config cfg, GameMap map, int x, int y)
    {
        // Keyed like a north-south run, so the courses carry on from cell to cell.
        if (SideSource(cfg, x, y, y + 1) is not Image src) return false;
        bool cutBack = CutAtBack(map, x, y), cutFront = Floor(map, x, y + 1);
        var side = Blank(); var floor = Blank();
        Tier1AshlarFloor.Behind.TryGetValue((x, y), out var behind);
        Color plain = PlainTone(src), open = behind == null ? default : OpenFloorTone(behind);

        for (int i = 0; i < SideW; i++)
        {
            int px = T - SideW + i, from = cutBack ? BackRow(i) : 0, to = cutFront ? FrontRow(i) : T;
            for (int v = 0; v < from; v++)
                if (behind != null)
                {
                    // the floor's own colour, easing into the wall's soft shade along the cut
                    float d = 0.38f + 0.62f * Math.Min(1f, (i - v / (float)CutStep) / SideW);
                    var g = behind.GetPixel(px, v);
                    if (g.Luminance < open.Luminance * 0.8f) g = open;      // a crack in so small a sliver reads as a chip in the wall
                    floor.SetPixel(px, v, new Color(g.R * d, g.G * d, g.B * d, 1f));
                }
            for (int v = from; v < to; v++)
            {
                bool edge = i > 0 && ((cutBack && v < from + CutStep) || (cutFront && v >= to - CutStep));
                int fromEnd = Math.Min(cutBack ? v : T, cutFront ? T - 1 - v : T);
                side.SetPixel(px, v, edge ? Scale(plain, EdgeTone)
                                   : i == 0 || fromEnd > EndStone ? SideTexel(src, i, v)
                                   : fromEnd == EndStone ? Scale(plain, JointTone) : plain);
            }
        }
        // the lip: the cap's last column catches the light, as it does along every front face
        var cap = s.Texture.GetImage();
        for (int v = 0; v < (cutFront ? T / 2 : T); v++)
            side.SetPixel(T - SideW - 1, v, Scale(cap.GetPixel(T - SideW - 1, v), 1.35f));

        if (cutBack && behind != null)
            Overlay(s, SideFloorNode, floor, Tier1AshlarFloor.BehindMaterial.GetValueOrDefault((x, y)));
        Overlay(s, SideNode, side, SideMaterial());
        return true;
    }

    /// <summary>
    /// A strip that runs north into another wall's face. The roof turns at the strip's INNER edge, so in
    /// the cell above the side carries on up to that wall's lip and meets its face along the slope that
    /// falls from the lip to the foot.
    /// </summary>
    private static void AddInsideCorner(Config cfg, TileLayer layer, int x, int y)
    {
        if (!layer.TileSprites.TryGetValue((x, y - 1), out var un) || un is not Sprite2D up) return;
        if (!layer.TileSprites.TryGetValue((x + 1, y - 1), out var en) || en is not Sprite2D east) return;
        if ((east.GetNodeOrNull<Sprite2D>(FaceNode)?.Texture ?? east.Texture)?.GetImage() is not Image face) return;
        if (SideSource(cfg, x, y - 1, y) is not Image src) return;
        const int H = T / 2;
        var side = Blank(); var front = Blank();
        for (int v = H; v < T; v++)
            for (int i = 0; i < SideW; i++)
            {
                int px = T - SideW + i;
                int edge = H + (int)Math.Round((i + 0.5f) * H / SideW);     // the corner line at this column
                if (v >= edge)
                    side.SetPixel(px, v, SideTexel(src, i, v, v - edge < H / SideW && i > 0 ? EdgeTone : 1f));
                else if (face.GetPixel(SideW - 1 - i, v) is { A: > 0.01f } c)   // the wall behind, run on to the corner
                    front.SetPixel(px, v, new Color(c.R, c.G, c.B, 1f));
            }
        Overlay(up, CornerFaceNode, front, null, ReviewLighting.PropLightMask);
        Overlay(up, CornerSideNode, side, SideMaterial(), ReviewLighting.PropLightMask);
    }

    private static bool AddColumn(Sprite2D s, int x, int y)
    {
        if (!Tier1AshlarFloor.Behind.TryGetValue((x, y), out var floor)) return false;
        ClearOverlays(s);
        s.Texture = ImageTexture.CreateFromImage(floor);
        s.Material = Tier1AshlarFloor.BehindMaterial.GetValueOrDefault((x, y));
        s.FlipH = s.FlipV = false;
        s.LightMask = 1;                                                    // floor: it receives shadow
        s.AddChild(new Sprite2D { Name = ColumnShadeNode, Texture = GD.Load<Texture2D>(ColumnStem + "_contact.png"), Centered = s.Centered,
            Position = new Vector2(-8, -8), ZIndex = 1, TextureFilter = CanvasItem.TextureFilterEnum.Nearest });
        s.AddChild(new Sprite2D { Name = ColumnNode, Texture = GD.Load<Texture2D>(ColumnStem + ".png"), Centered = s.Centered,
            ZIndex = 2, LightMask = ReviewLighting.PropLightMask, TextureFilter = CanvasItem.TextureFilterEnum.Nearest });
        return true;
    }

    /// <summary>One pixel of the side: strip column i, cell row v. Two courses, breaking joint.</summary>
    private static Color SideTexel(Image src, int i, int v, float shade = 1f)
    {
        const int bed = 1 + (SideW - 1) / 2;
        int row = i == 0 ? T / 2 : T / 2 + 1 + i, u = i > bed ? (v + T / 2) % T : v;
        var c = src.GetPixel(u, row);
        if (c.A <= 0.01f) c = src.GetPixel(u, T - 3);
        float lum = c.R * 0.3f + c.G * 0.59f + c.B * 0.11f;
        bool joint = i > 0 && lum > 0.180f && lum < 0.196f
            && Math.Abs(src.GetPixel(u, T / 2 + 3).R - src.GetPixel(u, T / 2 + 6).R) < 0.004f;
        float k = shade * (i == 0 ? 2.1f : joint ? 1.12f : i == bed ? 0.95f : 1.32f - 0.12f * (i - 1) / (SideW - 2));
        return new Color(c.R * k, c.G * k, c.B * k, 1f);
    }

    /// <summary>The end stone's one tone: the middle of what the strip is made of, so it belongs to it.</summary>
    private static Color PlainTone(Image src)
    {
        var all = new List<Color>();
        for (int i = 1; i < SideW; i++) for (int v = 0; v < T; v++) all.Add(SideTexel(src, i, v));
        all.Sort((a, b) => (a.R + a.G + a.B).CompareTo(b.R + b.G + b.B));
        return all[all.Count * 6 / 10];
    }

    /// <summary>The middle tone of the floor seen past a cut back corner.</summary>
    private static Color OpenFloorTone(Image behind)
    {
        var all = new List<Color>();
        for (int i = 1; i < SideW; i++) for (int v = 0; v < BackRow(i); v++) all.Add(behind.GetPixel(T - SideW + i, v));
        all.Sort((a, b) => a.Luminance.CompareTo(b.Luminance));
        return all[all.Count / 2];
    }

    private static readonly Dictionary<string, Image> _sideSources = new();
    private static Image? SideSource(Config cfg, int x, int ya, int yb)
    {
        int ka = Key(cfg, cfg.SaltH, "h", x, ya), kb = Key(cfg, cfg.SaltH, "h", x, yb);
        if (!cfg.Face.TryGetValue($"{ka},{kb},0,0", out int id) || !_files.TryGetValue(id, out var file)) return null;
        if (!_sideSources.TryGetValue(cfg.Root + file, out var img))
        {
            if (GD.Load<Texture2D>(cfg.Root + file) is not Texture2D tex) return null;
            _sideSources[cfg.Root + file] = img = tex.GetImage();
        }
        return img;
    }

    private static Image Blank() => Image.CreateEmpty(T, T, false, Image.Format.Rgba8);
    private static Color Scale(Color c, float k) => new(Math.Min(1f, c.R * k), Math.Min(1f, c.G * k), Math.Min(1f, c.B * k), 1f);
    private static ShaderMaterial SideMaterial() => new() { Shader = GD.Load<Shader>(SideShader) };

    private static void Overlay(Sprite2D s, string name, Image img, ShaderMaterial? material, int lightMask = 1)
        => s.AddChild(new Sprite2D { Name = name, Texture = ImageTexture.CreateFromImage(img), Centered = s.Centered, Material = material,
               ZIndex = 1, LightMask = lightMask, TextureFilter = CanvasItem.TextureFilterEnum.Nearest });
}
