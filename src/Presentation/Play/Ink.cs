using Godot;

namespace UnderWarden.Presentation.Play;

/// <summary>
/// What the main screen is drawn with: the letters, the colours and the few carved frames. One dot of a frame, of a letter and of a thing in the
/// bag is three units of the screen, so that they look drawn by the same hand as the room behind them.
/// </summary>
internal static class Ink
{
    /// <summary>Units of the screen to one drawn dot.</summary>
    public const int Dot = 3;

    /// <summary>The letters are drawn nine dots high. Any size that isn't a multiple of nine tears them.</summary>
    public const int Small = 18, Plain = 27, Big = 36, Title = 54;

    public static readonly Color Black = new("100e0c"), Bone = new("e8d8b8"), Dust = new("a89a80"), Brass = new("c89b4a"), Blood = new("b8342c"), BloodD = new("7a1f1c"), BloodL = new("e06a50"),
        Leaf = new("8fb86a"), Sky = new("8fb4d8"), Holl = new("c0a0e0");

    /// <summary>People are drawn cold, for a warm lamp to fall on. On the glass no lamp falls, so this is it.</summary>
    public static readonly Color Lamplit = new(1.55f, 1.2f, .82f);

    private const string Fonts = "res://src/Presentation/assets/fonts/", Pictures = "res://src/Presentation/assets/ui/";

    public static readonly FontFile Sans = Letters("PixeloidSans.ttf"), Bold = Letters("PixeloidSans-Bold.ttf");

    private static FontFile Letters(string name)
    {
        var font = GD.Load<FontFile>(Fonts + name);
        (font.Antialiasing, font.SubpixelPositioning, font.Hinting) = (TextServer.FontAntialiasing.None, TextServer.SubpixelPositioning.Disabled, TextServer.Hinting.None);
        return font;
    }

    // Kept, or the engine lets go of a picture as soon as nobody but a drawing holds it, and the drawing turns white.
    private static readonly Dictionary<string, Texture2D> _kept = new();
    public static Texture2D Picture(string path) => _kept.TryGetValue(path, out var p) ? p : _kept[path] = GD.Load<Texture2D>(path);
    public static Texture2D Icon(string name) => Picture($"{Pictures}icons/{name}.png");
    public static Texture2D Frame(string name) => Picture($"{Pictures}frames/{name}.png");

    /// <summary>A frame stretched from its middle: the corners stay as drawn.</summary>
    public static void Stretch(this CanvasItem on, Texture2D frame, Rect2 to, int left, int top, int dot = Dot, Color? tint = null)
    {
        var size = frame.GetSize();
        var c = tint ?? Colors.White;
        float[] fx = { 0, left, size.X - left, size.X }, fy = { 0, top, size.Y - top, size.Y };
        float[] tx = { to.Position.X, to.Position.X + left * dot, to.End.X - left * dot, to.End.X }, ty = { to.Position.Y, to.Position.Y + top * dot, to.End.Y - top * dot, to.End.Y };
        for (int y = 0; y < 3; y++)
            for (int x = 0; x < 3; x++)
                on.DrawTextureRectRegion(frame, new Rect2(tx[x], ty[y], tx[x + 1] - tx[x], ty[y + 1] - ty[y]), new Rect2(fx[x], fy[y], fx[x + 1] - fx[x], fy[y + 1] - fy[y]), c);
    }

    public enum Side { Left, Middle, Right }

    /// <summary>Letters with a dark edge, so that they can stand on any floor without a box behind them. `at` is on the line they stand on.</summary>
    public static void Write(this CanvasItem on, string text, Vector2 at, Color color, int size = Plain, Side side = Side.Left, Font? font = null, bool edge = true)
    {
        font ??= Bold;
        if (side != Side.Left) at.X -= Width(text, size, font) * (side == Side.Middle ? .5f : 1f);
        at = at.Round();
        int d = size / 9;
        if (edge)
        {
            var dark = new Color(Black, color.A * color.A);
            for (int x = -1; x <= 1; x++)
                for (int y = -1; y <= 1; y++)
                    if (x != 0 || y != 0) on.DrawString(font, at + new Vector2(x * d, y * d), text, HorizontalAlignment.Left, -1, size, dark);
        }
        on.DrawString(font, at, text, HorizontalAlignment.Left, -1, size, color);
    }

    public static float Width(string text, int size = Plain, Font? font = null) => (font ?? Bold).GetStringSize(text, HorizontalAlignment.Left, -1, size).X;

    /// <summary>Cut into lines no wider than this.</summary>
    public static List<string> Lines(string text, float width, int size = Plain, Font? font = null)
    {
        var lines = new List<string>();
        string line = "";
        foreach (var word in text.Split(' ', StringSplitOptions.RemoveEmptyEntries))
        {
            string longer = line == "" ? word : line + " " + word;
            if (line != "" && Width(longer, size, font) > width) { lines.Add(line); line = word; }
            else line = longer;
        }
        if (line != "") lines.Add(line);
        return lines;
    }

