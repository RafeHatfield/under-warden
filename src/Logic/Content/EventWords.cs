using System;
using System.Collections.Generic;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Logic.Content;

/// <summary>
/// Plain-English sentences for the short game messages: status effects, damage over time,
/// healing over time, and what auto-explore stopped for.
///
/// Effect names ("poison", "fear", "dissonant_chant") are keys, not words. Dropping a key into
/// "You are {key}!" gave "You are poison!" and "The orc is fear!", so every effect has its words
/// here, and EventWordsTests fails when a new <see cref="IStatusEffect"/> arrives without any.
///
/// Lives in Logic.Content (not Presentation) so it can be tested without Godot. No colours here:
/// ToastLog adds those.
/// </summary>
public static class EventWords
{
    /// <summary>
    /// How one effect is told. <paramref name="State"/> finishes "You are ..." and "The orc is ...".
    /// The rest replace a whole sentence where that pattern reads badly; "{The}" is "The orc".
    /// </summary>
    private sealed record Words(
        string State,
        string? YouStart = null, string? TheyStart = null,
        string? YouEnd = null, string? TheyEnd = null);

    private static readonly Dictionary<string, Words> Effects = new(StringComparer.OrdinalIgnoreCase)
    {
        // Harm over time
        ["poison"]          = new("poisoned"),
        ["burning"]         = new("on fire"),
        ["plague"]          = new("sick with plague"),
        ["bleed"]           = new("bleeding"),
        ["acid"]            = new("covered in acid"),

        // Losing turns
        ["slowed"]          = new("slowed"),
        ["sluggish"]        = new("sluggish"),
        ["dissonant_chant"] = new("slowed by the chant"),
        ["engulfed"]        = new("engulfed in slime"),
        ["entangled"]       = new("tangled up"),
        ["immobilized"]     = new("stuck in place"),
        ["sleep"]           = new("asleep",
                                  "You fall asleep!", "{The} falls asleep!",
                                  "You wake up.", "{The} wakes up."),

        // Mind and body
        ["fear"]            = new("afraid"),
        ["blinded"]         = new("blinded"),
        ["silenced"]        = new("silenced"),
        ["disoriented"]     = new("confused"),
        ["disarmed"]        = new("disarmed"),
        ["weakness"]        = new("weakened"),
        ["crippled"]        = new("crippled"),
        ["enraged"]         = new("enraged"),
        ["aggravated"]      = new("furious"),
        ["taunted"]         = new("furious at the insult"),
        ["possessed"]       = new("possessed"),

        // Help
        ["speed"]           = new("moving faster",
                                  YouEnd: "You are back to your usual speed.",
                                  TheyEnd: "{The} is back to its usual speed."),
        ["protection"]      = new("protected"),
        ["shield"]          = new("shielded"),
        ["barkskin"]        = new("covered in bark"),
        ["regeneration"]    = new("healing faster"),
        ["focused"]         = new("focused"),
        ["heroism"]         = new("full of courage"),
        ["rallied"]         = new("rallied"),
        ["invisible"]       = Unseen,
        ["invisibility"]    = Unseen, // the name the events use when attacking or throwing ends it
    };

    private static Words Unseen => new("invisible",
        "You turn invisible!", "{The} turns invisible!",
        "You can be seen again.", "{The} can be seen again.");

    /// <summary>What hurt someone, as the start of a sentence. Ground hazards come here too.</summary>
    private static readonly Dictionary<string, string> Harm = new(StringComparer.OrdinalIgnoreCase)
    {
        ["burning"] = "Fire",
        ["plague"]  = "The plague",
        ["bleed"]   = "Blood loss",
    };

    /// <summary>What healed the player, as the end of "+2 HP from ...".</summary>
    private static readonly Dictionary<string, string> Healing = new(StringComparer.OrdinalIgnoreCase)
    {
        ["ring_of_regeneration"] = "your ring",
        ["innate_regen"]         = "natural healing",
    };

    /// <summary>True when the effect has words of its own rather than the fallback.</summary>
    public static bool Knows(string effectName) => Effects.ContainsKey(effectName);

    /// <summary>An effect takes hold. <paramref name="who"/> is a monster's name, or null for the player.</summary>
    public static string Start(string effectName, string? who) =>
        Tell(effectName, who, w => w.YouStart, w => w.TheyStart, " {0}!");

