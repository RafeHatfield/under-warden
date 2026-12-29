namespace UnderWarden.Logic.Content;

/// <summary>
/// Which of the hero's pictures to show, and for how long. He breathes while he stands and changes feet square by square while he walks.
/// Only he moves (docs/ART-BIBLE-v0.md, 9.1). It knows nothing of the engine and changes nothing but the picture.
///
/// Pictures are counted as their files are, from 1: first the ones for standing, then the ones for walking.
/// </summary>
public sealed class HeroGait
{
    /// <summary>One breath, in seconds, shared out over the standing pictures. The first has a little more than its share: he rests on it.</summary>
    public const double Breath = 1.5, Rest = .1;
    /// <summary>A walking picture stays at least this long. On Explore a square takes .04 s, and feet that fast only flicker.</summary>
    public const double ShortestStep = .08;
    /// <summary>He counts as walking until he has been still this long, so that he doesn't stand up between two squares.</summary>
    public const double Settles = .06;

    /// <summary>The feet change when he is this far into the next square: arriving on one is not yet a step.</summary>
    private const double Into = .05;

    private readonly int _idle, _walk;
    private double _clock, _held, _still = double.MaxValue, _squares;
    private int _foot = -1, _shownAt;

    public HeroGait(int idlePictures, int walkPictures)
    {
        if (idlePictures < 1) throw new ArgumentOutOfRangeException(nameof(idlePictures));
        (_idle, _walk) = (idlePictures, Math.Max(0, walkPictures));
    }

    public bool Walking { get; private set; }

    /// <summary>The picture to show after `seconds` more, in which he moved `squares` (1 is one square of the floor).</summary>
    public int Next(double seconds, double squares)
    {
        _still = squares > 0 ? 0 : _still + seconds;
        _held += seconds;
        // the shortest step holds at the end of a walk too, or the last foot would be a flash
        bool walks = _walk > 0 && (_still < Settles || (Walking && _held < ShortestStep));

        if (walks && !Walking) { _squares = 0; _shownAt = 0; _held = 0; _foot = (_foot + 1) % _walk; }       // each walk starts on the other foot
        else if (!walks && Walking) _clock = 0;
        Walking = walks;

        if (!walks)
        {
            _clock = (_clock + seconds) % Breath;
            if (_idle == 1) return 1;
            double first = Breath / _idle + Rest;
            return _clock < first ? 1 : Math.Min(_idle, 2 + (int)((_clock - first) / ((Breath - first) / (_idle - 1))));
        }

        _squares += squares;
        int square = (int)Math.Max(0, _squares - Into);
        if (square != _shownAt && _held >= ShortestStep) { _foot = (_foot + 1) % _walk; _shownAt = square; _held = 0; }
        return _idle + 1 + _foot;
    }
}
