namespace UnderWarden.Logic.Voice;

/// <summary>
/// Depth to the region names used by the region_first_entry.&lt;region&gt; voice pools. Matches the regions in
/// docs/story/THE_UNDER_WARDEN_story.md: five floors each, the Boundary at the top, the Weighing at the bottom.
/// </summary>
public static class VoiceRegions
{
    public static string ForDepth(int depth) => depth switch
    {
        <= 5  => "boundary",
        <= 10 => "dimhalls",
        <= 15 => "crossing",
        <= 20 => "inner_court",
        _     => "weighing",
    };
}
