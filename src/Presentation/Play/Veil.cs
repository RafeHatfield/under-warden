using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// The dark between two rooms. It falls, the next floor is built behind it, and it lifts again as if a lamp were turned up. Building a floor takes a
/// moment on a phone: this way nobody sees the picture stand still, and no finger gets through to a room that is about to go.
/// </summary>
internal sealed partial class Veil : CanvasLayer
{
    private const float Falls = .16f, Lifts = .5f;
    private readonly ColorRect _dark = new() { Color = new Color("0b0a09"), Visible = false };
    private Action? _then;
    private float _at;
    private int _wait;

    public Veil()
    {
        Layer = 30;
        _dark.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        AddChild(_dark);
    }

    /// <summary>Let it fall, do this behind it, and lift it again. While it falls another call changes nothing.</summary>
    public void Over(Action then)
    {
        if (_then != null) return;
        _then = then;
        _dark.MouseFilter = Control.MouseFilterEnum.Stop;
        Show(_at);
    }

    /// <summary>It is dark already, as at the start of the app: only lift it.</summary>
    public void Lift() { _wait = 2; Show(1); }

    private void Show(float at)
    {
        _at = at;
        _dark.Visible = at > 0 || _then != null;
        _dark.Color = _dark.Color with { A = at * at * (3 - 2 * at) };
    }

    public override void _Process(double delta)
    {
        // A step after a long frame is a step like any other, or the dark would be gone before it was seen.
        float step = Mathf.Min((float)delta, 1 / 30f);
        if (_then != null)
        {
            Show(Mathf.Min(1, _at + step / Falls));
            if (_at < 1) return;
            var then = _then;
            try { then(); } finally { _then = null; _wait = 2; }
            return;
        }
        if (_at <= 0) return;
        // The new room gets its first pictures in the dark: the lamp and the camera find their places in them.
        if (_wait-- > 0) return;
        _dark.MouseFilter = Control.MouseFilterEnum.Ignore;
        Show(Mathf.Max(0, _at - step / Lifts));
    }
}
