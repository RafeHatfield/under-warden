using UnderWarden.Logic.Content;
using UnderWarden.Logic.Endgame;

namespace UnderWarden.Logic.Voice;

/// <summary>
/// The two things Hollowmark says when a run is over: one about the death, and one about being home again.
/// The home line follows the selection contract in docs/systems/between_runs_conditioning.md.
///
/// Pure and repeatable. There is no randomness at all: a pool is walked in order as the run counter climbs,
/// so nothing repeats until its pool has been round, and no stream of random numbers is touched. The one
/// thing remembered between runs is which milestone lines have been said, in the caller's fired set.
/// </summary>
public static class RunEndVoice
{
    /// <summary>
    /// What she says over the body, or null when nobody died here: a win, or walking out of the Weighing.
    /// </summary>
    public static string? DeathLine(VoiceLineRegistry lines, PostRunContext run)
    {
        if (!run.Died || WalkedOut(run)) return null;
        string key = LostAtTheWeighing(run) ? "on_death"
            : run.CauseOfDeath == "hazard" ? "on_death.hazard"
            : string.IsNullOrEmpty(run.KillerSpecies) ? "on_death"        // poison or fire finished it: no killer to name
            : $"on_death.{run.KillerSpecies}";                            // a species with no line falls back to on_death
        return Pick(lines, key, run.RunNumber);
    }

    /// <summary>
    /// What she says when Sasha is home. There is always one. A milestone is said once ever and recorded in
    /// <paramref name="milestonesSaid"/>.
    /// </summary>
    /// <param name="killerFaction">Faction of the killer species, or null when unknown or not a monster.</param>
    public static string? HomecomingLine(VoiceLineRegistry lines, PostRunContext run, string? killerFaction,
        ISet<string> milestonesSaid)
    {
        string milestone = $"between_runs.milestone.run_{run.RunNumber}";
        if (lines.PoolKeys.Contains(milestone) && milestonesSaid.Add(milestone))
            return Pick(lines, milestone, 0);

        // Each pool is visited every third run, so that is how fast it is walked.
        int visit = Math.Max(0, run.RunNumber) / 3;
        foreach (var key in HomecomingPools(run, killerFaction))
            if (lines.PoolKeys.Contains(key) && Pick(lines, key, visit) is { } line)
                return line;
        return null;
    }

    /// <summary>The pools to try, best first. The last one always has lines.</summary>
    private static IEnumerable<string> HomecomingPools(PostRunContext run, string? killerFaction)
    {
        if (!run.Died)
        {
            var ending = run.Ending switch
            {
                EndingType.CleanAudit => "clean_audit",
                EndingType.Theft      => "theft",
                EndingType.Swap       => "swap",
                _                     => null,
            };
            if (ending != null) yield return $"between_runs.survived.{ending}";
        }
        else if (LostAtTheWeighing(run) || WalkedOut(run))
        {
            yield return "between_runs.weighing_loss";
        }
        else
        {
            var cause = CausePool(run, killerFaction);
            var band = $"between_runs.died.band_{Math.Clamp((run.FloorReached - 1) / 5 + 1, 1, 5)}";
            // Turn about: what did it, how deep, and then nothing in particular.
            switch (run.RunNumber % 3)
            {
                case 1:
                    if (cause != null) yield return cause;
                    yield return band;
                    break;
                case 2:
                    yield return band;
                    break;
            }
        }
        yield return "between_runs";
    }

    private static string? CausePool(PostRunContext run, string? killerFaction)
    {
        if (run.CauseOfDeath == "hazard") return "between_runs.died.hazard";
        if (string.IsNullOrEmpty(run.KillerSpecies)) return null;
        return killerFaction switch
        {
            // Trolls and the like share the orcs' side but not their post, and those lines are about the post.
            "orc"     => run.KillerSpecies.StartsWith("orc", StringComparison.Ordinal) ? "between_runs.died.unshriven" : null,
            "undead"  => "between_runs.died.undead",
            "beast"   => "between_runs.died.beast",
            "cultist" => "between_runs.died.cultist",
            _         => null,
        };
    }

    private static bool WalkedOut(PostRunContext run) =>
        run.Ending == EndingType.LossRefused || run.CauseOfDeath == WeighingConstants.LossRefusedCause;

    private static bool LostAtTheWeighing(PostRunContext run) =>
        run.Ending is EndingType.LossGuardians or EndingType.LossDebt;

    private static string? Pick(VoiceLineRegistry lines, string key, int turn) =>
        lines.GetPool(key) is { Count: > 0 } pool ? pool[Math.Max(0, turn) % pool.Count] : null;
}
