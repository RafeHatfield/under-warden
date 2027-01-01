using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// What is written on a sign or a wall, on a slab of its own under whoever reads it, so that neither the reader nor the thing read is covered. It
/// takes no taps. It stays until it has been up long enough to read and the reader does something else.
/// </summary>
internal sealed partial class Board : Control
{
    private string _head = "";
    private List<string> _rows = new();
    private Spring _shown = new(0);
    private float _age, _read;
    /// <summary>The line its foot stands on.</summary>
    public float Foot;

    public Board() { MouseFilter = MouseFilterEnum.Ignore; SetAnchorsPreset(LayoutPreset.FullRect); }

    public bool Up => _shown.To > .5f;

    public void Show(string head, string text)
    {
        _head = head;
        _rows = text.Split('\n').SelectMany(p => Ink.Lines(p, GetViewportRect().Size.X - 110, Ink.Plain, Ink.Sans)).ToList();
        (_age, _read) = (0, .8f + text.Length * .028f);
        _shown.To = 1;
        QueueRedraw();
    }

    public void SomebodyActs() { if (Up && _age > _read) _shown.To = 0; }
    public void Away() => _shown.To = 0;

    public override void _Process(double delta)
    {
        _age += (float)delta;
        // Another floor of the bar may be coming out under it.
        if (_shown.Step(delta, 20, .75f) || Up) QueueRedraw();
    }

    public override void _Draw()
    {
        if (_shown.At < .02f || _rows.Count == 0) return;
        float w = GetViewportRect().Size.X, h = 74 + _rows.Count * 36, a = Mathf.Clamp(_shown.At, 0, 1);
        var at = new Rect2(24, Foot - h + 30 * (1 - _shown.At), w - 48, h);
        var c = new Color(1, 1, 1, a);
        this.Stretch(Ink.Frame("slab"), at, 9, 9, tint: c);
        this.Stretch(Ink.Frame("slab_down"), at.Grow(-9), 9, 9, tint: c);
        this.Write(_head, at.Position + new Vector2(30, 44), new Color(Ink.Brass, a));
        for (int i = 0; i < _rows.Count; i++) this.Write(_rows[i], at.Position + new Vector2(30, 84 + i * 36), new Color(Ink.Bone, a), Ink.Plain, font: Ink.Sans, edge: false);
    }
}
