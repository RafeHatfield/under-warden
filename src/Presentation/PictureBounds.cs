using Godot;

namespace UnderWarden.Presentation;

/// <summary>Where in a picture something is drawn. Remembered for each picture: reading one back is slow.</summary>
internal static class PictureBounds
{
    private static readonly Dictionary<string, Rect2> _known = new();

    /// <summary>The smallest box round every pixel that isn't empty, in the picture's own pixels.</summary>
    public static Rect2 DrawnPart(Texture2D texture)
    {
        if (_known.TryGetValue(texture.ResourcePath, out var known)) return known;
        var used = texture.GetImage()?.GetUsedRect() ?? new Rect2I(Vector2I.Zero, (Vector2I)texture.GetSize());
        return _known[texture.ResourcePath] = new Rect2(used.Position, used.Size);
    }
}
