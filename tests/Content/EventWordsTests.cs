using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Text.RegularExpressions;
using NUnit.Framework;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Content;

namespace UnderWarden.Tests.Content;

/// <summary>
/// The short game messages must read as sentences. They used to drop an effect's key straight
/// into "You are {key}!", which told the player "You are poison!" and "The orc is fear!".
/// </summary>
[TestFixture]
public class EventWordsTests
{
    /// <summary>Every status effect in the game, by its key.</summary>
    private static IEnumerable<string> EveryEffect() =>
        typeof(IStatusEffect).Assembly.GetTypes()
            .Where(t => typeof(IStatusEffect).IsAssignableFrom(t) && t is { IsClass: true, IsAbstract: false })
            // Some effects need constructor arguments; the key is a constant, so none are run.
            .Select(t => ((IStatusEffect)RuntimeHelpers.GetUninitializedObject(t)).EffectName)
            .Append("invisibility") // events use this name when attacking or throwing ends it
            .OrderBy(n => n, StringComparer.Ordinal);

    [Test]
    public void EveryEffectIsFound() => Assert.That(EveryEffect().Count(), Is.GreaterThan(30));

    [TestCaseSource(nameof(EveryEffect))]
    public void EveryEffect_ReadsAsSentences_OnSashaAndOnMonsters(string effect)
    {
        Assert.That(EventWords.Knows(effect), Is.True,
            $"'{effect}' has no words of its own. Add them to EventWords.Effects.");

        foreach (var line in new[] { EventWords.Start(effect, null), EventWords.LoseTurn(effect, null) })
            Assert.That(line, Does.Match(@"^You [a-z ]+!$"));
        Assert.That(EventWords.End(effect, null), Does.Match(@"^You [a-z ]+\.$"));

        foreach (var line in new[] { EventWords.Start(effect, "Orc Brute"), EventWords.LoseTurn(effect, "Orc Brute") })
            Assert.That(line, Does.Match(@"^The orc brute [a-z ]+!$"));
        Assert.That(EventWords.End(effect, "Orc Brute"), Does.Match(@"^The orc brute [a-z ]+\.$"));
    }

    // Nouns that name an effect but can't follow "You are" or "The orc is".
    [TestCase("poison", "You are poisoned!", "The orc is poisoned!")]
    [TestCase("fear", "You are afraid!", "The orc is afraid!")]
    [TestCase("sleep", "You fall asleep!", "The orc falls asleep!")]
    [TestCase("bleed", "You are bleeding!", "The orc is bleeding!")]
    [TestCase("plague", "You are sick with plague!", "The orc is sick with plague!")]
    [TestCase("acid", "You are covered in acid!", "The orc is covered in acid!")]
    [TestCase("dissonant_chant", "You are slowed by the chant!", "The orc is slowed by the chant!")]
    [TestCase("shield", "You are shielded!", "The orc is shielded!")]
    public void AnEffectTakesHold(string effect, string you, string orc)
    {
        Assert.That(EventWords.Start(effect, null), Is.EqualTo(you));
        Assert.That(EventWords.Start(effect, "Orc"), Is.EqualTo(orc));
    }

    [TestCase("poison", "You are no longer poisoned.", "The orc is no longer poisoned.")]
    [TestCase("sleep", "You wake up.", "The orc wakes up.")]
    [TestCase("invisibility", "You can be seen again.", "The orc can be seen again.")]
    [TestCase("speed", "You are back to your usual speed.", "The orc is back to its usual speed.")]
    public void AnEffectEnds(string effect, string you, string orc)
    {
        Assert.That(EventWords.End(effect, null), Is.EqualTo(you));
        Assert.That(EventWords.End(effect, "Orc"), Is.EqualTo(orc));
    }

    [Test]
    public void ATurnLostToSleep()
    {
        Assert.That(EventWords.LoseTurn("sleep", null), Is.EqualTo("You are asleep!"));
        Assert.That(EventWords.LoseTurn("sleep", "Orc"), Is.EqualTo("The orc is asleep!"));
    }

