using UnderWarden.Logic.Content;

namespace UnderWarden.Logic.Story;

/// <summary>Who says one turn of a scene.</summary>
public enum StorySpeaker { Lady, Sasha, Wand, Notice }

/// <summary>One turn: who, and what they say.</summary>
public readonly record struct StoryTurn(StorySpeaker By, string Words);

/// <summary>
/// A scene of the story: screens in order, each with one or more turns on it. Written in config/story/scenes.yaml.
/// Pure text: no Godot types, no randomness, no game state.
/// </summary>
public sealed record StoryScene(string Id, IReadOnlyList<IReadOnlyList<StoryTurn>> Screens)
{
    /// <summary>The id of the scene before the first run.</summary>
    public const string Opening = "opening";

    /// <summary>All the scenes in the file, by id. A row that doesn't say who speaks is a mistake in the file, and throws.</summary>
    public static IReadOnlyDictionary<string, StoryScene> LoadFromYaml(string yaml)
    {
        // The same shape as the voice pools, so the same reader, which is known to work on a phone.
        var file = VoiceLineRegistry.LoadFromYaml(yaml);
        return file.PoolKeys.ToDictionary(id => id, id => new StoryScene(id, file.GetPool(id)!.Select(screen => Read(id, screen)).ToList()), StringComparer.Ordinal);
    }

    /// <summary>What is written up, when the scene is a notice and nobody speaks.</summary>
    public string? Notice => Screens is [[{ By: StorySpeaker.Notice } written]] ? written.Words : null;

    /// <summary>Its first screen as a voice line is written, for the two of them to say in play. The Lady isn't there, and a notice can't talk.</summary>
    public string AsVoiceLine() => string.Join('\n', Screens[0].Select(t => t.By switch
    {
        StorySpeaker.Sasha => Voice.VoiceExchange.SashaPrefix + t.Words,
        StorySpeaker.Wand => t.Words,
        _ => throw new InvalidOperationException($"Scene '{Id}' can't be said in play."),
    }));

    private static IReadOnlyList<StoryTurn> Read(string id, string screen)
    {
        var turns = new List<StoryTurn>();
        foreach (var row in screen.Split('\n', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            int colon = row.IndexOf(": ", StringComparison.Ordinal);
            StorySpeaker? by = colon < 0 ? null : row[..colon] switch { "Lady" => StorySpeaker.Lady, "Sasha" => StorySpeaker.Sasha, "Wand" => StorySpeaker.Wand, "Notice" => StorySpeaker.Notice, _ => null };
            if (by == null) throw new FormatException($"Scene '{id}': nobody says \"{row}\".");
            turns.Add(new StoryTurn(by.Value, row[(colon + 2)..].Trim()));
        }
        if (turns.Count == 0) throw new FormatException($"Scene '{id}' has an empty screen.");
        return turns;
    }
}
