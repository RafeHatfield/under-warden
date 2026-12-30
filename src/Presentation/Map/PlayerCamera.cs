using UnderWarden.Logic.ECS;
using Godot;

namespace UnderWarden.Presentation.Map;

/// <summary>
/// The camera follows whoever the player moves, every frame, on a soft spring: it starts with them and settles just after they do. It used to
/// wait until they were three squares off and then leap there in a tenth of a second, which on a phone is the whole room jumping.
///
/// A drag looks elsewhere (Pan) and stays there until somebody moves again. A pinch zooms (ZoomBy) and settles on the nearest half step.
/// It moves GameView; what it holds in the middle is the clear part of the screen, between the bars (ClearTop, ClearBottom).
/// </summary>
public static class PlayerCamera
{
    public const float DefaultZoom = 3.0f;

    /// <summary>How much of the top and the bottom of the screen the main screen's own things cover, in screen units. The screen sets these.</summary>
    public static float ClearTop { get; set; } = 90f;
    public static float ClearBottom { get; set; } = 333f;

    /// <summary>How hard it pulls. 12 trails a run by about two squares and is still within a third of a second.</summary>
    private const float Pull = 13f, ZoomPull = 16f;

    /// <summary>For the art test rooms alone: they are framed on a square's corner, as every picture they are judged beside was.</summary>
    public static Vector2 Aside { get; set; }

    private static Vector2 _at, _speed, _pan;
    private static float _zoom = DefaultZoom, _zoomSpeed;
    private static Vector2 _panFrom;

    /// <summary>The finger is looking elsewhere.</summary>
    public static bool Panned => _pan != Vector2.Zero;

    /// <summary>Be there now: a new floor, a spirit thrown back into its body.</summary>
    public static void Update(Node2D gameView, Entity player, float zoom = DefaultZoom, IMapRenderer? renderer = null)
        => Snap(gameView, (renderer ?? new TopDownRenderer()).GridToScreenCenter(player.X, player.Y), zoom);

    public static void Snap(Node2D gameView, Vector2 focus, float zoom)
    {
        (_at, _speed, _pan, _zoom, _zoomSpeed) = (focus, Vector2.Zero, Vector2.Zero, zoom, 0);
        Place(gameView);
    }

    /// <summary>Called every frame. `focus` is where the picture is now, in GameView's own space; `zoom` is where the zoom is going.</summary>
    public static void Follow(Node2D gameView, double delta, Vector2 focus, float zoom)
    {
        // In steps of a frame at 120, so that a dropped frame doesn't throw the spring.
        int n = Mathf.Clamp(Mathf.CeilToInt((float)delta * 120), 1, 12);
        float d = Mathf.Min((float)delta, 0.1f) / n;
        for (int i = 0; i < n; i++)
        {
            _speed += (Pull * Pull * (focus - _at) - 2 * Pull * _speed) * d;
            _at += _speed * d;
            _zoomSpeed += (ZoomPull * ZoomPull * (zoom - _zoom) - 2 * ZoomPull * _zoomSpeed) * d;
            _zoom += _zoomSpeed * d;
        }
        if ((focus - _at).LengthSquared() < .01f && _speed.LengthSquared() < 1) (_at, _speed) = (focus, Vector2.Zero);
        if (Mathf.Abs(zoom - _zoom) < .002f) (_zoom, _zoomSpeed) = (zoom, 0);
        Place(gameView);
    }

    /// <summary>Somebody moved: come back from wherever the finger was looking, from there and not in a jump.</summary>
    public static void Return() { _at += _pan; _pan = Vector2.Zero; }

    public static void BeginPan() => _panFrom = _pan;
    public static void Pan(Node2D gameView, Vector2 fingerMoved) { _pan = _panFrom - fingerMoved / _zoom; Place(gameView); }

    /// <summary>Two fingers: the zoom goes with them at once.</summary>
    public static void HoldZoom(float zoom) => (_zoom, _zoomSpeed) = (zoom, 0);

    private static void Place(Node2D gameView)
    {
        var screen = gameView.GetViewport().GetVisibleRect().Size;
        var middle = new Vector2(screen.X / 2f, ClearTop + (screen.Y - ClearTop - ClearBottom) / 2f);
        gameView.Scale = new Vector2(_zoom, _zoom);
        // Whole pixels, or the floor's fine lines shimmer while it moves.
        var to = middle - (_at + _pan + Aside) * _zoom;
        gameView.Position = Aside == Vector2.Zero ? to.Round() : to;
    }
}
