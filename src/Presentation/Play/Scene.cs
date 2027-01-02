using Godot;
using UnderWarden.Logic.Story;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// A scene of the story on the whole of the glass, one screen of words at a time. The words come in by themselves and a tap goes on. A tap while
/// they are still coming brings the rest at once, so nobody misses a line by being quick.
///
/// The Lady speaks in large letters with nothing round them. Sasha and the wand speak as they do in play, from their own sides, so that the player
/// has met them by the time they stand in a room. Sasha is never shown here, not even the face beside the words.
/// </summary>
internal sealed partial class Scene : Sheet
{
    /// <summary>What it looks like there. Until there is one, it is dark and the words stand in the middle.</summary>
    public Texture2D? Picture { get; init; }
    /// <summary>What a letter says, by its key, for a scene that has one.</summary>
    public Func<string, string?> Letter { get; init; } = _ => null;
    /// <summary>The last screen has been tapped away. It stays up and dark: whoever put it there takes it down.</summary>
    public Action? Done;

    private sealed record Line(StoryTurn Turn, List<string> Rows, Rect2 At, float From, float Until);

    private static readonly Color Pale = new("dfe4f2"), PaleName = new("8f98b4");
    private const float Pause = .55f, LadySpeed = 34, Speed = 60, Gap = 30, NameHigh = 34;

    private IReadOnlyList<IReadOnlyList<StoryTurn>> _screens = [];
    private readonly List<Line> _lines = new();
    private int _screen;
    private float _age, _sinceWhole;
    private bool _held, _over;

    public Scene() => Dark = 1;

    public void Play(StoryScene scene)
    {
        (_screens, _screen, _age, _sinceWhole, _over) = (scene.Screens, 0, 0, 0, false);
        Open();
    }

    private bool Whole => _lines.Count == 0 || _age >= _lines[^1].Until;

    private void Tapped()
    {
        if (_over) return;
        if (!Whole) { _age = _lines[^1].Until; Body.QueueRedraw(); return; }
        if (_screen + 1 >= _screens.Count) { _over = true; Done?.Invoke(); return; }
        (_screen, _age, _sinceWhole) = (_screen + 1, 0, 0);
        Place();
    }

    public override void _GuiInput(InputEvent @event)
    {
        // A finger comes twice, as itself and as the mouse the engine makes up for it. Whichever lifts first counts.
        bool? down = @event switch { InputEventMouseButton { ButtonIndex: MouseButton.Left } mb => mb.Pressed, InputEventScreenTouch touch => touch.Pressed, _ => null };
        AcceptEvent();
        if (down == true) _held = true;
        else if (down == false && _held) { _held = false; Tapped(); }
    }

    public override void _Process(double delta)
    {
        base._Process(delta);
        if (!Visible || !Up) return;
        // A step after a long frame is a step like any other, or the first words would be there before anybody looks.
        float step = Mathf.Min((float)delta, 1 / 30f);
        _age += step;
        if (Whole) _sinceWhole += step;
        Body.QueueRedraw();
    }

    protected override void Layout()
    {
        _lines.Clear();
        if (_screen >= _screens.Count) return;
        float wide = Mathf.Min(W - 96, 660), left = (W - wide) / 2, y = 0, from = _screen == 0 ? .5f : .15f;
        foreach (var turn in _screens[_screen])
        {
            if (turn.By == StorySpeaker.Letter)
            {
                // Paper, as wide as a letter is anywhere else, with room above the words for the wax.
                var written = Paper.Rows(Letter(turn.Words)?.Trim() ?? "").SelectMany(r => r == "" ? [""] : Ink.Lines(r, W - 60 - 84, Ink.Plain, Ink.Sans)).ToList();
                float tall = 120 + written.Count * 36 + 30;
                _lines.Add(new Line(turn, written, new Rect2(30, y, W - 60, tall), from, from + .8f));
                (y, from) = (y + tall + Gap, from + .8f + Pause);
                continue;
            }
            bool lady = turn.By == StorySpeaker.Lady;
            var (size, font, row) = lady ? (Ink.Big, Ink.Sans, 50f) : (Ink.Plain, Ink.Sans, 36f);
            var rows = Ink.Lines(turn.Words, lady ? wide : wide * .82f - (turn.By == StorySpeaker.Wand ? 102 : 42), size, font);
            float high = rows.Count * row + (lady ? 0 : 30);
            float across = lady ? wide : rows.Max(r => Ink.Width(r, size, font)) + (turn.By == StorySpeaker.Wand ? 102 : 42);
            float x = turn.By == StorySpeaker.Sasha ? left + wide - across : left;
            float until = from + turn.Words.Length / (lady ? LadySpeed : Speed);
            _lines.Add(new Line(turn, rows, new Rect2(x, y + NameHigh, across, high), from, until));
            (y, from) = (y + NameHigh + high + Gap, until + Pause);
        }
        // Under the picture, or in the middle of the dark.
        float all = y - Gap, top = Picture == null ? Top + (H - Top - Bottom - all) * .44f : Mathf.Max(Foot + 36, Top + (H - Top - Bottom) * .6f);
        for (int i = 0; i < _lines.Count; i++) _lines[i] = _lines[i] with { At = new Rect2((_lines[i].At.Position + new Vector2(0, top)).Round(), _lines[i].At.Size) };
    }

