using Godot;

namespace UnderWarden.Presentation;

/// <summary>Where in a picture something is drawn. Remembered for each picture: reading one back is slow.</summary>
internal static class PictureBounds
{
    private static readonly Dictionary<string, Rect2> _known = new();
    private static readonly Dictionary<string, Image?> _images = new();

    /// <summary>Is anything drawn at this spot, in the picture's own pixels, or right beside it? A finger isn't exact to the pixel.</summary>
    public static bool Drawn(Texture2D texture, Vector2 at)
    {
        if (!_images.TryGetValue(texture.ResourcePath, out var image)) _images[texture.ResourcePath] = image = texture.GetImage();
        if (image == null) return false;
        var (x, y) = ((int)Mathf.Floor(at.X), (int)Mathf.Floor(at.Y));
        for (int dy = -1; dy <= 1; dy++)
            for (int dx = -1; dx <= 1; dx++)
                if (x + dx >= 0 && y + dy >= 0 && x + dx < image.GetWidth() && y + dy < image.GetHeight() && image.GetPixel(x + dx, y + dy).A > .5f) return true;
        return false;
    }

    /// <summary>The strongest color in it: what a potion is, whatever its glass and cork are.</summary>
    public static Color Brightest(Texture2D texture)
    {
        var best = Colors.White; float most = -1;
        if (texture.GetImage() is not { } image) return best;
        for (int y = 0; y < image.GetHeight(); y++)
            for (int x = 0; x < image.GetWidth(); x++)
                if (image.GetPixel(x, y) is { A: > .5f } c && c.S * c.V > most) (best, most) = (c, c.S * c.V);
        return best;
    }

    /// <summary>The smallest box round every pixel that isn't empty, in the picture's own pixels.</summary>
    public static Rect2 DrawnPart(Texture2D texture)
    {
        if (_known.TryGetValue(texture.ResourcePath, out var known)) return known;
        var used = texture.GetImage()?.GetUsedRect() ?? new Rect2I(Vector2I.Zero, (Vector2I)texture.GetSize());
        return _known[texture.ResourcePath] = new Rect2(used.Position, used.Size);
    }
}
