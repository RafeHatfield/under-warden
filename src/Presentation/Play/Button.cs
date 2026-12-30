using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// Something to press. It sinks with the finger, acts when the finger lifts inside it and springs back past its size, so that a press is felt.
/// Holding it is a second thing (Held). Sliding off takes it back. The square that hears a finger is the whole of it, picture or not.
///
/// One that can be carried (Carried) comes loose under a resting finger. Moved on, it goes along; let go where it is, it is looked at (Held).
/// One that lifts at once (LiftsAtOnce) doesn't wait for the finger to rest.
/// One that slides (Slid) hands a quick stroke on to whatever it is part of.
/// </summary>
internal partial class Button : Control
{
    private const float HoldFor = .38f;

    public Texture2D? Picture;
    public int Times = Ink.Dot;
    public string Count = "";
    public Color CountColor = Ink.Bone;
    /// <summary>Turns until it can be used again, or 0.</summary>
    public int Wait;
    public bool Dim, Chosen;
    /// <summary>The picture is somebody, and wants the lamp's color.</summary>
    public bool Somebody;
    public Texture2D? Stone;
    public Action? Tapped, Held;
    /// <summary>The thing has come loose and the finger is here. Dropped is where it was let go.</summary>
    public Action<Vector2>? Carried, Dropped;
    public bool LiftsAtOnce;
    /// <summary>How far a stroke that began on this one has gone, and whether it is over.</summary>
    public Action<Vector2, bool>? Slid;
    /// <summary>Its picture is somewhere else just now.</summary>
    public bool Away;
    public Vector2 Nudge;

    private enum Finger { Off, Down, Rests, Carries, Slides }
    private Finger _finger;
    private Vector2 _from;
    private float _age;
    private Spring _scale = new(1), _shown = new(1), _lift = new(0);

    public bool Down => _finger is Finger.Down or Finger.Rests;
    /// <summary>A finger has rested on it long enough: it is loose.</summary>
    public bool IsLoose => _finger is Finger.Rests or Finger.Carries && Carried != null;

    /// <summary>Comes and goes with a pop instead of being there.</summary>
    public bool Out { get => _shown.To > .5f; set { _shown.To = value ? 1 : 0; MouseFilter = value ? MouseFilterEnum.Stop : MouseFilterEnum.Ignore; if (value) Visible = true; } }
    public void OutAtOnce(bool value) { Out = value; _shown = new(value ? 1 : 0); Visible = value; }

    /// <summary>Something went into it: it jumps.</summary>
    public void Jump() { _scale.Speed = 6; QueueRedraw(); }

    public override void _GuiInput(InputEvent @event)
    {
        var (pressed, at) = @event switch
        {
            InputEventMouseButton { ButtonIndex: MouseButton.Left } mb => ((bool?)mb.Pressed, mb.Position),
            InputEventScreenTouch touch => (touch.Pressed, touch.Position),
            _ => (null, default),
        };
        if (@event is InputEventMouseMotion or InputEventScreenDrag) { if (_finger != Finger.Off) { AcceptEvent(); Moves(GetGlobalTransformWithCanvas() * (@event is InputEventMouse mouse ? mouse.Position : ((InputEventScreenDrag)@event).Position)); } return; }
        if (pressed is not { } down) return;
        AcceptEvent();
        if (down == (_finger != Finger.Off)) return;
        QueueRedraw();
        var here = GetGlobalTransformWithCanvas() * at;
        if (down) { (_finger, _age, _from) = (Finger.Down, 0, here); _scale.To = .9f; _scale.Speed = -4; return; }
        var was = _finger;
        _finger = Finger.Off;
        _scale.To = 1;
        switch (was)
        {
            case Finger.Down when new Rect2(Vector2.Zero, Size).Grow(8).HasPoint(at): Tapped?.Invoke(); break;
            case Finger.Rests when Carried != null: Held?.Invoke(); break;
            case Finger.Carries: Dropped?.Invoke(here); break;
            case Finger.Slides: Slid?.Invoke(here - _from, true); break;
        }
    }

    private void Moves(Vector2 to)
    {
        float far = to.DistanceTo(_from);
        if (_finger == Finger.Down && LiftsAtOnce && Carried != null && far > 16) { _finger = Finger.Carries; _scale.To = 1; QueueRedraw(); }
        if (_finger == Finger.Down && Slid != null && far > 20) { _finger = Finger.Slides; _scale.To = 1; QueueRedraw(); }
        if (_finger == Finger.Rests && Carried != null && far > 16) _finger = Finger.Carries;
        if (_finger == Finger.Slides) Slid!(to - _from, false);
        if (_finger == Finger.Carries) Carried!(to);
    }

    public override void _Process(double delta)
    {
        if (_finger == Finger.Down && (Held != null || Carried != null) && (_age += (float)delta) >= HoldFor)
        {
            _finger = Finger.Rests;
            _scale.To = 1.12f;
            if (Carried == null) Held!();
            else Godot.Input.VibrateHandheld(12);
        }
        _lift.To = Chosen ? 1 : 0;
        bool moves = _scale.Step(delta, 30, .42f) | _shown.Step(delta, 20, .6f) | _lift.Step(delta, 20, .5f);
        if (!Out && _shown.Still) Visible = false;
        if (moves || Chosen) QueueRedraw();
    }

    public override void _Draw()
    {
        float s = _scale.At * Mathf.Max(0, _shown.At);
        if (s <= .02f) return;
        var middle = Size / 2;
        DrawSetTransform(middle - middle * s, 0, new Vector2(s, s));
        Paint(middle + Nudge - new Vector2(0, _lift.At * 12), _lift.At);
        DrawSetTransform(Vector2.Zero);
    }

    protected virtual void Paint(Vector2 middle, float lift)
    {
        if (Stone != null) this.Stretch(Down ? Ink.Frame("slab_down") : Stone, new Rect2(Vector2.Zero, Size), 9, 9);
        if (Stone != null && Down) middle.Y += Ink.Dot;
        var tint = Dim ? new Color(.38f, .38f, .42f, .9f) : Somebody ? Ink.Lamplit : Colors.White;
        if (Away) tint.A *= .22f;
        if (Picture != null) this.Thing(Picture, middle, Times, tint);
        if (lift > .1f) Brackets(middle, lift);
        if (Wait > 0) this.Write($"{Wait}", middle + new Vector2(0, 14), Ink.Bone, Ink.Big, Ink.Side.Middle);
        else if (Count != "" && !Away) WriteCount(middle);
    }

    protected virtual void WriteCount(Vector2 middle) => this.Write(Count, new Vector2(Size.X - 12, Size.Y - 14), CountColor, Ink.Plain, Ink.Side.Right);

    protected void Brackets(Vector2 middle, float lift)
    {
        float grow = 3 * Mathf.Sin(Time.GetTicksMsec() / 180f);
        float half = 45 + grow + (1 - lift) * 30;
        this.Stretch(Ink.Frame("bracket"), new Rect2(middle - new Vector2(half, half), new Vector2(2 * half, 2 * half)), 7, 7, tint: new Color(1, 1, 1, lift));
    }
}

/// <summary>A thing lying there with no stone under it, its number in its own color over its shoulder.</summary>
internal sealed partial class Loose : Button
{
    protected override void WriteCount(Vector2 middle) => this.Write(Count, middle + new Vector2(30, -26), CountColor, Ink.Plain, Ink.Side.Middle);
}