    /// <summary>Where the picture ends.</summary>
    private float Foot => Picture == null ? Top : Picture.GetHeight() * Mathf.Max(1, Mathf.Floor(W / Picture.GetWidth()));

    protected override void Paint(Sketch on)
    {
        if (Picture != null)
        {
            var size = new Vector2(Picture.GetWidth(), Picture.GetHeight()) * Mathf.Max(1, Mathf.Floor(W / Picture.GetWidth()));
            on.DrawTextureRect(Picture, new Rect2(new Vector2((W - size.X) / 2, 0).Round(), size), false);
        }
        foreach (var l in _lines)
        {
            if (_age < l.From) break;
            float a = Mathf.Clamp((_age - l.From) / .25f, 0, 1);
            int shown = _age >= l.Until ? int.MaxValue : (int)((_age - l.From) * (l.Turn.By == StorySpeaker.Lady ? LadySpeed : Speed));
            switch (l.Turn.By)
            {
                case StorySpeaker.Lady:
                    on.Write("The Lady", l.At.Position - new Vector2(0, 12), new Color(PaleName, a), Ink.Plain, edge: false);
                    Words(on, l, l.At.Position + new Vector2(0, 38), 50, new Color(Pale, a), Ink.Big, shown);
                    break;
                case StorySpeaker.Sasha:
                    on.Write("Sasha", new Vector2(l.At.End.X - 6, l.At.Position.Y - 9), new Color(Ink.Brass, a), Ink.Plain, Ink.Side.Right, edge: false);
                    on.Stretch(Ink.Frame("speech_sasha"), l.At, 5, 5, tint: new Color(1, 1, 1, a));
                    Words(on, l, l.At.Position + new Vector2(21, 41), 36, new Color(Ink.Bone, a), Ink.Plain, shown);
                    break;
                case StorySpeaker.Letter:
                    // It slides in under the door, and is all there at once.
                    var sheet = l.At with { Position = l.At.Position + new Vector2(0, Mathf.Round((1 - a) * 12) * 3) };
                    Paper.Letter(on, sheet, folded: false);
                    Words(on, l, sheet.Position + new Vector2(42, 132), 36, Paper.Written, Ink.Plain, int.MaxValue);
                    break;
                default:
                    on.Write("Hollowmark", l.At.Position + new Vector2(6, -9), new Color(Ink.Holl, a), Ink.Plain, edge: false);
                    on.Stretch(Ink.Frame("speech"), l.At, 5, 5, tint: new Color(1, 1, 1, a));
                    on.Thing(Ink.Picture("res://src/Presentation/assets/cast/items/hollowmark.png"), l.At.Position + new Vector2(42, l.At.Size.Y / 2), 2, new Color(1, 1, 1, a));
                    Words(on, l, l.At.Position + new Vector2(80, 41), 36, new Color(Ink.Holl.Lerp(Colors.White, .3f), a), Ink.Plain, shown);
                    break;
            }
        }
        if (_sinceWhole > .5f) PaintOn(on);
    }

    private static void Words(Sketch on, Line l, Vector2 at, float row, Color color, int size, int shown)
    {
        foreach (var r in l.Rows)
        {
            if (shown <= 0) return;
            on.Write(shown < r.Length ? r[..shown] : r, at, color, size, font: Ink.Sans, edge: false);
            shown -= r.Length + 1;      // and the space it was cut at
            at.Y += row;
        }
    }

    /// <summary>There is more, and a tap brings it: the mark that a long page has, breathing at the foot.</summary>
    private void PaintOn(Sketch on)
    {
        float t = _sinceWhole - .5f, a = Mathf.Min(1, t * 2) * (.55f + .35f * Mathf.Cos(t * 3));
        var at = new Vector2(W / 2, H - Bottom - 90).Snapped(new Vector2(3, 3));
        for (int i = -3; i <= 3; i++) on.DrawRect(new Rect2(at + new Vector2(i * 6 - 3, -Math.Abs(i) * 6), new Vector2(6, 9)), new Color(Ink.Brass, a));
    }
}
