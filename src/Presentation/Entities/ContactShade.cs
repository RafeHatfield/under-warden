using Godot;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// The soft dark patch where a figure or an item meets the floor. Without it they float. It is a file beside the picture,
/// `&lt;picture&gt;_contact.png`, 8 px wider on every side, as the furniture's is. A tileset without such files gets none.
/// </summary>
internal static class ContactShade
{
    private const string NodeName = "ContactShade";

    /// <summary>Lay the shade of the host's own picture under it. Call again when the picture changes.</summary>
    public static void Attach(Sprite2D host)
    {
        if (host.GetNodeOrNull<Sprite2D>(NodeName) is { } old) old.SafeFree();

        var path = host.Texture?.ResourcePath;
        if (string.IsNullOrEmpty(path) || !path.EndsWith(".png")) return;
        var shadePath = path[..^4] + "_contact.png";
        if (!ResourceLoader.Exists(shadePath)) return;

        host.AddChild(new Sprite2D
        {
            Name = NodeName,
            Texture = GD.Load<Texture2D>(shadePath),
            Centered = true,
            Offset = host.Offset,
            ShowBehindParent = true,
            TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
        });
    }
}
