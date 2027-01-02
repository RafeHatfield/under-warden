using Godot;
using UnderWarden.Logic.Persistence.Namespaces;
using UnderWarden.Logic.Story;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// Sasha's diary: a page for every piece of the story that has been told, and behind them the Under-Warden's letters, copied in. It opens at the
/// last page written, and the letters at the last that came. Hollowmark argues in it, in her own ink.
/// </summary>
internal sealed partial class Book : Page
{
    private static readonly Color HerInk = new("69418c");
    protected override Color Ground => Paper.Sheet;
    private readonly Key _cross, _back = new() { Word = "Earlier" }, _on = new() { Word = "Later" }, _other = new() { Quiet = true };
    private IReadOnlyList<DiaryPage> _pages = [];
    private IReadOnlyList<PendingMemo> _letters = [];
    private bool _inLetters;
    private int _at;
    private List<string> _head = new();
    private Rect2 _sheet;

    public Book()
    {
        Dark = 1;
        _cross = Cross();
        _back.Tapped = () => Turn(_at - 1);
        _on.Tapped = () => Turn(_at + 1);
        _other.Tapped = () => { _inLetters = !_inLetters; Turn(int.MaxValue); };
        foreach (var k in new[] { _back, _on, _other }) Body.AddChild(k);
    }

    public void Open(IReadOnlyList<DiaryPage> pages, IReadOnlyList<PendingMemo> letters)
    {
        (_pages, _letters, _inLetters) = (pages, letters, false);
        if (pages.Count == 0) return;
        Open();
        Turn(int.MaxValue);
    }

    private int Many => _inLetters ? _letters.Count : _pages.Count;

    private void Turn(int to)
    {
        _at = Math.Clamp(to, 0, Many - 1);
        _head = Ink.Lines(_inLetters ? _letters[_at].Subject : _pages[_at].Heading, W - 60 - 84 - (_inLetters ? 110 : 0), _inLetters ? Ink.Plain : Ink.Big);
        (_back.Dim, _on.Dim) = (_at == 0, _at == Many - 1);
        _other.Word = _inLetters ? "The diary" : "The letters";
        _other.Visible = _letters.Count > 0;
        foreach (var k in new[] { _back, _on, _other }) k.QueueRedraw();
        Shown.Speed = -5;
        Place();
        Write(_inLetters ? Paper.Rows(_letters[_at].Body) : _pages[_at].Rows.Select(Row), Paper.Written, apart: _inLetters ? 9 : 21);
    }

    private static string Row(StoryTurn row) => row.By == StorySpeaker.Wand ? $"[indent][color=#{HerInk.ToHtml(false)}]{row.Words}[/color][/indent]" : row.Words;

    protected override void Layout()
    {
        Put(_cross, W - 16 - 88, Top + 12, 88, 88);
        _sheet = new Rect2(30, Top + 124, W - 60, H - Bottom - Top - 124 - 160);
        float head = _inLetters ? 75 + Math.Max(2, _head.Count) * 33 : 108;
        Window = new Rect2(_sheet.Position + new Vector2(42, head), _sheet.Size - new Vector2(84, head + 36));
        const float gap = 15;
        float y = H - Bottom - 128, side = 200, x = 30;
        Put(_back, x, y, side, 104);
        Put(_other, x + side + gap, y, W - 60 - 2 * (side + gap), 104);
        Put(_on, W - 30 - side, y, side, 104);
    }

    protected override void Paint(Sketch on)
    {
        on.Write("Sasha's diary", new Vector2(36, Top + 72), Ink.Bone, Ink.Big);
        if (_inLetters) Paper.Letter(on, _sheet); else Paper.Plain(on, _sheet);
        for (int i = 0; i < _head.Count; i++) on.Write(_head[i], _sheet.Position + new Vector2(42, (_inLetters ? 60 : 66) + i * 33), Paper.Written, _inLetters ? Ink.Plain : Ink.Big, edge: false);
        if (Many > 1) on.Write($"{_at + 1} of {Many}", new Vector2(W - 120, Top + 72), Ink.Dust, Ink.Plain, Ink.Side.Right);
        if (_head.Count > 0) on.DrawRect(new Rect2(Window.Position - new Vector2(0, 21), new Vector2(Window.Size.X, 3)), new Color(Paper.Edge, .8f));
    }
}
