using Godot;

namespace UnderWarden.Presentation.Input;

/// <summary>
/// Holding a finger on the map, or resting the mouse on it, is a look and never an act.
///
/// Main tells it about every finger that lands on the map itself (Begin), moves away (End) or lifts (Lift). It doesn't listen by itself: then a
/// finger on a panel looked at the room behind it, a drag of the map opened a card, and the pointer that the engine makes up for every touch
/// opened one after each tap (#77).
/// </summary>
public sealed partial class LongPressDetector : Node
{
    /// <summary>Seconds a finger rests before it is a look.</summary>
    private const float TouchThreshold = 0.35f;

    /// <summary>Seconds a real mouse rests before it is one.</summary>
    private const float HoverThreshold = 0.3f;

    [Signal]
    public delegate void LongPressDetectedEventHandler(Vector2 screenPosition);

    private bool _touching, _looked;
    private Vector2 _touchPosition;
    private float _held;

    private Vector2 _mouse;
    private float _still;
    private bool _hovered = true;

    public void Begin(Vector2 at) => (_touching, _looked, _touchPosition, _held) = (true, false, at, 0);

    /// <summary>The finger went for a walk: it was a drag.</summary>
    public void End() => _touching = false;

    /// <summary>The finger is up. True if it had been looking, so that lifting it must do nothing.</summary>
    public bool Lift()
    {
        _touching = false;
        bool looked = _looked;
        _looked = false;
        return looked;
    }

    /// <summary>The finger that is down has been resting: it is a look.</summary>
    public bool Looking => _looked;

    public override void _Input(InputEvent @event)
    {
        if (@event is not InputEventMouseMotion motion || motion.Device == InputEvent.DeviceIdEmulation) return;
        if (_mouse.DistanceTo(motion.GlobalPosition) <= 2f) return;
        (_mouse, _still, _hovered) = (motion.GlobalPosition, 0, false);
    }

    public override void _Process(double delta)
    {
        if (_touching)
        {
            _held += (float)delta;
            if (_held >= TouchThreshold)
            {
                (_touching, _looked) = (false, true);
                EmitSignal(SignalName.LongPressDetected, _touchPosition);
            }
        }
        if (_hovered) return;
        _still += (float)delta;
        if (_still < HoverThreshold) return;
        _hovered = true;
        EmitSignal(SignalName.LongPressDetected, _mouse);
    }

    /// <summary>A tap acted: whatever was being waited for isn't any more.</summary>
    public void Cancel() => (_touching, _held, _hovered) = (false, 0, true);
}
