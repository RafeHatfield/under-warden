using Godot;
using UnderWarden.Logic.Persistence;

namespace UnderWarden.Presentation.Play;

/// <summary>A sheet with something to read on it that may be longer than the glass is high. A finger pushes it up and down.</summary>
internal abstract partial class Page : Sheet
{
    private readonly ScrollContainer _window = new() { HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled, VerticalScrollMode = ScrollContainer.ScrollMode.ShowNever, MouseFilter = MouseFilterEnum.Ignore };
    private readonly VBoxContainer _lines = new() { MouseFilter = MouseFilterEnum.Ignore, SizeFlagsHorizontal = SizeFlags.ExpandFill };
    private readonly Sketch _more = new();
    private int _toFoot;
    private float _at, _speed;
    private bool _held;
    /// <summary>What it is written on. The last lines sink into it while there is more below.</summary>
    protected abstract Color Ground { get; }

    protected Page()
    {
        _window.AddChild(_lines);
        Body.AddChild(_window);
        _more.Paint = PaintMore;
        Body.AddChild(_more);
    }

    protected Rect2 Window { get => _window.GetRect(); set => (_window.Position, _window.Size, _more.Position, _more.Size) = (value.Position, value.Size, value.Position, value.Size); }

    private void PaintMore(Sketch s)
    {
        var bar = _window.GetVScrollBar();
        if (bar.MaxValue - bar.Page - _window.ScrollVertical < 12) return;
        for (int i = 0; i < 8; i++) s.DrawRect(new Rect2(0, s.Size.Y - 96 + i * 12, s.Size.X, 12), new Color(Ground, (i + 1) / 8f));
        var at = new Vector2(s.Size.X / 2, s.Size.Y - 21).Snapped(new Vector2(3, 3));
        for (int i = -3; i <= 3; i++) s.DrawRect(new Rect2(at + new Vector2(i * 6 - 3, -Math.Abs(i) * 6), new Vector2(6, 9)), Ink.Brass.Darkened(.15f));
    }

    protected void Write(IEnumerable<string> marked, Color color, bool fromFoot = false, int apart = 9)
    {
        _lines.AddThemeConstantOverride("separation", apart);
        foreach (var old in _lines.GetChildren()) { _lines.RemoveChild(old); old.QueueFree(); }
        foreach (var line in marked)
        {
            var label = new RichTextLabel { BbcodeEnabled = true, FitContent = true, ScrollActive = false, AutowrapMode = TextServer.AutowrapMode.Word, SizeFlagsHorizontal = SizeFlags.ExpandFill, MouseFilter = MouseFilterEnum.Ignore };
            label.AddThemeFontOverride("normal_font", Ink.Sans);
            label.AddThemeFontOverride("bold_font", Ink.Bold);
            label.AddThemeFontOverride("italics_font", Ink.Sans);
            foreach (var size in new[] { "normal_font_size", "bold_font_size", "italics_font_size" }) label.AddThemeFontSizeOverride(size, Ink.Plain);
            label.AddThemeConstantOverride("line_separation", 3);
            label.AddThemeColorOverride("default_color", color);
            label.AppendText(line);
            _lines.AddChild(label);
        }
        (_at, _speed) = (0, 0);
        _window.ScrollVertical = 0;
        // Its length is known two frames from now.
        _toFoot = fromFoot ? 3 : 0;
    }

    /// <summary>The page goes with the finger, and on for a while when it lifts.</summary>
    public override void _GuiInput(InputEvent @event)
    {
        switch (@event)
        {
            case InputEventMouseButton { ButtonIndex: MouseButton.Left } mb: _held = mb.Pressed; if (mb.Pressed) _speed = 0; break;
            case InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.WheelUp or MouseButton.WheelDown } wheel: _speed = wheel.ButtonIndex == MouseButton.WheelUp ? -900 : 900; break;
            case InputEventMouseMotion drag when _held: _at -= drag.Relative.Y; _speed = Mathf.Lerp(_speed, -drag.Velocity.Y, .5f); break;
        }
        base._GuiInput(@event);
    }

    public override void _Process(double delta)
    {
        base._Process(delta);
        if (!Visible) return;
        var bar = _window.GetVScrollBar();
        float most = Mathf.Max(0, (float)(bar.MaxValue - bar.Page));
        if (_toFoot > 0) { _toFoot--; _at = most; }
        if (!_held) { _at += _speed * (float)delta; _speed *= Mathf.Exp(-4 * (float)delta); }
        _at = Mathf.Clamp(_at, 0, most);
        _window.ScrollVertical = Mathf.RoundToInt(_at);
        _more.QueueRedraw();
    }
}

/// <summary>What happened and what was said, the last of it at the foot.</summary>
internal sealed partial class Past : Page
{
    private readonly Key _cross;
    protected override Color Ground => new("262521");
    public Past() { _cross = Cross(); Dark = .9f; }

    public void Open(IReadOnlyList<string> lines)
    {
        Open();
        Write(lines.Count == 0 ? ["Nothing yet."] : lines.TakeLast(200), Ink.Bone, fromFoot: true);
    }

