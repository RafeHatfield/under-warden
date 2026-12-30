using Godot;
using System.Linq;
using UnderWarden.Logic.Content;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// The feather in the hero's hat: small pictures of its own, laid on the hat, which his own pictures wear without it. A child of his sprite, so it goes,
/// flashes, fades and is hidden with him. FeatherSway says how it lies, and the tileset where his head is in each of his pictures.
/// </summary>
public sealed partial class HeroPlume : Sprite2D
{
    private readonly Vector2I[] _heads = [];
    private readonly FeatherSway _sway = new();
    private Vector2 _at;

    public HeroPlume() { }                                     // the engine wants one

    private HeroPlume(Vector2I[] heads) => _heads = heads;

    /// <summary>Put it on his hat, at rest. Null where the tileset names none.</summary>
    public static HeroPlume? Attach(Sprite2D host, SpriteMapping sprites)
    {
        if (sprites.PlumePath is not { } path) return null;
        if (!ResourceLoader.Exists(path)) { GD.PrintErr($"[HeroPlume] missing picture: {path}"); return null; }
        var plume = new HeroPlume(sprites.PlayerHeadPoints.Select(p => new Vector2I(p.X, p.Y)).ToArray())
        {
            Name = "HeroPlume", Texture = GD.Load<Texture2D>(path), Hframes = FeatherSway.Bends.Length, Vframes = FeatherSway.Curls.Length,
            Centered = true, Offset = host.Offset, TextureFilter = host.TextureFilter, LightMask = host.LightMask, Material = host.Material,
        };
        plume.Show(FeatherSway.RestBend, FeatherSway.RestCurl);
        host.AddChild(plume);
        return plume;
    }

    private void Show(int bend, int curl) => Frame = curl * FeatherSway.Bends.Length + bend;

    /// <summary>He stands there now, in this picture (counted from 1).</summary>
    public void StartAt(Vector2 host, int picture) => _at = host + Head(picture);

    public void Knock() => _sway.Knock();
    public void Whip(bool rightward) => _sway.Whip(rightward);

    /// <summary>He is there after `seconds` more, in this picture (counted from 1). `carried` is false when he was put there and didn't walk.</summary>
    public void Follow(double seconds, Vector2 host, int picture, bool carried)
    {
        var head = Head(picture);
        Position = head;
        var speed = carried && seconds > 0 ? (host + head - _at) / (float)seconds : Vector2.Zero;
        _at = host + head;
        _sway.Next(seconds, speed.X, -speed.Y);
        Show(_sway.Bend, _sway.Curl);
    }

    private Vector2 Head(int picture) => picture <= _heads.Length ? _heads[picture - 1] : Vector2.Zero;
}
