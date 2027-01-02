using UnderWarden.Logic.Content;
using UnderWarden.Logic.Persistence.Namespaces;

namespace UnderWarden.Logic.Story;

/// <summary>One page: where Sasha was, and what was written there, with Hollowmark's interruptions.</summary>
public sealed record DiaryPage(string Id, string Heading, IReadOnlyList<StoryTurn> Rows);

/// <summary>
/// Sasha's diary. Each piece of the story is told once ever, and written up here afterwards, so that a player can look back. Written in
/// config/story/diary.yaml. Nothing of it is saved: which pages there are follows from which pieces have been told.
/// </summary>
public sealed class Diary
{
    private readonly IReadOnlyList<DiaryPage> _pages;
    private Diary(IReadOnlyList<DiaryPage> pages) => _pages = pages;

    public static readonly Diary Empty = new([]);

    /// <summary>Every page there will ever be, in order.</summary>
    public IReadOnlyList<DiaryPage> All => _pages;

    /// <summary>The pages written so far.</summary>
    public IReadOnlyList<DiaryPage> Written(StoryData story) => _pages.Where(p => story.WasTold(p.Id)).ToList();

    public static Diary LoadFromYaml(string yaml)
    {
        // The same shape as the voice pools, so the same reader, which is known to work on a phone.
        var file = VoiceLineRegistry.LoadFromYaml(yaml);
        return new Diary(file.PoolKeys.Select(id => new DiaryPage(id, HeadingOf(id), file.GetPool(id)!.Select(Read).ToList())).ToList());
    }

    private static string HeadingOf(string id) =>
        id == StoryScene.Opening ? "Home"
        : id.StartsWith("floor_", StringComparison.Ordinal) && int.TryParse(id["floor_".Length..], out int depth) ? $"Floor {depth}"
        : throw new FormatException($"Diary page '{id}' is nowhere.");

    private static StoryTurn Read(string row)
    {
        const string Wand = "Wand: ";
        row = row.Trim();
        return row.StartsWith(Wand, StringComparison.Ordinal) ? new(StorySpeaker.Wand, row[Wand.Length..]) : new(StorySpeaker.Sasha, row);
    }
}
