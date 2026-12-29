using Godot;
using System.Linq;
using UnderWarden.Logic.Content;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// Changes the hero's picture, and the shade under it, as he stands and walks. A child of his sprite. HeroGait says which picture.
/// It only watches where his sprite is, so everything that moves him (a step, a walk to a tapped square, Explore) moves his feet.
/// </summary>
public sealed partial class HeroFigure : Node
{
    private const float Square = 32f;
    /// <summary>Further than this between two drawn frames is a teleport or a new floor, not a stride.</summary>
    private const float Leap = 1.5f;

    private readonly Sprite2D _host = null!;
    private readonly Texture2D[] _pictures = [];
    /// <summary>Held only so that the shades stay loaded: a step must not read a file.</summary>
    private readonly Texture2D?[] _shades = [];
    private readonly HeroGait _gait = null!;
    private Vector2 _at;

    public HeroFigure() { }                                    // the engine wants one

    private HeroFigure(Sprite2D host, Texture2D[] pictures, Texture2D?[] shades, HeroGait gait)
    {
        (Name, _host, _pictures, _shades, _gait, _at) = ("HeroFigure", host, pictures, shades, gait, host.Position);
    }

    /// <summary>False while he lunges at someone: that is not a step.</summary>
    public bool Stepping { get; set; } = true;

    /// <summary>Give the sprite its moving pictures. Nothing happens where the tileset names fewer than two, or one of the files is missing.</summary>
    public static HeroFigure? Attach(Sprite2D host, SpriteMapping sprites)
    {
        int idle = sprites.PlayerIdleFrames, walk = sprites.PlayerWalkFrames;
        if (idle < 1 || idle + walk < 2) return null;
        // A picture taken for a check must come out the same twice, so he holds his breath for it. --moving 1 lets him move.
        var args = OS.GetCmdlineArgs();
        if (args.Contains("--art-scene-capture") && !args.Contains("--moving")) return null;
        var pictures = new Texture2D[idle + walk];
        var shades = new Texture2D?[idle + walk];
        for (int i = 0; i < pictures.Length; i++)
        {
            var path = sprites.GetFramePath(sprites.PlayerSprite, i + 1);
            if (!ResourceLoader.Exists(path)) { GD.PrintErr($"[HeroFigure] missing picture, he stays still: {path}"); return null; }
            pictures[i] = GD.Load<Texture2D>(path);
            shades[i] = ContactShade.Of(pictures[i]);
        }
        var figure = new HeroFigure(host, pictures, shades, new HeroGait(idle, walk));
        host.AddChild(figure);
        return figure;
    }

    public override void _Process(double delta)
    {
        if (_gait == null) return;
        float squares = _host.Position.DistanceTo(_at) / Square;
        _at = _host.Position;
        var picture = _pictures[_gait.Next(delta, Stepping && squares is > .002f and < Leap ? squares : 0) - 1];
        if (_host.Texture == picture) return;
        _host.Texture = picture;
        ContactShade.Follow(_host);
    }
}
