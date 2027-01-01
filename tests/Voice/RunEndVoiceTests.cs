using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Endgame;
using UnderWarden.Logic.Voice;
using NUnit.Framework;

namespace UnderWarden.Tests.Voice;

/// <summary>What Hollowmark says when a run ends (docs/systems/between_runs_conditioning.md).</summary>
[TestFixture]
public class RunEndVoiceTests
{
    private static readonly VoiceLineRegistry Lines = VoiceLineRegistry.LoadFromYaml(File.ReadAllText(Path.Combine(
        TestContext.CurrentContext.TestDirectory, "..", "..", "..", "..", "config", "voice_lines", "hollowmark.yaml")));

    private static PostRunContext Died(int run, string? killer = null, string cause = "monster", int floor = 3,
        EndingType ending = EndingType.None) => new(true, cause, killer, floor, run, ending);

    private static string? Home(PostRunContext run, string? faction = null, HashSet<string>? said = null) =>
        RunEndVoice.HomecomingLine(Lines, run, faction, said ?? new HashSet<string>());

    private static void IsFrom(string? line, string pool) => Assert.That(Lines.GetPool(pool), Does.Contain(line), pool);

    [Test]
    public void DeathLine_NamesWhatDidIt()
    {
        IsFrom(RunEndVoice.DeathLine(Lines, Died(4, "orc_brute")), "on_death.orc_brute");
        IsFrom(RunEndVoice.DeathLine(Lines, Died(4, cause: "hazard")), "on_death.hazard");
        IsFrom(RunEndVoice.DeathLine(Lines, Died(4)), "on_death");
        IsFrom(RunEndVoice.DeathLine(Lines, Died(4, "something_new")), "on_death");
        IsFrom(RunEndVoice.DeathLine(Lines, Died(4, cause: "weighing_loss_debt", ending: EndingType.LossDebt, floor: 25)), "on_death");
    }

    [Test]
    public void DeathLine_IsNotSaidWhenNobodyDied()
    {
        Assert.That(RunEndVoice.DeathLine(Lines, new PostRunContext(false, null, null, 25, 4, EndingType.Theft)), Is.Null);
        Assert.That(RunEndVoice.DeathLine(Lines, Died(4, cause: WeighingConstants.LossRefusedCause, ending: EndingType.LossRefused, floor: 25)), Is.Null);
    }

    [Test]
    public void Homecoming_MilestonesComeFirst_AndOnlyOnce()
    {
        var said = new HashSet<string>();
        foreach (var run in new[] { 1, 2, 3, 10, 25, 50 })
        {
            IsFrom(Home(Died(run, "orc"), "orc", said), $"between_runs.milestone.run_{run}");
            Assert.That(said, Does.Contain($"between_runs.milestone.run_{run}"));
        }
        Assert.That(Lines.GetPool("between_runs.milestone.run_1"), Does.Not.Contain(Home(Died(1, "orc"), "orc", said)));
    }

    [Test]
    public void Homecoming_TakesTurnsBetweenCauseDepthAndNothingInParticular()
    {
        IsFrom(Home(Died(4, "orc_brute"), "orc"), "between_runs.died.unshriven");
        IsFrom(Home(Died(5, "orc_brute"), "orc"), "between_runs.died.band_1");
        IsFrom(Home(Died(6, "orc_brute"), "orc"), "between_runs");
        IsFrom(Home(Died(7, "skeleton"), "undead"), "between_runs.died.undead");
        IsFrom(Home(Died(7, "slime"), "beast"), "between_runs.died.beast");
        IsFrom(Home(Died(7, cause: "hazard")), "between_runs.died.hazard");
        IsFrom(Home(Died(8, "slime", floor: 6), "beast"), "between_runs.died.band_2");
        IsFrom(Home(Died(7, "troll"), "orc"), "between_runs.died.band_1");   // on the orcs' side, but it holds no line
    }

    [Test]
    public void Homecoming_KnowsAWinAndALossAtTheWeighing()
    {
        IsFrom(Home(new PostRunContext(false, null, null, 25, 7, EndingType.Theft)), "between_runs.survived.theft");
        IsFrom(Home(Died(7, cause: "weighing_loss_debt", ending: EndingType.LossDebt, floor: 25)), "between_runs.weighing_loss");
    }

    [Test]
    public void Homecoming_NeverSilent_AndAPoolGoesRoundBeforeItRepeats()
    {
        for (int run = 1; run <= 200; run++)
            foreach (var floor in new[] { 1, 5, 6, 25 })
                Assert.That(Home(Died(run, "troll", floor: floor), "orc"), Is.Not.Null.And.Not.Empty);

        int size = Lines.GetPool("between_runs")!.Count;
        var walked = Enumerable.Range(2, size).Select(i => Home(Died(i * 3, "orc"), "orc")).ToList();
        Assert.That(walked.Distinct().Count(), Is.EqualTo(size));
    }

    [Test]
    public void EveryDeathPoolSheHas_CanBeReached()
    {
        foreach (var key in Lines.PoolKeys.Where(k => k.StartsWith("on_death.") && k != "on_death.hazard"))
            IsFrom(RunEndVoice.DeathLine(Lines, Died(9, key["on_death.".Length..])), key);
    }
}