    /// <summary>A thing's picture, cut to what is drawn, in the middle of a spot and only ever whole times as big.</summary>
    public static void Thing(this CanvasItem on, Texture2D picture, Vector2 middle, int times = Dot, Color? tint = null, bool shade = true)
    {
        var part = PictureBounds.DrawnPart(picture);
        var size = part.Size * times;
        var at = ((middle - size / 2) / times).Round() * times;
        if (shade) on.DrawTextureRectRegion(picture, new Rect2(at + new Vector2(0, times), size), part, new Color(0, 0, 0, .55f * (tint?.A ?? 1)));
        on.DrawTextureRectRegion(picture, new Rect2(at, size), part, tint ?? Colors.White);
    }

    /// <summary>Somebody in a frame of this size. Who is too tall for it shows as a portrait does, from the head down, with the hat over the edge.</summary>
    public static void Somebody(this CanvasItem on, Texture2D picture, Vector2 middle, Vector2 frame, int times, Color? tint)
    {
        const int Rim = 6, Over = 12;
        var part = PictureBounds.DrawnPart(picture);
        var room = ((frame - new Vector2(2 * Rim, Rim - Over)) / times).Floor();
        if (part.Size.X <= room.X && part.Size.Y <= room.Y) { on.Thing(picture, middle, times, tint); return; }
        if (part.Size.X > room.X)
        {
            // Everyone stands on the middle of their picture, whatever they carry over one shoulder.
            float left = Mathf.Clamp(Mathf.Floor(picture.GetWidth() / 2f - room.X / 2), part.Position.X, part.End.X - room.X);
            part = new Rect2(left, part.Position.Y, room.X, part.Size.Y);
        }
        bool tall = part.Size.Y > room.Y;
        if (tall) part.Size = new Vector2(part.Size.X, room.Y);
        var size = part.Size * times;
        var at = ((middle - size / 2) / times).Round() * times;
        if (tall) at.Y = middle.Y + frame.Y / 2 - Rim - size.Y;
        on.DrawTextureRectRegion(picture, new Rect2(at, size), part, tint ?? Colors.White);
    }

    /// <summary>Blood in a trough: a light band on top and a dark one below. `was` is how full it was a moment ago; that part drains after.</summary>
    public static void Fill(this CanvasItem on, Rect2 r, float full, float was, int dot = Dot)
    {
        static float Snap(float v, int d) => Mathf.Round(v / d) * d;
        float w = Snap(r.Size.X * full, dot), before = Snap(r.Size.X * was, dot);
        if (full > 0 && w < dot) w = dot;
        if (before > w) on.DrawRect(new Rect2(r.Position.X + w, r.Position.Y, before - w, r.Size.Y), new Color("d8b078"));
        if (w <= 0) return;
        on.DrawRect(new Rect2(r.Position, new Vector2(w, r.Size.Y)), Blood);
        on.DrawRect(new Rect2(r.Position, new Vector2(w, dot)), BloodL);
        on.DrawRect(new Rect2(r.Position.X, r.End.Y - dot, w, dot), BloodD);
    }
}

/// <summary>A value on a spring. `Bounce` 1 stops dead where it should, less overshoots a little.</summary>
internal struct Spring
{
    public float At, Speed, To;
    public Spring(float at) => (At, Speed, To) = (at, 0, at);
    public readonly bool Still => Mathf.Abs(To - At) < .001f && Mathf.Abs(Speed) < .01f;
    public bool Step(double delta, float pull = 22f, float bounce = .62f)
    {
        if (Still) { At = To; Speed = 0; return false; }
        int n = Mathf.Clamp(Mathf.CeilToInt((float)delta * 120), 1, 12);
        float d = Mathf.Min((float)delta, .1f) / n;
        for (int i = 0; i < n; i++) { Speed += (pull * pull * (To - At) - 2 * bounce * pull * Speed) * d; At += Speed * d; }
        return true;
    }
}

/// <summary>How full a bar looks. It drops at once at a hurt and what was lost drains after it; it fills slowly at a healing.</summary>
internal struct Draining
{
    public float Is, Was; private float _to, _wait;
    public void Set(float full, bool atOnce = false) { if (atOnce) Is = Was = full; if (full < _to || full < Is) { Is = full; _wait = .3f; } _to = full; }
    public bool Step(double delta)
    {
        float is0 = Is, was0 = Was;
        Is = Mathf.MoveToward(Is, _to, (float)delta * 1.1f);
        if ((_wait -= (float)delta) <= 0) Was = Mathf.MoveToward(Was, Is, (float)delta * 1.4f);
        Was = Mathf.Max(Was, Is);
        return is0 != Is || was0 != Was;
    }
}
