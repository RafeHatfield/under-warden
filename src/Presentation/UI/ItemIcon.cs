using Godot;

namespace UnderWarden.Presentation.UI;

/// <summary>
/// An item's picture in a slot: cut to what is drawn, in the middle, and only ever whole times as big. Stretching a 32 px picture over a
/// 58 px slot makes some of its pixels twice as wide as others, and a bottle that stands at the foot of its square hangs low in the slot.
/// Every picture in slots of one size grows by the same number, so a ring stays smaller than a sword.
/// </summary>
public sealed partial class ItemIcon : Control
{
    /// <summary>What nearly every item fits in, in its own pixels. The slot's size over this is how many times it grows.</summary>
    private const float Roomy = 28f;

    private static readonly System.Collections.Generic.Dictionary<string, Rect2> _drawnParts = new();

    private Texture2D? _texture;

    public Texture2D? Texture
    {
        get => _texture;
        set { _texture = value; QueueRedraw(); }
    }

    public override void _Draw()
    {
        if (_texture == null) return;
        var part = DrawnPart(_texture);
        if (part.Size.X < 1 || part.Size.Y < 1) return;

        float fits = Mathf.Min(Size.X / part.Size.X, Size.Y / part.Size.Y);
        float times = Mathf.Min(Mathf.Max(1f, Mathf.Floor(Mathf.Min(Size.X, Size.Y) / Roomy)), Mathf.Floor(fits));
        if (times < 1f) times = fits;      // a slot smaller than the picture

        var size = part.Size * times;
        DrawTextureRectRegion(_texture, new Rect2(((Size - size) / 2f).Floor(), size), part);
    }

    /// <summary>The part of a picture that isn't empty. Remembered: reading a picture back is slow.</summary>
    private static Rect2 DrawnPart(Texture2D texture)
    {
        if (_drawnParts.TryGetValue(texture.ResourcePath, out var known)) return known;
        var used = texture.GetImage()?.GetUsedRect() ?? new Rect2I(Vector2I.Zero, (Vector2I)texture.GetSize());
        return _drawnParts[texture.ResourcePath] = new Rect2(used.Position, used.Size);
    }
}
