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

    /// <summary>How hard it pulls. At 13 it trails a walk by one square.</summary>
    private const float Pull = 13f, ZoomPull = 16f;
    /// <summary>
    /// It never trails by more than a square and a half, however fast the run is, or an exploring Sasha would run along the edge of the glass and
    /// see nothing of what lies ahead. Beyond that it is towed along, as on a rope.
    /// </summary>
    private const float Rope = 48f;

    /// <summary>For the art test rooms alone: they are framed on a square's corner, as every picture they are judged beside was.</summary>
    public static Vector2 Aside { get; set; }

    private static Vector2 _at, _speed, _pan;
    private static float _zoom = DefaultZoom, _zoomSpeed;
    private static Vector2 _panFrom;
    private static Vector2 _was;
    /// <summary>After a leap the rope is as long as the leap, and shortens as the picture comes near.</summary>
    private static float _rope = Rope;

    /// <summary>The finger is looking elsewhere.</summary>
    public static bool Panned => _pan != Vector2.Zero;

    /// <summary>Be there now: a new floor, a spirit thrown back into its body.</summary>
    public static void Update(Node2D gameView, Entity player, float zoom = DefaultZoom, IMapRenderer? renderer = null)
        => Snap(gameView, (renderer ?? new TopDownRenderer()).GridToScreenCenter(player.X, player.Y), zoom);

    public static void Snap(Node2D gameView, Vector2 focus, float zoom)
    {
        (_at, _speed, _pan, _zoom, _zoomSpeed) = (focus, Vector2.Zero, Vector2.Zero, zoom, 0);
        (_was, _rope) = (focus, Rope);
        Place(gameView);
    }

    /// <summary>Called every frame. `focus` is where the picture is now, in GameView's own space; `zoom` is where the zoom is going.</summary>
    public static void Follow(Node2D gameView, double delta, Vector2 focus, float zoom)
    {
        // In steps of a frame at 120, so that a dropped frame doesn't throw the spring.
        int n = Mathf.Clamp(Mathf.CeilToInt((float)delta * 120), 1, 12);
        float d = Mathf.Min((float)delta, 0.1f) / n;
        // Several squares in one frame are a leap or somebody else in the middle, and not a run.
        if (_was.DistanceTo(focus) > 80) (_was, _rope) = (focus, float.MaxValue);
        for (int i = 0; i < n; i++)
        {
            var before = _at;
            var to = _was.Lerp(focus, (i + 1f) / n);
            _speed += (Pull * Pull * (to - _at) - 2 * Pull * _speed) * d;
            _at += _speed * d;
            float far = to.DistanceTo(_at);
            _rope = Mathf.Max(Rope, Mathf.Min(_rope, far));
            if (far > _rope) (_at, _speed) = (to + (_at - to) * (_rope / far), (to + (_at - to) * (_rope / far) - before) / d);
            _zoomSpeed += (ZoomPull * ZoomPull * (zoom - _zoom) - 2 * ZoomPull * _zoomSpeed) * d;
            _zoom += _zoomSpeed * d;
        }
        _was = focus;
        if ((focus - _at).LengthSquared() < .01f && _speed.LengthSquared() < 1) (_at, _speed) = (focus, Vector2.Zero);
        if (Mathf.Abs(zoom - _zoom) < .002f) (_zoom, _zoomSpeed) = (zoom, 0);
        Place(gameView);
    }

    /// <summary>Somebody moved: come back from wherever the finger was looking, from there and not in a jump.</summary>
    public static void Return() { if (Panned) _rope = float.MaxValue; _at += _pan; _pan = Vector2.Zero; }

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
