using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>Who is speaking: the wand or Sasha.</summary>
public enum Voice { Hollowmark, Sasha }

/// <summary>One thing said. A laugh is the wand's: it rattles, and what words there are is the noise it makes.</summary>
public readonly record struct Said(Voice By, string Words, bool Laugh = false)
{
    /// <summary>As the voice lines are written: one row is one turn, "- " is Sasha, "~ " is the laugh, and anything else is hers.</summary>
    public static Said[] Read(string line) => line.Split('\n', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
        .Select(row => row.StartsWith("- ") ? new Said(Voice.Sasha, row[2..]) : row.StartsWith("~ ") ? new Said(Voice.Hollowmark, row[2..], true) : new Said(Voice.Hollowmark, row)).ToArray();
}

/// <summary>
/// What is said between the two of them. Hers comes from the left in violet with the wand beside it, Sasha's from the right in brass with Sasha's face, so
/// that nobody has to read a name to know who it is. In an exchange the line before stays up, dimmed, while it is answered.
///
/// A line takes no taps. It stays until it has been up long enough to read AND Sasha does something again, so nobody misses one and nobody has to tap
/// one away. The next exchange waits its turn.
/// </summary>
internal sealed partial class Speech : Control
{
    /// <summary>What was said last stays up for good.</summary>
    public bool Stays { get; init; }
    /// <summary>Its top left, asked every frame.</summary>
    public Func<Vector2> Place { get; init; } = () => Vector2.Zero;
    public Func<Sprite2D?> Sasha { get; init; } = () => null;
    public float Widest { get; set; } = 480;
    /// <summary>Its other place, by its lower edge, for when somebody stands under the first.</summary>
    public Func<float>? Below { get; init; }
    /// <summary>How many people a part of the glass has on it. It goes where it hides the fewest.</summary>
    public Func<Rect2, int> Hides { get; init; } = _ => 0;

    private sealed class Line
    {
        public Said Said; public List<string> Rows = new(); public Vector2 Size; public float Age, Read; public Spring Open = new(0) { To = 1 }, Y = new(float.NaN);
    }

    /// <summary>She laughs, now.</summary>
    public Action? Laughs;
    /// <summary>Something lies over the room. They hold their tongues.</summary>
    public bool Waits;

    private readonly Queue<Said[]> _later = new();
    private readonly Queue<Said> _next = new();
    private readonly List<Line> _up = new();
    private bool _below;
    private float _t;

    public Speech() { MouseFilter = MouseFilterEnum.Ignore; SetAnchorsPreset(LayoutPreset.FullRect); }

    private Said[]? _tale;
    private Action? _told;
    /// <summary>A piece of the story is waiting to be said or being said. Nobody talks over it.</summary>
    public bool Tells => _told != null;

    /// <summary>A piece of the story. What is up goes, what waited is dropped, and `told` hears when the last of it has been up long enough to read.</summary>
    public void Tell(Said[] lines, Action told)
    {
        _later.Clear();
        Hush();
        (_tale, _told) = (lines, told);
    }

    public void Talk(params Said[] lines)
    {
        if (lines.Length == 0 || Tells) return;
        if (_later.Count >= 2) _later.Dequeue();
        _later.Enqueue(lines);
    }

    /// <summary>Sasha did something. If all of it has been read by now, it goes.</summary>
    public void SashaActs() { if (_next.Count == 0 && _up.Count > 0 && _up[^1].Age > _up[^1].Read) Close(); }

    public void Hush() { _next.Clear(); Close(); }

    /// <summary>How much of it is up, 0 to 1.</summary>
    public float Shown => _up.Count == 0 ? 0 : Mathf.Clamp(_up.Max(l => l.Open.At), 0, 1);

    private void Close() { foreach (var l in _up) l.Open.To = 0; }

    /// <summary>How tall a line of theirs is with its frame.</summary>
    public float HighOf(Said said) => Mathf.Max(1, Ink.Lines(said.Words, Widest - 110, Ink.Plain, Ink.Sans).Count) * 36 + 30;

    private void Raise(Said said)
    {
        var rows = Ink.Lines(said.Words, Widest - 110, Ink.Plain, Ink.Sans);
        float wide = rows.Count == 0 ? 12 : rows.Max(r => Ink.Width(r, Ink.Plain, Ink.Sans));
        var size = new Vector2(wide + 102, Mathf.Max(1, rows.Count) * 36 + 30);
        // Once, before the first of them speaks. It doesn't wander about while it is read.
        if (_up.Count == 0 && Below != null)
        {
            var room = new Vector2(Widest, _next.Count > 0 ? size.Y + 100 : size.Y);
            _below = Hides(new Rect2(Place(), room)) > Hides(new Rect2(new Vector2(Place().X, Below() - room.Y), room));
        }
        _up.Add(new Line { Said = said, Rows = rows, Size = size, Read = said.Laugh ? 1.5f : .9f + said.Words.Length * .042f });
        if (said.Laugh) Laughs?.Invoke();
        if (!Stays) foreach (var old in _up.SkipLast(2)) old.Open.To = 0;
    }

    public override void _Process(double delta)
    {
        _t += (float)delta;
        if (!Waits && _up.Count == 0 && _next.Count == 0 && _later.TryDequeue(out var talk)) foreach (var s in talk) _next.Enqueue(s);
        if (_tale != null && !Waits && _up.Count == 0) { foreach (var s in _tale) _next.Enqueue(s); _tale = null; }
        if (_told != null && _tale == null && _next.Count == 0 && _up.Count > 0 && _up[^1].Age > _up[^1].Read) { var told = _told; _told = null; told(); }
        if (_next.Count > 0 && (_up.Count == 0 || (_up[^1].Open.To > .5f && _up[^1].Age > _up[^1].Read))) Raise(_next.Dequeue());
        // Somebody waits to speak, or Sasha has stood there for a long while.
        if (!Stays && _up.Count > 0 && _next.Count == 0 && _up[^1].Age > _up[^1].Read + (_later.Count > 0 ? .4f : 12)) Close();
        foreach (var l in _up) { l.Age += (float)delta; l.Open.Step(delta, 24, l.Open.To > .5f ? .72f : 1); if (!float.IsNaN(l.Y.At)) l.Y.Step(delta, 22, .85f); }
        if (_up.RemoveAll(l => l.Open.To < .5f && l.Open.At < .04f) > 0 || _up.Count > 0) QueueRedraw();
    }

    public override void _Draw()
    {
        if (_up.Count == 0) return;
        const float gap = 6;
        float high = _up.Sum(l => l.Size.Y + gap) - gap, left = Place().X;
        // Counted from the end that stays put, or the whole of it would jump when a line goes.
        float top = _below ? Below!() : Place().Y, y = _below ? -high : 0;
        foreach (var l in _up)
        {
            l.Y.To = y;
            if (float.IsNaN(l.Y.At)) l.Y.At = y + 24;
            bool sasha = l.Said.By == Voice.Sasha;
            Paint(l, new Vector2(sasha ? left + Widest - l.Size.X : left, top + l.Y.At).Round(), sasha, last: l == _up[^1]);
            y += l.Size.Y + gap;
        }
    }

    private void Paint(Line l, Vector2 at, bool sasha, bool last)
    {
        float s = l.Open.At, a = Mathf.Clamp(s, 0, 1) * (last ? 1 : .62f);
        var grow = at + new Vector2(sasha ? l.Size.X - 40 : 40, l.Size.Y);
        DrawSetTransform(grow - grow * s, 0, new Vector2(s, s));
        this.Stretch(Ink.Frame(sasha ? "speech_sasha" : "speech"), new Rect2(at, l.Size), 5, 5, tint: new Color(1, 1, 1, a));
        var face = at + new Vector2(sasha ? l.Size.X - 42 : 42, l.Size.Y / 2);
        if (sasha) Face(face, a);
        else Wand(face, a, l.Said.Laugh ? l.Age : -1);
        int shown = (int)(l.Age * 70);       // the words run in, faster than they are read
        var color = new Color(l.Said.Laugh ? Ink.Brass : sasha ? Ink.Bone : Ink.Holl.Lerp(Colors.White, .3f), a);
        var line = at + new Vector2(sasha ? 21 : 80, 41);
        foreach (var row in l.Rows)
        {
            if (shown <= 0) break;
            this.Write(shown < row.Length ? row[..shown] : row, line, color, Ink.Plain, font: Ink.Sans, edge: false);
            shown -= row.Length;
            line.Y += 36;
        }
        DrawSetTransform(Vector2.Zero);
    }

    private void Wand(Vector2 at, float a, float laughing)
    {
        var picture = Ink.Picture("res://src/Presentation/assets/cast/items/hollowmark.png");
        if (laughing < 0) { this.Thing(picture, at, 2, new Color(1, 1, 1, a)); return; }
        // She has no mouth to laugh with. She rattles, and brass sparks jump off her head.
        float shake = Mathf.Max(0, 1 - laughing / 1.3f) * Mathf.Abs(Mathf.Sin(laughing * 7));
        at += new Vector2(Mathf.Round(Mathf.Sin(laughing * 62) * 2 * shake) * 3, -Mathf.Round(3 * shake) * 3);
        this.Thing(picture, at, 2, new Color(1, 1, 1, a));
        for (int i = 0; i < 7; i++)
        {
            float t = (laughing * 1.9f + i * .27f) % 1f;
            if (laughing > 1.6f && t < .3f) continue;
            var spark = at + new Vector2(16, -16) + new Vector2(Mathf.Cos(i * 2.4f - .6f), Mathf.Sin(i * 2.4f - .6f) - .5f) * (10 + 34 * t);
            DrawRect(new Rect2(spark.Snapped(new Vector2(3, 3)), new Vector2(6, 6)), new Color(i % 2 == 0 ? new Color("ffd98a") : Ink.Holl, a * (1 - t)));
        }
    }

    private void Face(Vector2 at, float a)
    {
        if (Sasha() is not { Texture: { } figure } host || !IsInstanceValid(host)) return;
        // The head and hat out of the 64-dot square the figure is drawn on, twice as big.
        var part = new Rect2(20, 23, 23, 18);
        var corner = (at - part.Size).Round();
        var tint = Ink.Lamplit; tint.A = a;
        DrawTextureRectRegion(figure, new Rect2(corner, part.Size * 2), part, tint);
        if (host.GetNodeOrNull<Sprite2D>("HeroPlume") is not { } plume) return;
        var cell = plume.Texture.GetSize() / new Vector2(plume.Hframes, plume.Vframes);
        DrawTextureRectRegion(plume.Texture, new Rect2(corner + (plume.Position - part.Position) * 2, cell * 2), new Rect2(new Vector2(plume.Frame % plume.Hframes, plume.Frame / plume.Hframes) * cell, cell), tint);
    }
}
