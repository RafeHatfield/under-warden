using System.Collections.Generic;
using System.Text.Json;
using Godot;

namespace UnderWarden.Presentation.Map;

/// <summary>
/// Tries on top of the look Rafe approved (main at 1c95c78b, December 27, 2026). Each is one block under "changes" in
/// assets/look/first_theme.json, does nothing when its block is missing, and never edits a picture. Taking a block out takes that
/// change out. "changesOn": false takes them all out, and the game then draws exactly what it drew before.
///
/// For pictures: --look-changes off, or a list of the ones to keep, such as --look-changes wornPath,glows.
/// </summary>
public sealed class LookChanges
{
    public static readonly LookChanges None = new();

    /// <summary>Worn paths: how much of their shine and of their change of hue is kept. 1 and 1 is the approved floor.</summary>
    public (float Shine, float Hue)? WornPath { get; private init; }

    /// <summary>The same mark is not drawn twice on one wall within this many squares. 0: it may be.</summary>
    public int MarkSpacing { get; private init; }

    /// <summary>Dark things that sink into a dark wall: how many times more light their pictures take, by picture.</summary>
    public IReadOnlyDictionary<int, float> Lift { get; private init; } = new Dictionary<int, float>();

    /// <summary>How far, in art pixels, the outer rock fades into the dark before it ends. 0: it ends in a straight line.</summary>
    public int RockFade { get; private init; }

    /// <summary>Things whose pictures already show a flame, embers or a glow, and the small steady light each one gives.</summary>
    /// <param name="Own">How much of its own color it keeps whatever the lamp does, 0 to 1.</param>
    /// <param name="OwnFrom">Only the pixels at least this much redder than blue keep it (0 to 1). 0: the greener ones do.</param>
    /// <param name="Y">Where the light sits, in art pixels from the top of the square.</param>
    /// <param name="Ash">What those same pixels are once it has gone out. Clear: nothing is left of them.</param>
    public sealed record Glow(Color Color, float Energy, float RadiusTiles, float Y, float Own, float OwnFrom, Color Ash);

    public IReadOnlyDictionary<int, Glow> Glows { get; private init; } = new Dictionary<int, Glow>();

    /// <summary>Everything read so far, for the log.</summary>
    public string Names { get; private init; } = "none";

    public static LookChanges Read(JsonElement root, string? pick)
    {
        if (pick == "off" || !root.TryGetProperty("changes", out var all)) return None;
        if (pick == null && root.TryGetProperty("changesOn", out var on) && on.ValueKind == JsonValueKind.False) return None;
        var keep = pick?.Split(',');
        var names = new List<string>();
        JsonElement? Get(string name)
        {
            if (keep != null && System.Array.IndexOf(keep, name) < 0) return null;
            if (!all.TryGetProperty(name, out var e)) return null;
            names.Add(name);
            return e;
        }
        static float F(JsonElement e, string key) => (float)e.GetProperty(key).GetDouble();

        var glows = new Dictionary<int, Glow>();
        if (Get("glows") is { } gl)
            foreach (var g in gl.GetProperty("things").EnumerateArray())
                glows[g.GetProperty("tile").GetInt32()] = new Glow(new Color(g.GetProperty("color").GetString()!), F(g, "energy"),
                    F(g, "radiusTiles"), F(g, "y"), F(g, "own"), F(g, "ownFrom"),
                    g.TryGetProperty("ash", out var ash) ? new Color(ash.GetString()!) : Colors.Transparent);

        var lift = new Dictionary<int, float>();
        if (Get("lift") is { } li)
            foreach (var t in li.GetProperty("things").EnumerateArray()) lift[t.GetProperty("tile").GetInt32()] = F(t, "times");

        return new LookChanges
        {
            WornPath = Get("wornPath") is { } wp ? (F(wp, "shine"), F(wp, "hue")) : null,
            MarkSpacing = Get("wallMarks") is { } wm ? (int)F(wm, "squaresApart") : 0,
            Lift = lift,
            RockFade = Get("rockFade") is { } rf ? (int)F(rf, "pixels") : 0,
            Glows = glows,
            Names = names.Count == 0 ? "none" : string.Join(",", names),
        };
    }
}
