using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// Which main screen is on, and how big the screen is. The choice is --ui on the command line, else ui_look in config/game_settings.yaml.
/// Corners is the one Rafe picked (2026-12-30). The cape is parked. "classic" is the old one with the bars, and the art test rooms use it.
/// </summary>
internal static class PlayLook
{
    public const string Classic = "classic";
    public static readonly string[] All = { "corners", "cape", Classic };

    public static string Read(string? onCommandLine, string inConfig)
    {
        foreach (var key in new[] { onCommandLine, inConfig }) if (key != null && All.Contains(key)) return key;
        return Classic;
    }

    public static PlayScreen? Make(string key) => key switch { "corners" => new Corners(), "cape" => new Cape(), _ => null };

    /// <summary>
    /// Fill the glass. The game was drawn on 720 units and grown by whole numbers only, which left a black frame on every phone that isn't a
    /// multiple of 720 wide: 15 dots on each side of an SE, and a third of the screen on the wide ones. Dots stay whole here as well, but the
    /// screen has as many units as fit.
    /// </summary>
    public static void Fit(Window window)
    {
        void Now()
        {
            float k = Mathf.Max(1, Mathf.Round(window.Size.X / 720f));
            var size = (Vector2I)((Vector2)window.Size / k).Floor();
            if (size.X > 100 && window.ContentScaleSize != size) window.ContentScaleSize = size;
        }
        Now();
        window.SizeChanged += Now;
    }

    /// <summary>What the notch and the home bar cover, in screen units.</summary>
    public static (float Top, float Bottom) Insets(Viewport viewport)
    {
        if (!OS.HasFeature("mobile")) return (0, 0);
        var safe = DisplayServer.GetDisplaySafeArea();
        var window = DisplayServer.WindowGetSize();
        float k = window.X / viewport.GetVisibleRect().Size.X;
        return (Mathf.Max(0, safe.Position.Y) / k, Mathf.Max(0, window.Y - safe.End.Y) / k);
    }
}