    /// <summary>An effect ends, for whatever reason.</summary>
    public static string End(string effectName, string? who) =>
        Tell(effectName, who, w => w.YouEnd, w => w.TheyEnd, " no longer {0}.");

    /// <summary>An effect costs someone their turn: "You are asleep!"</summary>
    public static string LoseTurn(string effectName, string? who) =>
        Tell(effectName, who, _ => null, _ => null, " {0}!");

    /// <summary>"Poison deals 2 damage." or "Poison damages the orc."</summary>
    public static string Damage(string effectName, int amount, string? who)
    {
        string cause = Harm.TryGetValue(effectName, out var h) ? h : Capital(Spaced(effectName));
        return who == null ? $"{cause} deals {amount} damage." : $"{cause} damages {The(who)}.";
    }

    /// <summary>The end of "+2 HP from ...".</summary>
    public static string HealingSource(string effectName) =>
        Healing.TryGetValue(effectName, out var h) ? h : Spaced(effectName);

    private static string Tell(string effectName, string? who,
        Func<Words, string?> you, Func<Words, string?> they, string pattern)
    {
        // An effect nobody has written words for still reads as a sentence.
        var words = Effects.TryGetValue(effectName, out var w)
            ? w
            : new Words($"affected by {Spaced(effectName)}");

        if (who == null)
            return you(words) ?? "You are" + string.Format(pattern, words.State);

        string the = Capital(The(who));
        return they(words)?.Replace("{The}", the) ?? the + " is" + string.Format(pattern, words.State);
    }

    // ── Names ────────────────────────────────────────────────────────────────

    /// <summary>"the orc brute". Monster names are title case in the data and plain words here.</summary>
    public static string The(string monsterName) => $"the {monsterName.ToLowerInvariant()}";

    /// <summary>"The orc brute", to start a sentence.</summary>
    public static string TheCapital(string monsterName) => Capital(The(monsterName));

    /// <summary>"an orc", "a cave spider".</summary>
    public static string AMonster(string monsterName) => WithArticle(monsterName.ToLowerInvariant());

    /// <summary>
    /// "a Healing Potion", "an Iron Ring", "some Leather Boots", "some Chain Mail", "Sasha's Sunder".
    /// Items keep their capitals, as they do everywhere else in the messages.
    /// </summary>
    public static string AnItem(string itemName)
    {
        if (IsOwned(itemName)) return itemName;
        return IsPluralOrStuff(itemName) ? $"some {itemName}" : WithArticle(itemName);
    }

    /// <summary>"the Healing Potion", but "Sasha's Sunder".</summary>
    public static string TheItem(string itemName) => IsOwned(itemName) ? itemName : $"the {itemName}";

    /// <summary>"these were Fire Arrows", "this was a Healing Potion".</summary>
    public static string Realize(string itemName) =>
        LastWord(itemName).EndsWith("s", StringComparison.OrdinalIgnoreCase)
            ? $"You realize these were {itemName}!"
            : $"You realize this was {AnItem(itemName)}!";

    private static string WithArticle(string name) =>
        name.Length > 0 && "aeiouAEIOU".Contains(name[0]) ? $"an {name}" : $"a {name}";

    private static bool IsOwned(string itemName) => itemName.Split(' ')[0].EndsWith("'s", StringComparison.Ordinal);

    private static bool IsPluralOrStuff(string itemName)
    {
        // "Potion of Dragon Farts" is one potion, so only the words before "of" count.
        string last = LastWord(itemName);
        return last.EndsWith("s", StringComparison.OrdinalIgnoreCase)
            || last.Equals("Armor", StringComparison.OrdinalIgnoreCase)
            || last.Equals("Mail", StringComparison.OrdinalIgnoreCase)
            || last.Equals("Leather", StringComparison.OrdinalIgnoreCase);
    }

    private static string LastWord(string itemName)
    {
        // "Scroll labeled ZELGO MERS" and "Wand of Dragon Farts" are one scroll and one wand.
        string head = itemName.Split(new[] { " of ", " labeled " }, StringSplitOptions.None)[0];
        return head[(head.LastIndexOf(' ') + 1)..];
    }

    private static string Spaced(string key) => key.Replace('_', ' ');

    private static string Capital(string s) => s.Length == 0 ? s : char.ToUpperInvariant(s[0]) + s[1..];
}
