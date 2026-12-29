namespace UnderWarden.Logic.Content;

/// <summary>
/// A kind of monster may have more than one look: the tileset lists them with a bar between, "orc|orc_capped". Which one a monster has
/// follows from its id alone, so it costs the game no random number, a saved run shows the same monsters again, and a monster's remains
/// are its own. It changes nothing but the picture.
/// </summary>
public static class MonsterLooks
{
    public static string[] All(string value) => value.Split('|', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);

    public static string Pick(string value, int entityId)
    {
        if (!value.Contains('|')) return value;
        var looks = All(value);
        // Ids are handed out in a row, so they are mixed first: a plain remainder would alternate, one of each, all the way down a room.
        uint mixed = (uint)entityId;
        unchecked
        {
            mixed = (mixed ^ (mixed >> 16)) * 0x85ebca6b;
            mixed = (mixed ^ (mixed >> 13)) * 0xc2b2ae35;
            mixed ^= mixed >> 16;
        }
        return looks[(int)(mixed % (uint)looks.Length)];
    }
}
