using NUnit.Framework;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Persistence.MidRun;

namespace UnderWarden.Tests.Core;

/// <summary>
/// The first signs, on floors 4 and 5, of the battle that floors 6 to 10 are about: a few undead who slipped past the orcs, and lights going out.
/// Built from the files that the game ships.
/// </summary>
[TestFixture]
public class BattleBelowTests
{
    private static string Read(string file) => File.ReadAllText(Path.Combine(TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", file));

    private static DungeonFloorBuilder Builder(Func<string, string>? templates = null)
    {
        var loader = new ContentLoader();
        var content = loader.LoadAll(Read("entities.yaml"));
        var entities = new EntityFactory();
        var items = new ItemFactory(content.Items, entities);
        string levels = Read("level_templates.yaml");
        return new DungeonFloorBuilder(LevelTemplateRegistry.FromYaml(templates?.Invoke(levels) ?? levels), new MonsterFactory(content.Monsters, entities, items),
            items, new ConsumableFactory(content.Consumables, entities), content.FloorItemPool, spellItemFactory: new SpellItemFactory(content.SpellItems, entities),
            propRegistry: loader.LoadProps(Read("props.yaml")), signpostRegistry: SignpostMessageRegistry.FromYaml(Read("signpost_messages.yaml")));
    }

    private static bool IsUndead(Entity m) => m.Get<AiComponent>()?.Faction == "undead";

    [TestCase(1, 0, 0), TestCase(2, 0, 0), TestCase(3, 0, 0), TestCase(4, 1, 1), TestCase(5, 2, 3)]
    public void TheFirstUndead_IsOnFloor4_AndThereAreAFewMoreOnFloor5(int depth, int least, int most)
    {
        var builder = Builder();
        for (int seed = 1; seed <= 25; seed++)
            Assert.That(builder.Build(depth, new SeededRandom(seed)).Monsters.Count(IsUndead), Is.InRange(least, most), $"seed {seed}");
    }

    [TestCase(4), TestCase(5)]
    public void TheyTakeThePlacesOfOthers_SoTheFloorIsNoFuller(int depth)
    {
        var with = Builder();
        var added = Builder(levels => levels.Replace("take_places: true", "take_places: false"));
        for (int seed = 1; seed <= 25; seed++)
        {
            var floor = with.Build(depth, new SeededRandom(seed));
            var fuller = added.Build(depth, new SeededRandom(seed));
            int undead = floor.Monsters.Count(IsUndead);
            Assert.That(fuller.Monsters.Count(IsUndead), Is.EqualTo(undead), $"seed {seed}");
            Assert.That(floor.Monsters, Has.Count.EqualTo(fuller.Monsters.Count - undead), $"seed {seed}");
            Assert.That(floor.Map.Entities.Count(e => e.Get<AiComponent>() != null), Is.EqualTo(floor.Monsters.Count), "whoever was replaced has left the map too");
        }
    }

    [Test]
    public void OnFloor5_HalfOfWhatBurnsIsCold_AndThatIsTheHalfByTheStairs()
    {
        var builder = Builder();
        string[] burns = ["candle", "candelabra", "brazier"];
        int cold = 0, lit = 0;
        for (int seed = 1; seed <= 40; seed++)
        {
            var floor = builder.Build(5, new SeededRandom(seed));
            int Far(PlacedProp p) => Math.Abs(p.X - floor.StairDown!.X) + Math.Abs(p.Y - floor.StairDown.Y);
            var lights = floor.Props.Where(p => burns.Contains(p.PropId)).ToList();
            var gone = lights.Where(p => p.Cold).ToList();
            Assert.That(gone, Has.Count.EqualTo((lights.Count + 1) / 2), $"seed {seed}");
            Assert.That(floor.Props.Count(p => p.Cold), Is.EqualTo(gone.Count), "nothing else goes out");
            if (seed <= 3)
                Assert.That(MidRunSerializer.LoadMidRun(MidRunSerializer.SaveMidRun(floor)).Props.Select(p => p.Cold), Is.EqualTo(floor.Props.Select(p => p.Cold)), "a saved run finds them as they were");
            if (gone.Count > 0 && gone.Count < lights.Count)
                Assert.That(gone.Max(Far), Is.LessThanOrEqualTo(lights.Where(p => !p.Cold).Min(Far)), $"seed {seed}");
            cold += gone.Count;
            lit += lights.Count - gone.Count;
        }
        Assert.That(cold, Is.GreaterThan(10), "hardly a light on any floor, so it proved nothing");
        TestContext.Out.WriteLine($"40 floors: {cold} cold, {lit} lit");
    }

    [Test]
    public void EverywhereElse_TheLightsBurn([Values(1, 2, 3, 4, 6)] int depth)
    {
        for (int seed = 1; seed <= 10; seed++) Assert.That(Builder().Build(depth, new SeededRandom(seed)).Props.Any(p => p.Cold), Is.False);
    }
}
