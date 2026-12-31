using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Voice;
using NUnit.Framework;

namespace UnderWarden.Tests.Voice;

/// <summary>
/// Sasha answers Hollowmark. The format (one line of text is one turn, "- " is Sasha, "~ " is her
/// chuckle), how it is dressed for the two surfaces that show it, and the rules the written lines keep.
/// </summary>
[TestFixture]
public class VoiceExchangeTests
{
    private const string ShutUp = "He's quick.\n- I'm experienced.\nYou're forty-two.\n- Shut up, Hollowmark.\n~ tink. tink-tink.";

    [Test]
    public void Parse_ReadsTheSpeakers()
    {
        var turns = VoiceExchange.Parse(ShutUp);
        Assert.That(turns.Select(t => t.Speaker), Is.EqualTo(new[]
        {
            VoiceSpeaker.Hollowmark, VoiceSpeaker.Sasha, VoiceSpeaker.Hollowmark, VoiceSpeaker.Sasha, VoiceSpeaker.Chuckle,
        }));
        Assert.That(turns[3].Text, Is.EqualTo("Shut up, Hollowmark."));
        Assert.That(VoiceExchange.HasSasha(ShutUp) && VoiceExchange.HasChuckle(ShutUp), Is.True);
    }

    [Test]
    public void Parse_ALineOnItsOwn_IsHollowmark()
    {
        const string line = "Skirmisher, Boss. He moves more than you do. I know. Insulting.";
        Assert.That(VoiceExchange.Parse(line), Is.EqualTo(new[] { new VoiceTurn(VoiceSpeaker.Hollowmark, line) }));
        Assert.That(VoiceExchange.ToRibbonBbcode(line), Is.EqualTo(line), "her own lines reach the card untouched.");
    }

    [TestCase(ShutUp)]
    [TestCase("- I dreamt I was dead.\nYes, well. Get up.")]
    [TestCase("- That's not a spider. That's a horse.\nIt's got more legs than a horse.\n- I'm not counting them.")]
    public void Bbcode_TagsBalance_OnBothSurfaces(string line)
    {
        AssertBalanced(VoiceExchange.ToBbcode(line));
        AssertBalanced($"[i][color={VoiceExchange.HollowmarkColor}]{VoiceExchange.ToRibbonBbcode(line)}[/color][/i]");
    }

    private static void AssertBalanced(string bbcode)
    {
        var open = new Stack<string>();
        foreach (Match m in Regex.Matches(bbcode, @"\[(/?)(i|color|font_size)(?:=[^\]]*)?\]"))
        {
            if (m.Groups[1].Value == "") open.Push(m.Groups[2].Value);
            else Assert.That(open.TryPop(out var top) && top == m.Groups[2].Value, Is.True, bbcode);
        }
        Assert.That(open, Is.Empty, bbcode);
    }

    [Test]
    public void ARunSavedBeforeAPoolGotShorter_StillSpeaks()
    {
        var pools = new VoiceLineRegistry(new Dictionary<string, List<string>> { ["long_idle"] = new() { "one", "two" } });
        var tiers = new VoiceTierMetadata(0, new[] { new VoiceFamilyMeta("long_idle", 10, 0, false, false) });
        var saved = VoiceScheduler.Restore(pools, tiers, 1, 0, new[] { ("long_idle", new[] { 5, 1, 3 }) },
            System.Array.Empty<string>(), false, -100, System.Array.Empty<VoiceHistoryEntry>());
        Assert.That(saved.TryDeliver(new[] { "long_idle" }, VoiceMode.Verbose, 1)!.Line, Is.EqualTo("two"));
    }

    // ── the lines as written ───────────────────────────────────────────────────

    private static string Repo(params string[] parts) =>
        Path.Combine(new[] { TestContext.CurrentContext.TestDirectory, "..", "..", "..", ".." }.Concat(parts).ToArray());

    private static List<(string Pool, string Line)> Lines(params string[] files) =>
        (from file in files
         let registry = VoiceLineRegistry.LoadFromYaml(File.ReadAllText(Repo("config", "voice_lines", file + ".yaml")))
         from key in registry.PoolKeys
         from line in registry.GetPool(key)!
         select (key, line)).ToList();

    private static readonly string[] Spoken = { "hollowmark", "possession" };

