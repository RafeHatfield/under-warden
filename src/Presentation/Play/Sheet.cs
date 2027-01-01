using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// Something held up over the room: the bag, the menu, a letter. The room goes dark behind it, it comes up with a small spring, and a tap beside what
/// lies on it puts it away again (if ClosesBeside). What it shows hangs in Body, which is as large as the glass and moves in one piece.
/// </summary>
internal abstract partial class Sheet : Control
{
    protected readonly Sketch Body = new();
    protected Spring Shown = new(0);
    protected float Top, Bottom;
    protected float W => Size.X;
    protected float H => Size.Y;
    /// <summary>How dark the room gets.</summary>
    protected float Dark = .8f;
    protected bool ClosesBeside;
    private bool _pressed;

    public Action? Closed;
    public bool Up => Shown.To > .5f;

    protected Sheet()
    {
        Visible = false;
        MouseFilter = MouseFilterEnum.Stop;
        SetAnchorsPreset(LayoutPreset.FullRect);
        Body.Paint = Paint;
        AddChild(Body);
        Resized += () => { if (Visible) Place(); };
    }

    protected abstract void Layout();
    protected abstract void Paint(Sketch on);

    protected void Place()
    {
        (Top, Bottom) = PlayLook.Insets(GetViewport());
        Body.Size = Size;
        Layout();
        Body.QueueRedraw();
    }

    public virtual void Open()
    {
        Visible = true;
        MouseFilter = MouseFilterEnum.Stop;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        if (Shown.To < .5f) Shown.Speed = 0;
        Shown.To = 1;
        _pressed = false;
        Place();
        Settle();
    }

    /// <summary>It lets go of the glass at once. What is still seen of it is only on its way out.</summary>
    public virtual void Close()
    {
        if (!Up) return;
        Shown.To = 0;
        MouseFilter = MouseFilterEnum.Ignore;
        Closed?.Invoke();
    }

    public override void _GuiInput(InputEvent @event)
    {
        bool? down = @event switch { InputEventMouseButton { ButtonIndex: MouseButton.Left } mb => mb.Pressed, InputEventScreenTouch touch => touch.Pressed, _ => null };
        AcceptEvent();
        if (down == true) _pressed = true;
        else if (down == false && _pressed) { _pressed = false; if (ClosesBeside) Close(); }
    }

    public override void _Process(double delta)
    {
        if (!Visible) return;
        if (Shown.Step(delta, Up ? 24 : 30, Up ? .74f : 1)) Settle();
        if (!Up && Shown.At < .03f) Visible = false;
    }

    private void Settle()
    {
        Body.Position = new Vector2(0, Mathf.Round((1 - Shown.At) * 90));
        Body.Modulate = new Color(1, 1, 1, Mathf.Clamp(Shown.At * 1.3f, 0, 1));
        QueueRedraw();
    }

    public override void _Draw() => DrawRect(new Rect2(Vector2.Zero, Size), new Color(Ink.Black, Dark * Mathf.Clamp(Shown.At, 0, 1)));

    /// <summary>A key in the corner that puts it away.</summary>
    protected Key Cross()
    {
        var x = new Key { Cross = true, Tapped = Close };
        Body.AddChild(x);
        return x;
    }

    protected static void Put(Control c, float x, float y, float w, float h) => (c.Position, c.Size) = (new Vector2(x, y).Round(), new Vector2(w, h).Round());
}

/// <summary>A key with a word cut in it. The one that is meant most is the warm one.</summary>
internal sealed partial class Key : Button
{
    public string Word = "", Aside = "";
    public bool Warm, Cross, Quiet;
    /// <summary>Pressing it loses something.</summary>
    public bool Grave;

    protected override void Paint(Vector2 middle, float lift)
    {
        var all = new Rect2(Vector2.Zero, Size);
        this.Stretch(Ink.Frame(Down ? "slab_down" : Warm ? "slab_hot" : "slab"), all, 9, 9);
        float sink = Down ? Ink.Dot : 0;
        if (Cross)
        {
            // Two strokes, dot by dot, with their own shade under them.
            foreach (var (dy, c) in new[] { (6f, Ink.Black), (0f, Ink.Brass) })
                for (int i = -3; i <= 3; i++)
                    foreach (int s in new[] { -1, 1 }) DrawRect(new Rect2((middle + new Vector2(i * 6 - 3, i * s * 6 - 3 + dy + sink)).Snapped(new Vector2(3, 3)), new Vector2(9, 6)), c);
            return;
        }
        int size = Quiet || Ink.Width(Word, Ink.Big) > Size.X - 36 ? Ink.Plain : Ink.Big;
        if (Ink.Width(Word, size) > Size.X - 24) size = Ink.Small;
        var color = Grave ? new Color("ff9a7c") : Dim ? new Color(Ink.Dust, .5f) : Warm ? new Color("ffe0a0") : Ink.Bone;
        float line = middle.Y + size * .36f + sink;
        if (Aside == "") { this.Write(Word, new Vector2(middle.X, line), color, size, Ink.Side.Middle); return; }
        this.Write(Word, new Vector2(27, line), color, size);
        this.Write(Aside, new Vector2(Size.X - 27, line), Ink.Brass, size, Ink.Side.Right);
    }
}
