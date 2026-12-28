using System.Collections.Generic;
using System.Globalization;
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

        return new LookChanges
        {
            WornPath = Get("wornPath") is { } wp ? (F(wp, "shine"), F(wp, "hue")) : null,
            Names = names.Count == 0 ? "none" : string.Join(",", names),
        };
    }
}
