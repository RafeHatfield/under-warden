using Godot;
using UnderWarden.Logic.Voice;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// A sheet with a column of keys on it: the menu and the options. The ones for testing (Quiet) stand small at the foot, two abreast, and only a debug
/// build has them.
/// </summary>
internal partial class Menu : Sheet
{
    private readonly List<Key> _keys = new(), _quiet = new();
    private readonly string _title, _notice;
    private readonly Texture2D? _emblem;
    private float _titleAt;

    public Menu() : this("") { }

    public Menu(string title, Texture2D? emblem = null, string notice = "", bool overRoom = false)
    {
        (_title, _emblem, _notice) = (title, emblem, notice);
        Dark = overRoom ? .82f : 1;
    }

    /// <summary>A key. The word that stands at its right end is what is set now.</summary>
    public Key Add(string word, Action<Key> tapped, bool warm = false, string aside = "", bool quiet = false)
    {
        var key = new Key { Word = word, Aside = aside, Warm = warm, Quiet = quiet || aside != "" };
        key.Tapped = () => { tapped(key); key.QueueRedraw(); };
        Body.AddChild(key);
        (quiet ? _quiet : _keys).Add(key);
        return key;
    }

    protected override void Layout()
    {
        const float high = 104, gap = 15, low = 78;
        float wide = Mathf.Min(W - 96, 620), x = (W - wide) / 2;
        float column = _keys.Count * (high + gap), head = (_emblem == null ? 0 : 250) + 100;
        float y = Mathf.Max(Top + 40, (H - Bottom - column - head - (_quiet.Count + 1) / 2 * (low + gap)) / 2) + head;
        _titleAt = y - 60;
        foreach (var k in _keys) { Put(k, x, y, wide, high); y += high + gap; }
        y = Mathf.Max(y + 30, H - Bottom - 30 - (_quiet.Count + 1) / 2 * (low + gap));
        for (int i = 0; i < _quiet.Count; i++) Put(_quiet[i], x + i % 2 * (wide + gap) / 2, y + i / 2 * (low + gap), (wide - gap) / 2, low);
    }

    protected override void Paint(Sketch on)
    {
        if (_emblem != null)
        {
            var at = new Vector2(W / 2, _titleAt - 170);
            // A lamp somewhere behind it.
            for (int i = 6; i >= 1; i--) on.DrawCircle(at, i * 30, new Color(.95f, .62f, .32f, .03f));
            on.Thing(_emblem, at, 7);
        }
        int size = Ink.Width(_title, Ink.Title) > W - 60 ? Ink.Big : Ink.Title;
        on.Write(_title, new Vector2(W / 2, _titleAt), Ink.Bone, size, Ink.Side.Middle);
        if (_notice == "") return;
        var rows = Ink.Lines(_notice, W - 120, Ink.Plain, Ink.Sans);
        for (int i = 0; i < rows.Count; i++) on.Write(rows[i], new Vector2(W / 2, Top + 60 + i * 36), Ink.Dust, Ink.Plain, Ink.Side.Middle, Ink.Sans, edge: false);
    }

    // ── the options that are a player's ──────────────────────────────────────────────

    public static string Says(VoiceMode mode) => mode switch { VoiceMode.Verbose => "often", VoiceMode.Tactical => "when it counts", _ => "never" };
}
