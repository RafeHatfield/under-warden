using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Tests.Content;

/// <summary>
/// Every potion, scroll and wand the game ships needs a name to go by until it is known. When there
/// were more kinds than names, the leftover ones read "Unknown Potion #1 Potion".
/// </summary>
[TestFixture]
public class AppearanceNamesTests
{
    /// <summary>The names a new run really hands out, from the shipped content.</summary>
    private static AppearancePool NewRun(int seed)
    {
        string entities = Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", "entities.yaml");
        var b = new ContentLoader().LoadAll(File.ReadAllText(entities));
        var ef = new EntityFactory();
        return new DungeonFloorBuilder(LevelTemplateRegistry.FromYaml("levels: {}"),
                new MonsterFactory(b.Monsters, ef), new ItemFactory(b.Items, ef), new ConsumableFactory(b.Consumables, ef),
                spellItemFactory: new SpellItemFactory(b.SpellItems, ef))
            .Build(1, new SeededRandom(seed)).AppearancePool!;
    }

    [TestCase(1)]
    [TestCase(1337)]
    [TestCase(90210)]
    public void EveryKind_GetsARealName_OfItsOwn(int seed)
    {
        var pool = NewRun(seed);
        foreach (var (kind, types) in new Dictionary<string, IReadOnlyCollection<string>>
                 { ["potion"] = pool.PotionTypes, ["scroll"] = pool.ScrollTypes, ["wand"] = pool.WandTypes })
        {
            Assert.That(types, Is.Not.Empty, kind);
            var names = types.Select(pool.GetDisplayName).ToList();
            Assert.That(names, Has.None.Contains("Unknown").And.None.Contains("#"),
                $"There are more {kind} kinds than {kind} names. Add some to AppearancePool.");
            Assert.That(names, Is.Unique, kind);
        }
    }
}