    [TestCase("poison", "Poison deals 2 damage.", "Poison damages the orc.")]
    [TestCase("burning", "Fire deals 2 damage.", "Fire damages the orc.")]
    [TestCase("plague", "The plague deals 2 damage.", "The plague damages the orc.")]
    [TestCase("fire", "Fire deals 2 damage.", "Fire damages the orc.")]
    [TestCase("poison gas", "Poison gas deals 2 damage.", "Poison gas damages the orc.")]
    public void DamageOverTime(string cause, string you, string orc)
    {
        Assert.That(EventWords.Damage(cause, 2, null), Is.EqualTo(you));
        Assert.That(EventWords.Damage(cause, 2, "Orc"), Is.EqualTo(orc));
    }

    [TestCase("ring_of_regeneration", "your ring")]
    [TestCase("regeneration", "regeneration")]
    [TestCase("innate_regen", "natural healing")]
    public void HealingOverTime(string source, string words) =>
        Assert.That(EventWords.HealingSource(source), Is.EqualTo(words));

    [Test]
    public void AnEffectWithNoWordsStillReads()
    {
        Assert.That(EventWords.Start("some_new_thing", null), Is.EqualTo("You are affected by some new thing!"));
        Assert.That(EventWords.End("some_new_thing", "Orc"), Is.EqualTo("The orc is no longer affected by some new thing."));
    }

    [TestCase("Orc", "an orc")]
    [TestCase("Ancient Troll", "an ancient troll")]
    [TestCase("Cave Spider", "a cave spider")]
    public void AMonster(string name, string words) => Assert.That(EventWords.AMonster(name), Is.EqualTo(words));

    [TestCase("Healing Potion", "a Healing Potion")]
    [TestCase("Antidote Potion", "an Antidote Potion")]
    [TestCase("Scroll labeled ZELGO MERS", "a Scroll labeled ZELGO MERS")]
    [TestCase("Wand of Dragon Farts", "a Wand of Dragon Farts")]
    [TestCase("Leather Boots", "some Leather Boots")]
    [TestCase("Chain Mail", "some Chain Mail")]
    [TestCase("Studded Leather", "some Studded Leather")]
    [TestCase("Leather Helmet", "a Leather Helmet")]
    [TestCase("Sasha's Sunder", "Sasha's Sunder")]
    public void AnItem(string name, string words) => Assert.That(EventWords.AnItem(name), Is.EqualTo(words));

    [Test]
    public void TheItem_LeavesAnOwnedNameAlone()
    {
        Assert.That(EventWords.TheItem("Healing Potion"), Is.EqualTo("the Healing Potion"));
        Assert.That(EventWords.TheItem("Sasha's Sunder"), Is.EqualTo("Sasha's Sunder"));
    }

    [TestCase("Antidote Potion", "You realize this was an Antidote Potion!")]
    [TestCase("Fire Arrows", "You realize these were Fire Arrows!")]
    public void Realize(string name, string words) => Assert.That(EventWords.Realize(name), Is.EqualTo(words));

    /// <summary>
    /// The screen code can't be run here, so read it: an effect's key must never be printed raw again.
    /// </summary>
    [Test]
    public void TheMessageList_NeverPrintsAnEffectKey()
    {
        var dir = new DirectoryInfo(TestContext.CurrentContext.TestDirectory);
        while (dir != null && !File.Exists(Path.Combine(dir.FullName, "UnderWarden.Presentation.csproj"))) dir = dir.Parent;
        Assert.That(dir, Is.Not.Null, "repository root");

        string source = File.ReadAllText(Path.Combine(dir!.FullName, "src", "Presentation", "UI", "ToastLog.cs"));
        Assert.That(Regex.Matches(source, @"\{\s*(Capitalize\()?\w+\.EffectName").Select(m => m.Value), Is.Empty);
    }
}
