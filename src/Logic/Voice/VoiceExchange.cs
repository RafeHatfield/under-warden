using System.Text;

namespace UnderWarden.Logic.Voice;

/// <summary>Who says one turn of an authored line.</summary>
public enum VoiceSpeaker
{
    Hollowmark,
    Sasha,
    /// <summary>Hollowmark laughing without words: her brass rings ticking against each other.</summary>
    Chuckle,
}

/// <summary>One turn of an exchange: a speaker and what they say.</summary>
public readonly record struct VoiceTurn(VoiceSpeaker Speaker, string Text);

/// <summary>
/// An authored voice line read as a short exchange. A line in a voice pool is a plain string, and one line
/// of text in that string is one turn:
///
///   "Boss. You're leaking.\n- It isn't all mine.\nIt is, though."
///
/// Hollowmark speaks unless the turn starts with "- " (Sasha) or "~ " (her chuckle). A line with neither is
/// just Hollowmark talking, which is most of them. The raw string stays readable on its own, so surfaces
/// that know nothing about exchanges (history, transcripts, a plain label) can show it as it is.
///
/// Pure text: no Godot types, no randomness, no game state.
/// </summary>
public static class VoiceExchange
{
    public const string SashaPrefix = "- ";
    public const string ChucklePrefix = "~ ";

    // Hers is the violet the ribbon and the toast log already use. Sasha's is warm and upright, so the two
    // can be told apart at a glance and without the colour. The chuckle is brass, and small.
    public const string HollowmarkColor = "#b090d0";
    public const string SashaColor = "#e6d8b8";
    public const string ChuckleColor = "#c9a227";

    // The card sets the size of upright text and leaves italics at the default, so Hollowmark is drawn at 16
    // and an untagged answer would come out half as big again. Drop these when the card sets both.
    private const int RibbonAnswerSize = 16, RibbonChuckleSize = 13;

    /// <summary>Split an authored line into its turns. Never empty for a non-blank line.</summary>
    public static IReadOnlyList<VoiceTurn> Parse(string line)
    {
        var turns = new List<VoiceTurn>();
        foreach (var raw in line.Split('\n'))
        {
            var text = raw.Trim();
            if (text.Length == 0) continue;
            if (text.StartsWith(SashaPrefix, StringComparison.Ordinal))
                turns.Add(new VoiceTurn(VoiceSpeaker.Sasha, text[SashaPrefix.Length..].TrimStart()));
            else if (text.StartsWith(ChucklePrefix, StringComparison.Ordinal))
                turns.Add(new VoiceTurn(VoiceSpeaker.Chuckle, text[ChucklePrefix.Length..].TrimStart()));
            else
                turns.Add(new VoiceTurn(VoiceSpeaker.Hollowmark, text));
        }
        return turns;
    }

    /// <summary>True when Sasha says at least one turn of this line.</summary>
    public static bool HasSasha(string line) => Parse(line).Any(t => t.Speaker == VoiceSpeaker.Sasha);

    /// <summary>True when Hollowmark laughs in this line.</summary>
    public static bool HasChuckle(string line) => Parse(line).Any(t => t.Speaker == VoiceSpeaker.Chuckle);

    /// <summary>The whole line as BBCode, for a surface that adds no styling of its own.</summary>
    public static string ToBbcode(string line)
    {
        var sb = new StringBuilder();
        foreach (var turn in Parse(line))
        {
            if (sb.Length > 0) sb.Append('\n');
            sb.Append(Style(turn));
        }
        return sb.ToString();
    }

    /// <summary>
    /// The line as BBCode for the ribbon card, which wraps whatever it is given in Hollowmark's own italic
    /// violet ("[i][color=#b090d0]" ... "[/color][/i]"). Her turns are left bare; every other turn closes
    /// that wrapper, styles itself, and opens it again, so the tags always balance.
    /// </summary>
    public static string ToRibbonBbcode(string line)
    {
        var sb = new StringBuilder();
        foreach (var turn in Parse(line))
        {
            if (sb.Length > 0) sb.Append('\n');
            if (turn.Speaker == VoiceSpeaker.Hollowmark) sb.Append(turn.Text);
            else sb.Append($"[/color][/i][font_size={(turn.Speaker == VoiceSpeaker.Sasha ? RibbonAnswerSize : RibbonChuckleSize)}]")
                   .Append(Style(turn))
                   .Append($"[/font_size][i][color={HollowmarkColor}]");
        }
        return sb.ToString();
    }

    private static string Style(VoiceTurn turn) => turn.Speaker switch
    {
        VoiceSpeaker.Sasha   => $"[color={SashaColor}]{turn.Text}[/color]",
        VoiceSpeaker.Chuckle => $"[color={ChuckleColor}]{turn.Text}[/color]",
        _                    => $"[i][color={HollowmarkColor}]{turn.Text}[/color][/i]",
    };
}
