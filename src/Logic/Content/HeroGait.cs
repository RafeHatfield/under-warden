namespace UnderWarden.Logic.Content;

/// <summary>What the hero does besides standing and walking: the way out of a lunge, the way back, and being hit.</summary>
public enum HeroAct { None, Out, Back, Hit }

/// <summary>
/// Which of the hero's pictures to show, and for how long. He breathes while he stands and changes feet square by square while he walks.
/// In a fight he cuts once, across, and flinches when he is hit.
/// Only he moves (docs/ART-BIBLE-v0.md, 9.1). It knows nothing of the engine and changes nothing but the picture.
///
/// Pictures are counted as their files are, from 1: first the ones for standing, then for walking, for the attack and for the hit.
/// </summary>
public sealed class HeroGait
{
    /// <summary>One breath, in seconds, shared out over the standing pictures. The first has a little more than its share: he rests on it.</summary>
    public const double Breath = 1.5, Rest = .1;
    /// <summary>A walking picture stays at least this long. On Explore a square takes .04 s, and feet that fast only flicker.</summary>
    public const double ShortestStep = .08;
    /// <summary>He counts as walking until he has been still this long, so that he doesn't stand up between two squares.</summary>
    public const double Settles = .06;

    /// <summary>The end of the cut and the flinch stay this long after the lunge and the red flash are over, or nobody would see them.</summary>
    public const double AfterCut = .12, AfterHit = .14;
    /// <summary>The blow lands when he starts back, so the first picture of the cut has to be seen before it.</summary>
    public const double ShortestCut = .05;

    /// <summary>The feet change when he is this far into the next square: arriving on one is not yet a step.</summary>
    private const double Into = .05;

    private readonly int _idle, _walk, _attack, _hit;
    private double _clock, _held, _still = double.MaxValue, _squares;
    private int _foot = -1, _shownAt;
    private HeroAct _act;
    private double _acted, _ending;
    private bool _rightward;

    public HeroGait(int idlePictures, int walkPictures, int attackPictures = 0, int hitPictures = 0)
    {
        if (idlePictures < 1) throw new ArgumentOutOfRangeException(nameof(idlePictures));
        (_idle, _walk, _attack, _hit) = (idlePictures, Math.Max(0, walkPictures), Math.Max(0, attackPictures), Math.Max(0, hitPictures));
    }

    public bool Walking { get; private set; }

    /// <summary>He strikes or is struck: no step and no breath shows.</summary>
    public bool Acting => _act != HeroAct.None;

    /// <summary>
    /// The picture to show after `seconds` more, in which he moved `squares` (1 is one square of the floor) or did `act`. A step ends an act at once.
    /// He is drawn from one side, and his cut runs from our left to our right. At someone on our right it is played backwards, so that the blade
    /// is on them as he lunges, whichever side they are. It then ends with his arm out behind him, so that end is shorter.
    /// </summary>
    public int Next(double seconds, double squares, HeroAct act = HeroAct.None, bool rightward = false)
    {
        if (act == HeroAct.Hit ? _hit > 0 : act != HeroAct.None && _attack > 0)
        {
            bool tooSoon = _act == HeroAct.Out && act == HeroAct.Back && _acted + seconds < ShortestCut;
            _acted = act == _act || tooSoon ? _acted + seconds : 0;
            if (!tooSoon) _act = act;
            if (act != HeroAct.Hit) _rightward = rightward;
            _ending = 0;
        }
        else if (Acting && (squares > 0 || (_ending += seconds) >= (_act == HeroAct.Hit ? AfterHit : _rightward ? AfterCut / 3 : AfterCut))) { _act = HeroAct.None; _clock = 0; }
        if (Acting)
        {
            (Walking, _still) = (false, double.MaxValue);
            if (_act == HeroAct.Hit) return _idle + _walk + _attack + 1;
            return _idle + _walk + ((_act == HeroAct.Out) != _rightward ? 1 : _attack);
        }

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
