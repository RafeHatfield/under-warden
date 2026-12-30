namespace UnderWarden.Logic.Content;

/// <summary>
/// How the feather in the hero's hat moves: a stiff quill pinned to the hat and a softer tip, both springs, both pushed by the air that he moves through.
/// So it drifts while he stands, trails when he walks, swings past and settles when he stops, and whips when he cuts or is hit. Nobody plays it by hand.
///
/// It says which small picture to show, by how far the feather is bent and how its tip is curled. It knows nothing of the engine.
/// </summary>
public sealed class FeatherSway
{
    /// <summary>The bends that are drawn, in degrees. Below 0 it hangs to the right, above 0 it stands up, and the last lies over the crown. hero.py draws the same.</summary>
    public static readonly double[] Bends = [-60, -40, -20, 0, 20, 40, 65, 95, 125, 155];
    /// <summary>The curls of the tip that are drawn, in degrees.</summary>
    public static readonly double[] Curls = [-45, 0, 45];
    /// <summary>How it lies when nothing moves.</summary>
    public const int RestBend = 3, RestCurl = 1;

    // The quill and the tip: how fast each swings by itself (radians a second), and how much of a swing is lost.
    private const double Quill = 11, Tip = 15.3, Loss = .24;
    // How hard the air pushes, and the speed (pixels of the floor a second) at which it pushes half as hard as it ever will.
    private const double OnQuill = 350, OnTip = 300, Strongest = 1.6, HalfAt = 120;
    // Which way each points at rest, in radians above the horizon.
    private const double QuillRest = .35, TipRest = -.15;
    /// <summary>A slow frame counts as no more than this, or the springs would jump.</summary>
    private const double Longest = .1;

    private double _bend, _bendSpeed, _curl, _curlSpeed, _clock;

    public int Bend { get; private set; } = RestBend;
    public int Curl { get; private set; } = RestCurl;

    /// <summary>His head was knocked back.</summary>
    public void Knock() { _bendSpeed += 9; _curlSpeed -= 14; }

    /// <summary>He turned with the cut, to our right or to our left.</summary>
    public void Whip(bool rightward) { double way = rightward ? -1 : 1; _bendSpeed += 11 * way; _curlSpeed -= 12 * way; }

    /// <summary>`seconds` more, in which his head moved at this speed: to the right and up on the screen, in pixels of the floor a second.</summary>
    public void Next(double seconds, double right, double up)
    {
        seconds = Math.Clamp(seconds, 0, Longest);
        double speed = Math.Sqrt(right * right + up * up), push = Strongest * speed / (speed + HalfAt), wind = Math.Atan2(-up, -right);
        _clock += seconds;
        double drift = Math.Sin(_clock * 2.05), late = Math.Sin(_clock * 2.05 - 1.1), flutter = push * .5 * Math.Sin(_clock * 31);
        const int Steps = 8;
        for (double i = 0, d = seconds / Steps; i < Steps; i++)
        {
            double quill = QuillRest + _bend, tip = TipRest + _bend + _curl;
            _bendSpeed += d * (-Quill * Quill * (_bend - .13 * drift) - 2 * Loss * Quill * _bendSpeed + OnQuill * push * Math.Sin(wind - quill));
            _bend = Math.Clamp(_bend + d * _bendSpeed, -1.15, 2.8);
            _curlSpeed += d * (-Tip * Tip * (_curl - .62 * late * (1 - Math.Min(1, push)) - flutter) - 2 * Loss * Tip * _curlSpeed + OnTip * push * Math.Sin(wind - tip) - 9 * _bendSpeed);
            _curl = Math.Clamp(_curl + d * _curlSpeed, -1.1, 1.1);
        }
        Bend = Nearest(Bends, _bend, Bend); Curl = Nearest(Curls, _curl, Curl);
    }

    /// <summary>The drawn angle nearest to this one, but the one that shows stays until another is clearly nearer: no flicker between two.</summary>
    private static int Nearest(double[] drawn, double radians, int shown)
    {
        double a = radians * 180 / Math.PI; int best = shown;
        for (int i = 0; i < drawn.Length; i++) if (Math.Abs(a - drawn[i]) < Math.Abs(a - drawn[best])) best = i;
        return Math.Abs(a - drawn[shown]) > Math.Abs(a - drawn[best]) + 4 ? best : shown;
    }
}
