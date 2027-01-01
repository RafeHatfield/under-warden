using Godot;

namespace UnderWarden.Presentation.UI;

/// <summary>
/// Reusable button control that uses manual _GuiInput hit-testing instead
/// of Godot's Button class.
///
/// Background: Godot 4.6 with integer stretch scale mode causes Button hit areas
/// to be offset from their visual position on iOS CanvasLayer. This control works
/// around the bug by handling _GuiInput at the Control level and hit-testing against
/// GetRect(), which is always correct regardless of scale mode.
///
/// Usage:
///   var btn = new TouchButton
///   {
///       Text = "Explore",
///       FontSize = 22,
///       BackgroundColor = new Color(0.2f, 0.4f, 0.8f, 1f),
///       CornerRadius = 6,
///       CustomMinimumSize = new Vector2(120, 48),
///   };
///   btn.Pressed += () => DoSomething();
///   parent.AddChild(btn);
/// </summary>
public sealed partial class TouchButton : Control
{
    private static readonly Color DisabledColor = new(0.35f, 0.35f, 0.35f, 0.6f);
    private static readonly Color DisabledTextColor = new(0.55f, 0.55f, 0.55f, 1f);

    // StyleBoxFlat is used when CornerRadius > 0 so we get rounded corners.
    // Falls back to a plain ColorRect when radius is 0 (legacy callers unchanged).
    private Panel?     _panel;
    private StyleBoxFlat? _panelStyle;
    private ColorRect? _bg;
    private Label?     _label;

    private string _text = "";
    private int    _fontSize = 22;
    private Color  _backgroundColor = new(0.2f, 0.4f, 0.8f, 1f);
    private int    _cornerRadius = 0;
    private bool   _disabled;

    // C# event — not a Godot signal, so no Callable allocation or leak.
    public event Action? Pressed;

    // -------------------------------------------------------------------------
    // Properties — updating them after _Ready re-applies to the live nodes.
    // -------------------------------------------------------------------------

    public string Text
    {
        get => _text;
        set
        {
            _text = value;
            if (_label != null) _label.Text = value;
        }
    }

    public int FontSize
    {
        get => _fontSize;
        set
        {
            _fontSize = value;
            _label?.AddThemeFontSizeOverride("font_size", value);
        }
    }

    public Color BackgroundColor
    {
        get => _backgroundColor;
        set
        {
            _backgroundColor = value;
            ApplyColors();
        }
    }

    /// <summary>
    /// Corner radius in pixels. Set before adding to the scene tree (or before _Ready fires).
    /// When > 0, the background uses a StyleBoxFlat instead of a plain ColorRect so that
    /// rounded corners are rendered correctly. Default 0 preserves the legacy flat-rect look.
    /// </summary>
    public int CornerRadius
    {
        get => _cornerRadius;
        set
        {
            _cornerRadius = value;
            ApplyColors();
        }
    }

    public bool Disabled
    {
        get => _disabled;
        set
        {
            _disabled = value;
            ApplyColors();
        }
    }

    // -------------------------------------------------------------------------
    // Godot lifecycle
    // -------------------------------------------------------------------------

    public override void _Ready()
    {
        // Stop input here — don't let taps fall through to the game view.
        MouseFilter = MouseFilterEnum.Stop;

        BuildLayout();
    }

    private bool _down;

    /// <summary>
    /// Goes down with the finger and acts when the finger lifts inside it, so that sliding off takes a press back. It used to act on the way
    /// down: the screen it opened or closed was gone by the time the finger lifted, and that lift then landed on whatever was behind it. The
    /// first tap on New Game walked the hero a step.
    ///
    /// A touch comes twice, once as itself and once as the mouse that the engine makes up for it. Whichever is first counts.
    /// </summary>
    public override void _GuiInput(InputEvent @event)
    {
        if (_disabled) return;
        var (pressed, at) = @event switch
        {
            InputEventMouseButton { ButtonIndex: MouseButton.Left } mb => ((bool?)mb.Pressed, mb.Position),
            InputEventScreenTouch touch => (touch.Pressed, touch.Position),
            _ => (null, default),
        };
        if (pressed is not { } down) return;
        AcceptEvent();
        if (down == _down) return;
        _down = down;
        Modulate = down ? new Color(0.72f, 0.72f, 0.72f) : Colors.White;
        if (!down && new Rect2(Vector2.Zero, Size).HasPoint(at)) Pressed?.Invoke();
    }

    // -------------------------------------------------------------------------
    // Layout — all children get MouseFilter=Ignore so _GuiInput is received
    // by this node only.
    // -------------------------------------------------------------------------

    private void BuildLayout()
    {
        // When CornerRadius > 0 we use Panel + StyleBoxFlat for rounded corners.
        // When CornerRadius == 0 we keep the legacy plain ColorRect.
        if (_cornerRadius > 0)
        {
            _panelStyle = new StyleBoxFlat
            {
                BgColor                 = _backgroundColor,
                CornerRadiusTopLeft     = _cornerRadius,
                CornerRadiusTopRight    = _cornerRadius,
                CornerRadiusBottomLeft  = _cornerRadius,
                CornerRadiusBottomRight = _cornerRadius,
            };
            _panel = new Panel { MouseFilter = MouseFilterEnum.Ignore };
            _panel.AddThemeStyleboxOverride("panel", _panelStyle);
            _panel.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
            AddChild(_panel);
        }
        else
        {
            _bg = new ColorRect { MouseFilter = MouseFilterEnum.Ignore };
            _bg.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
            AddChild(_bg);
        }

        _label = new Label
        {
            Text                = _text,
            HorizontalAlignment = HorizontalAlignment.Center,
            VerticalAlignment   = VerticalAlignment.Center,
            MouseFilter         = MouseFilterEnum.Ignore,
        };
        _label.AddThemeFontSizeOverride("font_size", _fontSize);
        _label.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        AddChild(_label);

        ApplyColors();
    }

    private void ApplyColors()
    {
        if (_label == null) return;

        Color bgColor = _disabled ? DisabledColor : _backgroundColor;

        if (_panelStyle != null)
        {
            _panelStyle.BgColor = bgColor;
            // StyleBoxFlat is already applied as an override — Godot re-reads it automatically.
        }
        else if (_bg != null)
        {
            _bg.Color = bgColor;
        }

        if (_disabled)
            _label.AddThemeColorOverride("font_color", DisabledTextColor);
        else
            _label.RemoveThemeColorOverride("font_color");
    }
}
