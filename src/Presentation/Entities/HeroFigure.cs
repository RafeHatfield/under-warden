using Godot;
using System.Linq;
using UnderWarden.Logic.Content;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// Changes the hero's picture, and the shade under it, as he stands, walks, strikes and is struck. A child of his sprite. HeroGait says which picture.
/// It only watches where his sprite is, so everything that moves him (a step, a walk to a tapped square, Explore) moves his feet.
/// A fight is watched the same way: how far a lunge has carried him, and the red he flashes when he is hit. So the pictures keep time with the game's own animation at any speed.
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

    /// <summary>Nearer to where he stood than this, in pixels of the floor, he isn't lunging.</summary>
    private const float Still = .3f;
    private bool _lunges, _rightward;
    private Vector2 _stood;
    private float _out;
    private HeroPlume? _plume;
    private HeroAct _did;

    /// <summary>He has pictures for a fight.</summary>
    public bool Fights { get; private init; }

    /// <summary>What moves his sprite from now on is a step.</summary>
    public void Step() => _lunges = false;

    /// <summary>What moves his sprite from now on is a lunge from where he stands, not a step.</summary>
    public void Lunge(bool rightward) => (_lunges, _rightward, _stood, _out) = (true, rightward, _host.Position, 0);

    private HeroAct Act()
    {
        var tint = _host.Modulate;
        if (tint.G < .95f * Mathf.Max(tint.R, tint.B)) return HeroAct.Hit;
        if (!_lunges) return HeroAct.None;
        float was = _out; _out = _host.Position.DistanceTo(_stood);
        return _out < Still ? HeroAct.None : _out > was + .01f ? HeroAct.Out : HeroAct.Back;
    }

    /// <summary>Give the sprite its moving pictures. Nothing happens where the tileset names fewer than two, or one of the files is missing.</summary>
    public static HeroFigure? Attach(Sprite2D host, SpriteMapping sprites)
    {
        var plume = HeroPlume.Attach(host, sprites);
        int idle = sprites.PlayerIdleFrames, walk = sprites.PlayerWalkFrames, attack = sprites.PlayerAttackFrames, hit = sprites.PlayerHitFrames;
        if (idle < 1 || idle + walk < 2) return null;
        // A picture taken for a check must come out the same twice, so he holds his breath for it. --moving 1 lets him move.
        var args = OS.GetCmdlineArgs();
        if (args.Contains("--art-scene-capture") && !args.Contains("--moving")) return null;
        var pictures = new Texture2D[idle + walk + attack + hit];
        var shades = new Texture2D?[pictures.Length];
        for (int i = 0; i < pictures.Length; i++)
        {
            var path = sprites.GetFramePath(sprites.PlayerSprite, i + 1);
            if (!ResourceLoader.Exists(path)) { GD.PrintErr($"[HeroFigure] missing picture, he stays still: {path}"); return null; }
            pictures[i] = GD.Load<Texture2D>(path);
            shades[i] = ContactShade.Of(pictures[i]);
        }
        var figure = new HeroFigure(host, pictures, shades, new HeroGait(idle, walk, attack, hit)) { Fights = attack > 0, _plume = plume };
        plume?.StartAt(host.Position, 1);
        host.AddChild(figure);
        return figure;
    }

    public override void _Process(double delta)
    {
        if (_gait == null) return;
        float squares = _host.Position.DistanceTo(_at) / Square;
        _at = _host.Position;
        var act = Act();
        int shown = _gait.Next(delta, !_lunges && squares is > .002f and < Leap ? squares : 0, act, _rightward);
        if (act != _did)
        {
            if (act == HeroAct.Hit) _plume?.Knock();
            else if (act == HeroAct.Back) _plume?.Whip(_rightward);
            _did = act;
        }
        _plume?.Follow(delta, _host.Position, shown, squares < Leap);
        var picture = _pictures[shown - 1];
        if (_host.Texture == picture) return;
        _host.Texture = picture;
        ContactShade.Follow(_host);
    }
}
