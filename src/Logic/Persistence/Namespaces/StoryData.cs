using System.Text.Json.Serialization;

namespace UnderWarden.Logic.Persistence.Namespaces;

/// <summary>
/// Which pieces of the story this player has been told. Each is told once ever, whatever run it happens in, so this
/// belongs to the save that outlives a run. A piece is marked when it is over, never when it starts: whoever is
/// interrupted hears it again.
/// </summary>
public sealed class StoryData
{
    [JsonPropertyName("told")]
    public HashSet<string> Told { get; set; } = new();

    public bool WasTold(string id) => Told.Contains(id);

    /// <summary>True the first time.</summary>
    public bool MarkTold(string id) => Told.Add(id);

    /// <summary>Tell it all again from the start. For testing.</summary>
    public void Forget() => Told.Clear();
}
