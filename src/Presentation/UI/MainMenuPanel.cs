using Godot;

namespace UnderWarden.Presentation.UI;

/// <summary>
/// Full-screen main menu shown at game startup and after game-over.
///
/// Signals are Godot signals so they integrate naturally with the scene tree.
/// "Testing Mode" button is only visible in debug builds — zero cost in release.
/// </summary>
public sealed partial class MainMenuPanel : Control
{
    [Signal] public delegate void ContinueRequestedEventHandler();
    [Signal] public delegate void NewGameRequestedEventHandler();
    [Signal] public delegate void ExploreModeRequestedEventHandler();
    [Signal] public delegate void TestingModeRequestedEventHandler();
    [Signal] public delegate void OptionsRequestedEventHandler();

    /// <summary>There is a run behind this menu. Then it can be gone back to, and a new game asks before it throws that one away.</summary>
    public bool RunUnderWay { get; init; }

    /// <summary>Main screens to try against each other, or null when there is nothing to choose. Picking one in the middle of a run goes straight back to it.</summary>
    public IReadOnlyList<(string Key, string Name)>? Screens { get; init; }
    public string Screen { get; init; } = "";
    public event Action<string>? ScreenPicked;

    private void OfferScreens(Container under)
    {
        if (Screens == null) return;
        var label = new Label { Text = "Main screen", HorizontalAlignment = HorizontalAlignment.Center, MouseFilter = MouseFilterEnum.Ignore };
        label.AddThemeFontSizeOverride("font_size", 27);
        label.AddThemeColorOverride("font_color", new Color("c89b4a"));
        under.AddChild(label);
        var row = new HBoxContainer { MouseFilter = MouseFilterEnum.Ignore, Alignment = BoxContainer.AlignmentMode.Center };
        row.AddThemeConstantOverride("separation", 12);
        under.AddChild(row);
        var all = new List<TouchButton>();
        void Mark(string on) { for (int i = 0; i < all.Count; i++) { all[i].BackgroundColor = Screens[i].Key == on ? new Color(.55f, .38f, .14f, .95f) : new Color(.22f, .21f, .2f, .95f); all[i].QueueRedraw(); } }
        foreach (var (key, name) in Screens)
        {
            var b = new TouchButton { Text = name, FontSize = 24, CustomMinimumSize = new Vector2(224, 96) };
            b.Pressed += () => { Mark(key); ScreenPicked?.Invoke(key); };
            all.Add(b);
            row.AddChild(b);
        }
        Mark(Screen);
        under.AddChild(new Control { CustomMinimumSize = new Vector2(0, 16), MouseFilter = MouseFilterEnum.Ignore });
    }

    public override void _Ready()
    {
        BuildLayout();
    }

    private void BuildLayout()
    {
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        // Consume all input — nothing behind the menu should receive taps.
        MouseFilter = MouseFilterEnum.Stop;

        // Semi-transparent dark backdrop
        var bg = new ColorRect
        {
            Color       = new Color(0f, 0f, 0f, 0.82f),
            MouseFilter = MouseFilterEnum.Ignore,
        };
        bg.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        AddChild(bg);

        // Centered content container
        var vbox = new VBoxContainer { MouseFilter = MouseFilterEnum.Ignore };
        vbox.SetAnchorsAndOffsetsPreset(LayoutPreset.Center);
        vbox.GrowHorizontal    = GrowDirection.Both;
        vbox.GrowVertical      = GrowDirection.Both;
        vbox.CustomMinimumSize = new Vector2(320, 0);
        vbox.AddThemeConstantOverride("separation", 16);
        AddChild(vbox);

        // Game title
        var titleLabel = new Label
        {
            Text                = "The Under-Warden",
            HorizontalAlignment = HorizontalAlignment.Center,
            MouseFilter         = MouseFilterEnum.Ignore,
        };
        titleLabel.AddThemeFontSizeOverride("font_size", 48);
        vbox.AddChild(titleLabel);

        // Subtitle
        var subtitleLabel = new Label
        {
            Text                = "A Roguelike",
            HorizontalAlignment = HorizontalAlignment.Center,
            MouseFilter         = MouseFilterEnum.Ignore,
        };
        subtitleLabel.AddThemeFontSizeOverride("font_size", 20);
        subtitleLabel.AddThemeColorOverride("font_color", new Color(0.7f, 0.7f, 0.7f, 1f));
        vbox.AddChild(subtitleLabel);

        // Spacer between subtitle and buttons
        var spacer = new Control { CustomMinimumSize = new Vector2(0, 32), MouseFilter = MouseFilterEnum.Ignore };
        vbox.AddChild(spacer);

        if (RunUnderWay)
        {
            var continueBtn = new TouchButton
            {
                Text              = "Continue",
                FontSize          = 27,
                BackgroundColor   = new Color(0.15f, 0.45f, 0.15f, 0.95f),
                CustomMinimumSize = new Vector2(320, 88),
            };
            continueBtn.Pressed += () => EmitSignal(SignalName.ContinueRequested);
            vbox.AddChild(continueBtn);
        }

        OfferScreens(vbox);

        // New Game button
        var newGameBtn = new TouchButton
        {
            Text              = "New Game",
            FontSize          = 24,
            BackgroundColor   = new Color(0.15f, 0.45f, 0.15f, 0.95f),
            CustomMinimumSize = new Vector2(280, 64),
        };
        bool sure = !RunUnderWay;
        newGameBtn.Pressed += () =>
        {
            if (sure) { EmitSignal(SignalName.NewGameRequested); return; }
            sure = true;
            newGameBtn.Text = "End this run?";
        };
        vbox.AddChild(newGameBtn);

        // Debug-only buttons
        if (OS.IsDebugBuild())
        {
            var exploreBtn = new TouchButton
            {
                Text              = "Explore Mode",
                FontSize          = 24,
                BackgroundColor   = new Color(0.15f, 0.35f, 0.45f, 0.95f),
                CustomMinimumSize = new Vector2(280, 64),
            };
            exploreBtn.Pressed += () => EmitSignal(SignalName.ExploreModeRequested);
            vbox.AddChild(exploreBtn);

            var testingBtn = new TouchButton
            {
                Text              = "Testing Mode",
                FontSize          = 24,
                BackgroundColor   = new Color(0.3f, 0.25f, 0.5f, 0.95f),
                CustomMinimumSize = new Vector2(280, 64),
            };
            testingBtn.Pressed += () => EmitSignal(SignalName.TestingModeRequested);
            vbox.AddChild(testingBtn);
        }

        // Options button
        var optionsBtn = new TouchButton
        {
            Text              = "Options",
            FontSize          = 24,
            BackgroundColor   = new Color(0.25f, 0.25f, 0.35f, 0.95f),
            CustomMinimumSize = new Vector2(280, 64),
        };
        optionsBtn.Pressed += () => EmitSignal(SignalName.OptionsRequested);
        vbox.AddChild(optionsBtn);
        // The row of main screens is wider than they are.
        foreach (var b in vbox.GetChildren().OfType<TouchButton>()) b.SizeFlagsHorizontal = SizeFlags.ShrinkCenter;
    }
}
