using Godot;

namespace UnderWarden.Presentation;

/// <summary>Writes one setting into config/game_settings.yaml and leaves the rest of the file as it is. On a phone that file can't be written.</summary>
internal static class SettingsFile
{
    private const string Where = "res://config/game_settings.yaml";

    public static void Set(string key, string value)
    {
        var lines = Godot.FileAccess.GetFileAsString(Where).Split('\n').ToList();
        if (lines.Count <= 1) { GD.PrintErr($"[settings] can't read {Where}"); return; }
        int at = lines.FindIndex(l => l.TrimStart().StartsWith(key + ":", StringComparison.Ordinal));
        if (at < 0) lines.Add($"{key}: {value}"); else lines[at] = $"{key}: {value}";
        using var file = Godot.FileAccess.Open(Where, Godot.FileAccess.ModeFlags.Write);
        if (file == null) { GD.PrintErr($"[settings] can't write {Where}, so {key} is only for now"); return; }
        file.StoreString(string.Join('\n', lines));
    }
}
