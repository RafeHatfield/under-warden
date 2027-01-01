using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>The last few things that happened, as bare letters over the room. New ones push the old ones up. They take no taps.</summary>
internal sealed partial class Words : Control
{
    private sealed class Line { public string Text = ""; public Color Color; public float Age; public int Said; public Spring Up = new(0); }

    private readonly List<Line> _lines = new();
    private int _said;
    private string _last = "";
    /// <summary>How many lines, at most. A long message takes two of them and stays whole.</summary>
    public int Most { get; init; } = 4;
    public bool Centered { get; init; }
    public float Lasts { get; init; } = 3.2f;

    public Words() => MouseFilter = MouseFilterEnum.Ignore;

    public void Add(string text, Color color)
    {
        // Said again while it still stands there, it only stays longer: the rules sometimes say a thing twice, and so do fingers.
        if (_last == text && _lines.Count > 0 && _lines[^1].Age < Lasts)
        {
            foreach (var l in _lines) if (l.Said == _said) l.Age = Mathf.Min(l.Age, .1f);
            return;
        }
        _last = text; _said++;
        // Two lines of about the same length, and not one with a last word under it.
        float wide = Size.X; var pieces = Ink.Lines(text, wide);
        while (pieces.Count > 1 && wide > 120 && Ink.Lines(text, wide - 12) is var closer && closer.Count == pieces.Count) (pieces, wide) = (closer, wide - 12);
        foreach (var piece in pieces)
        {
            foreach (var l in _lines) l.Up.At -= 1;
            _lines.Add(new Line { Text = piece, Color = color, Said = _said, Up = new Spring(-.6f) { To = 0 } });
        }
        while (_lines.Count > Most && _lines[0].Said != _said) { int oldest = _lines[0].Said; _lines.RemoveAll(l => l.Said == oldest); }
        QueueRedraw();
    }

    public override void _Process(double delta)
    {
        if (_lines.Count == 0) return;
        foreach (var l in _lines) { l.Age += (float)delta; l.Up.To = 0; l.Up.Step(delta, 22, .8f); }
        _lines.RemoveAll(l => l.Age > Lasts + .6f);
        QueueRedraw();
    }

    public override void _Draw()
    {
        for (int i = 0; i < _lines.Count; i++)
        {
            var l = _lines[i];
            float y = Size.Y - 8 - 36 * (_lines.Count - 1 - i + l.Up.At), a = Mathf.Clamp((Lasts + .6f - l.Age) / .6f, 0, 1) * Mathf.Clamp(l.Age / .08f, 0, 1);
            if (l.Said != _said) a *= .72f;
            this.Write(l.Text, new Vector2(Centered ? Size.X / 2 : 0, y), new Color(l.Color, a), Ink.Plain, Centered ? Ink.Side.Middle : Ink.Side.Left);
        }
    }
}
