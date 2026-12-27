using System.Security.Cryptography;
using System.Text;
using NUnit.Framework;

namespace UnderWarden.Tests.Content;

/// <summary>
/// The floor is settled and never changes (ART-BIBLE 3.2; Rafe, 2026-12-25). This fails when any file the
/// floor is made from changes: its drawings, its manifests or its light response. It is half of the
/// check: the painter itself runs only in the engine, and tools/drawing_method/check_floor.sh covers it.
///
/// If the floor was changed ON PURPOSE, on Rafe's word, put the new value below in the same commit.
/// </summary>
[TestFixture]
public class FloorArtUnchangedTests
{
    private const string Settled = "7F43D25C766C2D3FF72DBB90A1A8BFD4B901BEEFBCE70817C51EA3A62B6218CE";

    [Test]
    public void FloorArt_IsTheSettledFloor()
    {
        string assets = Path.Combine(RepoRoot(), "src", "Presentation", "assets");
        var files = Directory.GetFiles(Path.Combine(assets, "tier1_ashlar"), "*.png")
            .Concat(Directory.GetFiles(Path.Combine(assets, "tier1_floors"), "*.png"))
            .Where(f => !IsStandIn(f))
            .Append(Path.Combine(assets, "tier1_ashlar", "MANIFEST.json"))
            .Append(Path.Combine(assets, "tier1_floors", "MANIFEST.json"))
            .Append(Path.Combine(assets, "shaders", "tier1_polish.gdshader"))
            .OrderBy(f => Path.GetRelativePath(assets, f).Replace('\\', '/'), StringComparer.Ordinal);

        using var sha = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        foreach (var f in files)
        {
            sha.AppendData(Encoding.UTF8.GetBytes(Path.GetRelativePath(assets, f).Replace('\\', '/')));
            sha.AppendData(SHA256.HashData(File.ReadAllBytes(f)));
        }

        Assert.That(Convert.ToHexString(sha.GetHashAndReset()), Is.EqualTo(Settled),
            "A file the floor is made from has changed. The floor never changes: see docs/DRAWING-METHOD.md.");
    }

    /// <summary>Test-room objects share the folder but are not floor: the stand-ins (9940 to 9958, land.py), the art
    /// generator's templates (9960 to 9963, 9980 to 9985, 9900 to 9919, 10000 to 10049, 10730 to 10759, templates.py) and its results (9970 to 9973, 9990 to 9995, 9920 to 9939, 10050 to 10099, 10760 to 10789,
    /// generate.py), all in tools/drawing_method.</summary>
    private static bool IsStandIn(string file)
    {
        var parts = Path.GetFileNameWithoutExtension(file).Split('_');
        return parts.Length > 2 && int.TryParse(parts[2], out int id) && id is (>= 9940 and <= 9958) or (>= 9960 and <= 9963) or (>= 9970 and <= 9973)
            or (>= 9980 and <= 9985) or (>= 9990 and <= 9995) or (>= 9900 and <= 9939) or (>= 10000 and <= 10099) or (>= 10730 and <= 10789);
    }

    private static string RepoRoot()
    {
        var dir = new DirectoryInfo(TestContext.CurrentContext.TestDirectory);
        while (dir != null && !File.Exists(Path.Combine(dir.FullName, "project.godot"))) dir = dir.Parent;
        return dir?.FullName ?? throw new InvalidOperationException("repository root not found");
    }
}