    protected override void Layout()
    {
        Put(_cross, W - 16 - 88, Top + 12, 88, 88);
        Window = new Rect2(39, Top + 130, W - 78, H - Bottom - Top - 130 - 36);
    }

    protected override void Paint(Sketch on)
    {
        on.Stretch(Ink.Frame("slab"), new Rect2(6, Top + 6, W - 12, H - Bottom - Top - 12), 9, 9);
        on.Stretch(Ink.Frame("slab_down"), Window.Grow(15), 9, 9);
        on.Write("What happened", new Vector2(36, Top + 72), Ink.Bone, Ink.Big);
    }
}

/// <summary>What there is to read on is drawn here: a sheet of paper, and what the office does to one before it sends it.</summary>
internal static class Paper
{
    public static readonly Color Sheet = new("d9c9a3"), Edge = new("a8946c"), Written = new("2a211a");
    private static readonly Color Wax = new("94302a");

    public static void Plain(Sketch on, Rect2 at)
    {
        on.DrawRect(new Rect2(at.Position + new Vector2(9, 12), at.Size), new Color(0, 0, 0, .5f));
        on.DrawRect(at, Edge);
        on.DrawRect(at.Grow(-3), Sheet);
    }

    /// <summary>With the fold across it, unless it is too short to need one, and the office's wax.</summary>
    public static void Letter(Sketch on, Rect2 at, bool folded = true)
    {
        Plain(on, at);
        if (folded)
        {
            float fold = Mathf.Round(at.GetCenter().Y / 3) * 3;
            on.DrawRect(new Rect2(at.Position.X + 3, fold, at.Size.X - 6, 3), new Color(Edge, .5f));
            on.DrawRect(new Rect2(at.Position.X + 3, fold + 3, at.Size.X - 6, 3), new Color(1, 1, 1, .12f));
        }
        var wax = new Vector2(at.End.X - 66, at.Position.Y + 57);
        for (int y = -9; y <= 9; y++) { float half = Mathf.Round(Mathf.Sqrt(90 - y * y)); on.DrawRect(new Rect2(wax + new Vector2(-half, y) * 3, new Vector2(half * 6, 3)), y < -5 ? Wax.Lightened(.18f) : y > 5 ? Wax.Darkened(.3f) : Wax); }
        on.Write("U", wax + new Vector2(0, 12), Wax.Darkened(.45f), Ink.Big, Ink.Side.Middle, edge: false);
    }

    /// <summary>A letter's words as they go on the page: **so** is meant strongly.</summary>
    public static IEnumerable<string> Rows(string letter) => System.Text.RegularExpressions.Regex.Replace(letter, @"\*\*(.+?)\*\*", "[b]$1[/b]").Split('\n');
}

/// <summary>The Under-Warden's letters as they come in, one at a time, on the office's own paper. Put away, each goes into the diary.</summary>
internal sealed partial class Letters : Page
{
    protected override Color Ground => Paper.Sheet;
    private readonly Key _away = new() { Warm = true };
    private PersistentRunState? _state;
    private IPersistencePathProvider? _where;
    private int _all, _read;
    private List<string> _subject = new();
    private Rect2 _sheet;

    /// <summary>All of them have been read.</summary>
    public Action? Done;

    public Letters()
    {
        Dark = 1;
        _away.Tapped = PutAway;
        Body.AddChild(_away);
    }

    public void Open(PersistentRunState state, IPersistencePathProvider where)
    {
        (_state, _where, _all, _read) = (state, where, state.UnderWarden.PendingMemos.Count, 0);
        if (_all == 0) { Done?.Invoke(); return; }
        Open();
        Next();
    }

    private void Next()
    {
        var letter = _state!.UnderWarden.PendingMemos[0];
        _read++;
        _subject = Ink.Lines(letter.Subject, W - 60 - 84 - 110, Ink.Plain);
        (_away.Word, _away.Aside) = (_read < _all ? "Next letter" : "Put it away", _all > 1 ? $"{_read} of {_all}" : "");
        _away.QueueRedraw();
        Place();
        Write(Paper.Rows(letter.Body), Paper.Written);
    }

    private void PutAway()
    {
        if (_state == null || !Up) return;
        _state.UnderWarden.Keep(_state.UnderWarden.PendingMemos[0]);
        _state.MarkDirty();
        _state.Flush(_where!, GD.PrintErr);
        if (_state.UnderWarden.PendingMemos.Count > 0) { Shown.Speed = -5; Next(); return; }
        Close();
        Done?.Invoke();
    }

    protected override void Layout()
    {
        _sheet = new Rect2(30, Top + 36, W - 60, H - Bottom - Top - 36 - 160);
        float head = 75 + Math.Max(2, _subject.Count) * 33;
        Window = new Rect2(_sheet.Position + new Vector2(42, head), _sheet.Size - new Vector2(84, head + 36));
        Put(_away, 48, H - Bottom - 128, W - 96, 104);
    }

