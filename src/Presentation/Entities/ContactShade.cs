using Godot;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// The soft dark patch where a figure or an item meets the floor. Without it they float. It is a file beside the picture,
/// `&lt;picture&gt;_contact.png`, 8 px wider on every side, as the furniture's is. A tileset without such files gets none.
/// </summary>
internal static class ContactShade
{
    private const string NodeName = "ContactShade";

    /// <summary>The shade that belongs to a picture, or null.</summary>
    public static Texture2D? Of(Texture2D? picture)
    {
        var path = picture?.ResourcePath;
        if (string.IsNullOrEmpty(path) || !path.EndsWith(".png")) return null;
        var shadePath = path[..^4] + "_contact.png";
        return ResourceLoader.Exists(shadePath) ? GD.Load<Texture2D>(shadePath) : null;
    }

    /// <summary>Lay the shade of the host's own picture under it. Call again when the picture changes.</summary>
    public static void Attach(Sprite2D host)
    {
        if (host.GetNodeOrNull<Sprite2D>(NodeName) is { } old) old.SafeFree();

        if (Of(host.Texture) is not { } texture) return;

        host.AddChild(new Sprite2D
        {
            Name = NodeName,
            Texture = texture,
            Centered = true,
            Offset = host.Offset,
            ShowBehindParent = true,
            TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
        });
    }

    /// <summary>The host shows another picture of the same figure: put that one's shade in the place of the old.</summary>
    public static void Follow(Sprite2D host)
    {
        if (host.GetNodeOrNull<Sprite2D>(NodeName) is { } shade && Of(host.Texture) is { } texture) shade.Texture = texture;
    }
}
