using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>The last few things that happened, as bare letters over the room. New ones push the old ones up. They take no taps.</summary>
internal sealed partial class Words : Control
{
    private sealed class Line { public string Text = ""; public Color Color; public float Age; public Spring Up = new(0); }

    private readonly List<Line> _lines = new();
    public int Most { get; init; } = 3;
    public bool Centered { get; init; }
    public float Lasts { get; init; } = 3.2f;

    public Words() => MouseFilter = MouseFilterEnum.Ignore;

    public void Add(string text, Color color)
    {
        // The rules sometimes say the same thing twice.
        if (_lines.Count > 0 && _lines[^1].Text == text && _lines[^1].Age < .5f) return;
        foreach (var piece in Ink.Lines(text, Size.X))
        {
            foreach (var l in _lines) l.Up.At -= 1;
            _lines.Add(new Line { Text = piece, Color = color, Up = new Spring(-.6f) { To = 0 } });
        }
        while (_lines.Count > Most) _lines.RemoveAt(0);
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
            if (i < _lines.Count - 1) a *= .72f;
            this.Write(l.Text, new Vector2(Centered ? Size.X / 2 : 0, y), new Color(l.Color, a), Ink.Plain, Centered ? Ink.Side.Middle : Ink.Side.Left);
        }
    }
}