    [Test]
    public void Exchanges_AreShort_AndFitACard()
    {
        foreach (var (pool, line) in Lines(Spoken).Where(l => l.Line.Contains('\n')))
        {
            var turns = VoiceExchange.Parse(line);
            Assert.That(turns.Count, Is.InRange(2, 5), pool);
            Assert.That(turns.Any(t => t.Speaker == VoiceSpeaker.Sasha), Is.True, $"{pool}: only an exchange takes more than one row.");
            // Two of hers in a row is how she carries on regardless; it is never two of Sasha's.
            for (int i = 1; i < turns.Count; i++)
                Assert.That(turns[i].Speaker == VoiceSpeaker.Sasha && turns[i - 1].Speaker == VoiceSpeaker.Sasha, Is.False, pool);
            foreach (var t in turns.Where(t => t.Speaker == VoiceSpeaker.Sasha))
                Assert.That(t.Text.Length, Is.LessThanOrEqualTo(48), $"{pool}: Sasha is brief.");
        }
    }

    [Test]
    public void NeitherOfThem_GivesAwayWhatTheLadyDid()
    {
        // She put them together and neither ever finds out, so neither may bring her up. Sasha does
        // know the job Anik died on was hers, and blames only Sasha: that is the one line let through.
        const string job = "- The Lady only wanted a paper fetched.\nI know, Boss.\n- I'm the one who asked Anik.";
        // docs/story/THE_UNDER_WARDEN_story.md, "How they got here".
        foreach (var (pool, line) in Lines(Spoken).Where(l => l.Line != job))
            Assert.That(line, Does.Not.Match(@"(?i)\bthe Lady\b|goddess|\bset (us|me|you) up\b|\b313\b"), pool);
    }

    [Test]
    public void ShutUpHollowmark_IsThere_AndRare_AndSheLaughs()
    {
        var told = Lines(Spoken).Where(l => l.Line.Contains("Shut up, Hollowmark.")).ToList();
        Assert.That(told.Count, Is.InRange(1, 3), "a treat, not a catchphrase.");
        foreach (var (pool, line) in told)
        {
            var turns = VoiceExchange.Parse(line);
            Assert.That(turns[^1].Speaker, Is.EqualTo(VoiceSpeaker.Chuckle), pool);
            Assert.That(turns[^2], Is.EqualTo(new VoiceTurn(VoiceSpeaker.Sasha, "Shut up, Hollowmark.")), pool);
            Assert.That(turns[^3].Speaker, Is.EqualTo(VoiceSpeaker.Hollowmark), $"{pool}: she has to have earned it.");
        }
    }

    [Test]
    public void NoExchange_OverABody()
    {
        Assert.That(Lines("hollowmark").Where(l => l.Pool.StartsWith("on_death")).Any(l => VoiceExchange.HasSasha(l.Line)), Is.False);
    }

    [Test]
    public void VoiceLines_HaveNoTypographicTells()
    {
        // The character tier of config/rubric/voice-anti-tell-lint.md.
        foreach (var (pool, line) in Lines("hollowmark", "possession", "quipping_shade"))
            Assert.That(Regex.IsMatch(line, "[\u2014\u2013\u2026*`_#]"), Is.False, $"{pool}: {line}");
    }

    [Test]
    public void NothingAboutADeadSasha_SettlesSashasGender()
    {
        // docs/under_warden_style_bible.md, "Gender-neutral pronoun discipline". Other people keep their
        // pronouns, so these are the pools where the only person in the room is Sasha.
        // the_almost: "him" is the Under-Warden. no_warning waits for the deeper floors it belongs to.
        var allowed = new HashSet<string> { "entry_templates.the_almost", "entry_templates.no_warning", "past_sasha_encounter.possessed_corpse.identify" };
        var said = Lines("hollowmark").Where(l => l.Pool.StartsWith("past_sasha_encounter")).Concat(Lines("catalog_past_selves"));
        foreach (var (pool, line) in said.Where(l => !allowed.Contains(l.Pool)))
            Assert.That(Regex.IsMatch(line, @"\b(he|him|his|himself|man|men)\b", RegexOptions.IgnoreCase), Is.False, $"{pool}: {line}");
        Assert.That(File.ReadAllText(Repo("config", "under_warden", "memos.yaml")), Does.Not.Contain("Mr. of Reven"));
    }
}
