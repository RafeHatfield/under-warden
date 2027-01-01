using Godot;
using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// What a blow did, written where it landed: the number jumps out of whoever was hit and is gone in under a second. It is said there and not in a
/// line at the foot of the screen, because that is where the eye is. Things picked up fly to where they are kept.
/// </summary>
internal sealed partial class Marks : Control
{
    private sealed class Mark { public string Text = ""; public Color Color; public int Size; public Vector2 At, Drift; public float Age, Life = .85f; }
    private sealed class Flight { public required Texture2D Picture; public Vector2 From; public required Func<Vector2> To; public float Age; public Action? Lands; }

    private readonly List<Mark> _marks = new();
    private (Func<Vector2> At, float Half, float Age)? _round;
    private const float RoundFor = 1.1f;
    private readonly List<Flight> _flights = new();

    /// <summary>A spot in the room, on the screen now.</summary>
    public Func<Vector2, Vector2> OnScreen { get; init; } = v => v;
    private int _side = 1;

    public Marks() { MouseFilter = MouseFilterEnum.Ignore; SetAnchorsPreset(LayoutPreset.FullRect); }

    /// <param name="head">over whose head, in the room's own units</param>
    public void Hurt(Vector2 head, int change, bool own, bool hard)
    {
        _side = -_side;
        var color = change > 0 ? Ink.Leaf : own ? new Color("ff7a5c") : hard ? new Color("ffd070") : Ink.Bone;
        _marks.Add(new Mark { Text = change > 0 ? $"+{change}" : $"{-change}", Color = color, Size = hard ? Ink.Title : Ink.Big, At = head, Drift = new Vector2(_side * 16, -26) });
        QueueRedraw();
    }

    public void Say(Vector2 head, string text, Color color, float life = .85f)
    {
        _marks.Add(new Mark { Text = text, Color = color, Size = Ink.Plain, At = head, Drift = new Vector2(0, -16), Life = life });
        QueueRedraw();
    }

    public void Fly(Texture2D picture, Vector2 from, Func<Vector2> to, Action? lands = null) => _flights.Add(new Flight { Picture = picture, From = from, To = to, Lands = lands });

    /// <summary>Look here: brackets come in from outside, close round the spot and breathe twice.</summary>
    public void Round(Func<Vector2> at, float half) { _round = (at, half, 0); QueueRedraw(); }

    public override void _Process(double delta)
    {
        if (_marks.Count == 0 && _flights.Count == 0 && _round == null) return;
        if (_round is { } r) _round = r.Age + delta < RoundFor ? r with { Age = r.Age + (float)delta } : null;
        foreach (var m in _marks) m.Age += (float)delta;
        _marks.RemoveAll(m => m.Age >= m.Life);
        foreach (var f in _flights.ToArray()) if ((f.Age += (float)delta / .42f) >= 1) { _flights.Remove(f); f.Lands?.Invoke(); }
        QueueRedraw();
    }

    public override void _Draw()
    {
        if (_round is { } r)
        {
            float t = r.Age / RoundFor, close = 1 - Mathf.Pow(1 - Mathf.Min(1, r.Age / .22f), 3);
            float half = Mathf.Round((r.Half + (1 - close) * 60 + 4 * Mathf.Sin(r.Age * 12)) / Ink.Dot) * Ink.Dot;
            this.Stretch(Ink.Frame("bracket"), new Rect2((r.At() - new Vector2(half, half)).Round(), new Vector2(2 * half, 2 * half)), 7, 7, tint: new Color(1, 1, 1, Mathf.Min(close, Mathf.Clamp((1 - t) / .25f, 0, 1))));
        }
        foreach (var m in _marks)
        {
            // Out fast, hang, fade.
            float rise = 1 - Mathf.Pow(1 - Mathf.Min(1, m.Age / .32f), 3), pop = m.Age < .07f ? .6f + m.Age / .07f * .6f : m.Age < .14f ? 1.2f - (m.Age - .07f) / .07f * .2f : 1;
            float fade = Mathf.Clamp((m.Life - m.Age) / .22f, 0, 1);
            var at = OnScreen(m.At + m.Drift * rise);
            DrawSetTransform(at, 0, new Vector2(pop, pop));
            this.Write(m.Text, Vector2.Zero, new Color(m.Color, fade), m.Size, Ink.Side.Middle);
        }
        DrawSetTransform(Vector2.Zero);
        foreach (var f in _flights)
        {
            float t = Mathf.Clamp(f.Age, 0, 1), e = t * t * (3 - 2 * t);
            var to = f.To();
            var at = f.From.Lerp(to, e) + new Vector2(0, -90 * Mathf.Sin(t * Mathf.Pi));
            this.Thing(f.Picture, at, t < .7f ? 3 : 2);
        }
    }
}
