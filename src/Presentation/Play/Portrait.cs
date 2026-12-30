using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// Sasha's head and shoulders in a brass ring, hat and plume over the edge. It is the very picture that stands in the room, so it breathes, lunges, takes
/// a blow and shakes its feather when the one in the room does. The bag hangs at its rim, because pressing it opens the bag; a number there is how
/// many things have gone into the bag since it was last open.
/// </summary>
internal sealed partial class Portrait : Button
{
    public Func<Sprite2D?> Of { get; init; } = () => null;
    private const int Across = 44;
    /// <summary>What is in the bag and hasn't been looked at.</summary>
    public int New;
    private Spring _hop = new(0);
    public void Hop() { _hop.Speed = 9; }

    public override void _Process(double delta) { base._Process(delta); _hop.Step(delta, 20, .35f); QueueRedraw(); }

    protected override void Paint(Vector2 middle, float lift)
    {
        int d = Ink.Dot;
        var corner = middle - new Vector2(Across, Across) * d / 2f;
        DrawTextureRect(Ink.Frame("ring"), new Rect2(corner, new Vector2(Across, Across) * d), false);
        if (Of() is not { Texture: { } figure } host || !IsInstanceValid(host)) return;
        // The figure's square is 64 dots with the head round (31, 32). The ring's middle is there; below it the figure is cut round.
        var from = new Vector2(31 - Across / 2f, 31 - Across / 2f);
        var tint = host.Modulate * Ink.Lamplit;
        for (int y = 0; y < Across; y++)
        {
            float below = y - Across / 2f + .5f;
            float half = below < 0 ? Across / 2f : Mathf.Floor(Mathf.Sqrt(Mathf.Max(0, 16.5f * 16.5f - below * below)));
            if (half <= 0) break;
            var part = new Rect2(from.X + Across / 2f - half, from.Y + y, 2 * half, 1);
            DrawTextureRectRegion(figure, new Rect2(corner + new Vector2(Across / 2f - half, y) * d, new Vector2(2 * half, 1) * d), part, tint);
        }
        if (host.GetNodeOrNull<Sprite2D>("HeroPlume") is { } plume) Plume(plume, corner, from, tint);
        Bag(middle);
    }

    private void Bag(Vector2 middle)
    {
        var at = middle + new Vector2(46, 44 - 14 * _hop.At);
        this.Thing(Ink.Icon("satchel"), at, 2);
        if (New > 0) this.Write($"{New}", at + new Vector2(12, 24), new Color("ffd070"), Ink.Plain, Ink.Side.Middle);
    }

    private void Plume(Sprite2D plume, Vector2 corner, Vector2 from, Color tint)
    {
        int d = Ink.Dot;
        var cell = plume.Texture.GetSize() / new Vector2(plume.Hframes, plume.Vframes);
        var at = corner + (plume.Position / plume.Scale - from) * d;
        DrawTextureRectRegion(plume.Texture, new Rect2(at, cell * d), new Rect2(new Vector2(plume.Frame % plume.Hframes, plume.Frame / plume.Hframes) * cell, cell), tint);
    }
}