    protected override void Paint(Sketch on)
    {
        Paper.Letter(on, _sheet);
        for (int i = 0; i < _subject.Count; i++) on.Write(_subject[i], _sheet.Position + new Vector2(42, 60 + i * 33), Paper.Written, Ink.Plain, edge: false);
        if (_subject.Count > 0) on.DrawRect(new Rect2(Window.Position - new Vector2(0, 21), new Vector2(Window.Size.X, 3)), new Color(Paper.Edge, .8f));
    }
}

/// <summary>
/// How it ended. The room stays to be seen, with whoever lies in it. What is said over the body stands above it, the numbers below, and under those
/// what is said on coming home.
/// </summary>
internal sealed partial class Ending : Sheet
{
    private readonly Key _again = new() { Word = "Go again", Warm = true };
    private Speech _over = null!, _home = null!;
    private string _title = "";
    private Color _color;
    private (string Word, string Value)[] _sums = [];
    private Rect2 _slab;
    private string? _saidHome;
    public Action? Again;
    public Func<Sprite2D?> Sasha { get; init; } = () => null;
    /// <summary>Sasha where they fell, or nothing. The lamp beside them is still burning, so the dark leaves a round of light there.</summary>
    public Func<Sprite2D?> Fallen { get; init; } = () => null;
    private const float Lit = 330;
    private static readonly GradientTexture2D Lamp = new()
    {
        Width = 220, Height = 220, Fill = GradientTexture2D.FillEnum.Radial, FillFrom = new Vector2(.5f, .5f), FillTo = new Vector2(1, .5f),
        Gradient = new Gradient { Offsets = [0, .3f, 1], Colors = [new Color(Ink.Black, 0), new Color(Ink.Black, .12f), Ink.Black] },
    };

    public override void _Draw()
    {
        if (Fallen() is not { } body || !IsInstanceValid(body)) { base._Draw(); return; }
        var dark = new Color(Ink.Black, Dark * Mathf.Clamp(Shown.At, 0, 1));
        var hole = new Rect2((body.GetGlobalTransformWithCanvas().Origin - new Vector2(Lit, Lit)).Round(), new Vector2(Lit, Lit) * 2);
        DrawRect(new Rect2(0, 0, W, hole.Position.Y), dark);
        DrawRect(new Rect2(0, hole.End.Y, W, H - hole.End.Y), dark);
        DrawRect(new Rect2(0, hole.Position.Y, hole.Position.X, hole.Size.Y), dark);
        DrawRect(new Rect2(hole.End.X, hole.Position.Y, W - hole.End.X, hole.Size.Y), dark);
        DrawTextureRect(Lamp, hole, false, new Color(1, 1, 1, dark.A));
    }

    public Ending()
    {
        Dark = .55f;
        _again.Tapped = () => { Close(); Again?.Invoke(); };
        Body.AddChild(_again);
    }

    public override void _Ready()
    {
        Speech Line(Func<Vector2> at) { var s = new Speech { Sasha = Sasha, Place = at, Stays = true }; Body.AddChild(s); return s; }
        _over = Line(() => new Vector2(24, Top + 160));
        _home = Line(() => new Vector2(_slab.Position.X + 24, _slab.Position.Y + 150));
    }

    /// <summary>`over` is said over the body, `home` when Sasha is back. Either may be nothing. Written as the voice lines are: one row is one turn.</summary>
    public void Show(bool won, int floor, (string, string)[] sums, string? over = null, string? home = null)
    {
        (_title, _color) = won ? ("Out, and alive", Ink.Brass) : ($"Fallen on floor {floor}", new Color("ff9a7c"));
        (_sums, _saidHome) = (sums, home);
        Open();
        if (over != null) _over.Talk(Said.Read(over));
        if (home != null) _home.Talk(Said.Read(home));
    }

    protected override void Layout()
    {
        _over.Widest = _home.Widest = W - 96;
        float home = _saidHome == null ? 0 : 24 + Said.Read(_saidHome).Sum(s => _home.HighOf(s) + 6), high = 150 + home + 128;
        _slab = new Rect2(24, H - Bottom - 24 - high, W - 48, high);
        Put(_again, _slab.Position.X + 24, _slab.End.Y - 24 - 104, _slab.Size.X - 48, 104);
    }

    protected override void Paint(Sketch on)
    {
        int size = Ink.Width(_title, Ink.Title) > W - 60 ? Ink.Big : Ink.Title;
        on.Write(_title, new Vector2(W / 2, Top + 110), _color, size, Ink.Side.Middle);
        on.Stretch(Ink.Frame("slab"), _slab, 9, 9);
        float each = _slab.Size.X / Mathf.Max(1, _sums.Length);
        for (int i = 0; i < _sums.Length; i++)
        {
            var at = _slab.Position + new Vector2((i + .5f) * each, 66);
            on.Write(_sums[i].Value, at, Ink.Bone, Ink.Big, Ink.Side.Middle);
            on.Write(_sums[i].Word, at + new Vector2(0, 39), Ink.Dust, Ink.Plain, Ink.Side.Middle);
        }
    }
}
