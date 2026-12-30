using UnderWarden.Logic.Content;
using UnderWarden.Logic.Core;
using UnderWarden.Presentation.Entities;
using UnderWarden.Presentation.Map;
using UnderWarden.Presentation.UI;
using Godot;

namespace UnderWarden.Presentation.Animation;

/// <summary>
/// Shows a turn: steps, blows, deaths, spells. TurnTiming says when each begins; this moves the sprites.
/// Fires Beat when a thing counts, and AnimationComplete when the player may act again.
/// </summary>
public sealed class TurnAnimator
{
    /// <summary>
    /// Scales all animation durations. 1.0 = normal, 0.25 = fast (auto-explore).
    /// Clamped to 0.05–1.0 so animations never disappear entirely or run slower than normal.
    /// </summary>
    public float SpeedMultiplier
    {
        get => _speedMultiplier;
        set => _speedMultiplier = Math.Clamp(value, 0.05f, 1.0f);
    }
    private float _speedMultiplier = 1.0f;

    private readonly Node _root;
    private readonly EntitySpriteManager _entitySprites;
    private readonly IMapRenderer _renderer;
    private VfxOverlay? _vfxOverlay;
    private bool _playing;

    // The turn being shown: what happens when (TurnTiming), how far we are, and which parts have begun.
    private TurnTiming.Score _score;
    private readonly List<Clip> _clips = new();
    private int _next;
    private float _clock, _left;

    // A spell or a throw draws itself with a tween of its own. The clock waits for it.
    private Tween? _activeTween;
    private bool _tweenHasSteps;

    /// <summary>One thing on the move. `Show` gets 0 to 1.</summary>
    private sealed record Clip(float Start, float Length, float Beat, TurnEvent Event, Action<float>? Show) { public bool Beaten; }

    // Whoever is lunging, and where they stand meanwhile. The camera and the lamp stay with that.
    private readonly Dictionary<int, Vector2> _lunging = new();

    public Vector2? StandOf(int id) => _lunging.TryGetValue(id, out var home) ? home : null;

    // The dead fade by themselves: the player may already act again.
    private readonly List<(int Id, float Age, Color From)> _fading = new();

    /// <summary>Another step of the same walk follows or went before, so steps run on at one speed and don't slow down at every square.</summary>
    public bool Flowing { get; set; }

    /// <summary>Whom the player is. Sasha's own death is waited for.</summary>
    public int PlayerId { get; set; }

    public event Action? AnimationComplete;

    /// <summary>The moment a thing counts: the blow lands, the potion is down. Numbers, bars and lines go by this.</summary>
    public event Action<TurnEvent>? Beat;

    /// <summary>A dead one has faded: what is left of it may show.</summary>
    public event Action<int>? Faded;

    public TurnAnimator(Node root, EntitySpriteManager entitySprites, IMapRenderer renderer,
        VfxOverlay? vfxOverlay = null)
    {
        _root = root;
        _entitySprites = entitySprites;
        _renderer = renderer;
        _vfxOverlay = vfxOverlay;
    }

    /// <summary>Assign a VfxOverlay after construction (used during floor transitions).</summary>
    public void SetVfxOverlay(VfxOverlay? overlay) => _vfxOverlay = overlay;

    /// <summary>
    /// Called every frame by GameController. The turn is played from a clock of our own and not from an engine tween, for three reasons: a
    /// tween throws away what is left of the frame it ends in, so a walk of many steps stumbled at every square; it can only do one thing
    /// after another; and it can't say when a blow lands without a callback, which Godot's C# leaks.
    /// </summary>
    public void Advance(double delta)
    {
        FadeTheDead((float)delta);
        if (!_playing) return;

        if (_activeTween != null)
        {
            if (_activeTween.IsRunning()) return;
            DropTween();
        }
        _clock += (float)delta;
        Play();
    }

    private void Play()
    {
        while (_next < _clips.Count && _clips[_next].Start <= _clock)
        {
            var clip = _clips[_next++];
            if (clip.Show == null && _score.Events[_next - 1].Holds && StartTween(clip.Event)) { _clock = clip.Start; clip.Beaten = true; Beat?.Invoke(clip.Event); return; }
        }
        for (int i = 0; i < _next; i++)
        {
            var clip = _clips[i];
            if (_clock >= clip.Beat && !clip.Beaten) { clip.Beaten = true; Beat?.Invoke(clip.Event); }
            clip.Show?.Invoke(clip.Length <= 0 ? 1 : Mathf.Clamp((_clock - clip.Start) / clip.Length, 0, 1));
        }
        if (_next < _clips.Count || _clock < _score.Total) return;

        _left = Mathf.Min(_clock - _score.Total, 0.05f);
        _playing = false;
        _lunging.Clear();
        AnimationComplete?.Invoke();
        _left = 0;
    }

    /// <summary>
    /// Show a turn. Completes at once if nothing in it moves. A turn that begins in the frame another one ended in takes over what was left
    /// of that frame, so many steps make one even walk.
    /// </summary>
    public void PlayTurn(TurnResult result)
    {
        if (_playing) return;
        _score = TurnTiming.Of(result.Events, PlayerId, _speedMultiplier);
        _clips.Clear();
        foreach (var t in _score.Events) _clips.Add(new(t.Start, t.Length, t.Beat, t.Event, t.Holds ? null : ShowOf(t.Event)));
        _next = 0;
        _clock = _left;
        _left = 0;
        _playing = true;
        Play();
    }

    private Action<float>? ShowOf(TurnEvent evt)
    {
        switch (evt)
        {
            case MoveEvent move:     return ShowMove(move);
            case AttackEvent attack: return ShowAttack(attack);
            case DeathEvent death:   return ShowDeath(death);
            default:                 return null;
        }
    }

    private Action<float>? ShowMove(MoveEvent move)
    {
        if (_entitySprites.GetSprite(move.ActorId) is not { } sprite) return null;
        var from = _renderer.GridToScreenCenter(move.FromX, move.FromY);
        var to = _renderer.GridToScreenCenter(move.ToX, move.ToY);
        bool begun = false, flowing = Flowing;
        return t =>
        {
            if (!GodotObject.IsInstanceValid(sprite)) return;
            if (!begun)
            {
                begun = true;
                _entitySprites.HeroSteps(move.ActorId);
                // In front of the square it leaves and of the one it goes to, for the whole step. Going up, the square it leaves is the nearer
                // one: with the far square's depth from the start, the floor it still stands on would cover its legs. UpdatePositions settles it.
                sprite.ZIndex = Mathf.Max(sprite.ZIndex, _renderer.GetEntitySortOrder(move.ToX, move.ToY));
            }
            sprite.Position = from.Lerp(to, flowing ? t : Mathf.Sin(t * Mathf.Pi / 2));
        };
    }

    private Action<float>? ShowAttack(AttackEvent attack)
    {
        if (_entitySprites.GetSprite(attack.ActorId) is not { } sprite) return null;
        var target = _entitySprites.GetSprite(attack.TargetId);
        Vector2 home = default, way = default;
        Color was = Colors.White;
        bool begun = false;
        const float lands = TurnTiming.Out / TurnTiming.Blow;
        return t =>
        {
            if (!GodotObject.IsInstanceValid(sprite)) return;
            var hurt = target != null && GodotObject.IsInstanceValid(target) ? target : null;
            if (!begun)
            {
                begun = true;
                home = _lunging[attack.ActorId] = sprite.Position;
                if (hurt != null) { way = (hurt.Position - home).Normalized() * 10f; was = Settled(hurt.Modulate); }
                _entitySprites.HeroLunges(attack.ActorId, hurt?.Position);
            }
            if (t >= 1) _lunging.Remove(attack.ActorId);
            if (!attack.Hit)
            {
                // A miss: one leans in, and the other sways out of the way.
                float sway = Mathf.Sin(t * Mathf.Pi);
                sprite.Position = home + way * 0.5f * sway;
                return;
            }
            float reach = t < lands ? Mathf.Sin(t / lands * Mathf.Pi / 2) : 1 - (t - lands) / (1 - lands);
            sprite.Position = home + way * reach;
            if (hurt == null) return;
            float glow = t < lands ? 0 : 1 - (t - lands) / (1 - lands);
            var red = attack.IsCritical ? new Color(3f, 0.1f, 0.1f) : new Color(2, 0.3f, 0.3f);
            hurt.Modulate = was.Lerp(red, glow);
        };
    }

    /// <summary>What a sprite's tint is when no blow is lighting it up.</summary>
    private static Color Settled(Color c) => c.R > 1.01f ? Colors.White : c;

    private Action<float>? ShowDeath(DeathEvent death)
    {
        if (_entitySprites.GetSprite(death.ActorId) is not { } sprite) return null;
        bool begun = false;
        return _ =>
        {
            if (begun) return;
            begun = true;
            if (GodotObject.IsInstanceValid(sprite)) _fading.Add((death.ActorId, 0, sprite.Modulate));
        };
    }

    private void FadeTheDead(float delta)
    {
        for (int i = _fading.Count - 1; i >= 0; i--)
        {
            var (id, age, from) = _fading[i];
            age += delta;
            var sprite = _entitySprites.GetSprite(id);
            if (sprite == null || age >= TurnTiming.Fade)
            {
                _fading.RemoveAt(i);
                _entitySprites.RemoveEntity(id);
                Faded?.Invoke(id);
                continue;
            }
            float t = age / TurnTiming.Fade;
            var c = from.Lerp(Colors.White, Mathf.Min(1, t * 3));
            sprite.Modulate = new Color(c.R, c.G, c.B, 1 - t * t);
            _fading[i] = (id, age, from);
        }
    }

    /// <summary>Still being shown as dying.</summary>
    public bool IsFading(int id) => _fading.Exists(f => f.Id == id);

    // ── what only an engine tween can draw: spells, throws, status signs ───────────────────

    private bool StartTween(TurnEvent evt)
    {
        var tween = _root.CreateTween();
        TweenTracker.Created();
        tween.SetParallel(false);
        _tweenHasSteps = false;
        switch (evt)
        {
            case SpellEvent spell:          AnimateSpell(tween, spell); break;
            case ThrowEvent thrown:         AnimateThrow(tween, thrown); break;
            case StatusAppliedEvent status: AnimateStatusApplied(tween, status); break;
        }
        _activeTween = tween;
        if (_tweenHasSteps) return true;
        // An empty tween never finishes.
        DropTween();
        return false;
    }

    private void DropTween()
    {
        _activeTween?.Kill();
        TweenTracker.Killed();
        _activeTween = null;
    }

    private void AnimateSpell(Tween tween, SpellEvent spell)
    {
        var config = GetSpellVfxConfig(spell.SpellId);
        if (config == null || _vfxOverlay == null)
        {
            // Unknown spell or no VFX layer — small pause so the tween has a step.
            tween.TweenInterval(0.1f * _speedMultiplier);
            _tweenHasSteps = true;
            return;
        }

        _tweenHasSteps = true;

        switch (config.Shape)
        {
            case VfxShape.Area:
                AnimateAreaSpell(tween, spell, config);
                break;
            case VfxShape.Path:
                AnimatePathSpell(tween, spell, config);
                break;
            case VfxShape.Cone:
                AnimateDragonFart(tween, spell, config);
                break;
        }
    }

    private void AnimateAreaSpell(Tween tween, SpellEvent spell, SpellVfxConfig config)
    {
        // Travel phase: directional sprite from caster to target (e.g. fireball in flight).
        if (config.DirectionalSprites != null
            && spell.CasterPos.HasValue && spell.TargetPos.HasValue)
        {
            _vfxOverlay!.AppendTravelEffect(tween, spell.CasterPos.Value, spell.TargetPos.Value,
                config.DirectionalSprites, 0.05f * _speedMultiplier);
        }
        else if (spell.CasterPos.HasValue && spell.TargetPos.HasValue)
        {
            // Glyph fallback for area spells without directional sprites.
            _vfxOverlay!.AppendTravelEffect(tween, spell.CasterPos.Value, spell.TargetPos.Value,
                config.AreaColor, config.GlyphFallback, 0.05f * _speedMultiplier);
        }

        // Impact / area phase.
        if (spell.AffectedTiles?.Count > 0)
        {
            // Burst center: prefer explicit TargetPos, fall back to first affected tile.
            var burstCenter = spell.TargetPos ?? spell.AffectedTiles[0];

            if (config.DirectionalSprites != null)
            {
                // Directional burst (fireball) spreads outward from impact point.
                _vfxOverlay!.AppendDirectionalBurst(tween, burstCenter,
                    config.DirectionalSprites, 0.15f * _speedMultiplier);
            }
            else
            {
                // No directional sprites — plain area color flash.
                _vfxOverlay!.AppendAreaEffect(tween, spell.AffectedTiles, config.AreaColor,
                    config.Duration * _speedMultiplier);
            }
        }
    }

    private void AnimateDragonFart(Tween tween, SpellEvent spell, SpellVfxConfig config)
    {
        if (!spell.CasterPos.HasValue || spell.AffectedTiles == null || spell.AffectedTiles.Count == 0)
        {
            _vfxOverlay!.AppendAreaEffect(tween, spell.AffectedTiles ?? [],
                config.AreaColor, config.Duration * _speedMultiplier);
            return;
        }

        // Directional area: sprite per tile based on direction from caster.
        _vfxOverlay!.AppendDirectionalAreaEffect(tween, spell.CasterPos.Value,
            spell.AffectedTiles, config.DirectionalSprites!, config.Duration * _speedMultiplier);
    }

    private void AnimatePathSpell(Tween tween, SpellEvent spell, SpellVfxConfig config)
    {
        if (spell.AffectedTiles?.Count > 0)
        {
            float perTile = config.Duration * _speedMultiplier / spell.AffectedTiles.Count;

            if (config.LineSprites != null)
            {
                _vfxOverlay!.AppendPathEffect(tween, spell.CasterPos, spell.AffectedTiles,
                    config.LineSprites, config.ImpactSprite, perTile);
            }
            else
            {
                // Glyph fallback for path spells without line sprites.
                _vfxOverlay!.AppendPathEffect(tween, spell.AffectedTiles,
                    config.AreaColor, perTile);
            }
        }
    }

    private void AnimateStatusApplied(Tween tween, StatusAppliedEvent status)
    {
        if (_vfxOverlay == null) return;
        var sprite = _entitySprites.GetSprite(status.TargetId);
        if (sprite == null) return;

        _tweenHasSteps = true;
        var (glyph, color) = GetStatusGlyph(status.EffectName);
        _vfxOverlay.AppendStatusIndicator(tween, sprite.Position, glyph, color, 0.2f * _speedMultiplier);
    }

    // ──────────────────────────────────────────────────────────────────────────
    // VFX configuration — maps SpellId to visual parameters
    // ──────────────────────────────────────────────────────────────────────────

    private enum VfxShape
    {
        /// <summary>Parallel area flash. DirectionalSprites → burst from TargetPos.</summary>
        Area,
        /// <summary>Sequential path chain. LineSprites → per-tile by the way the path crosses the tile.</summary>
        Path,
        /// <summary>Directional cone from caster. DirectionalSprites → per-tile by direction.</summary>
        Cone,
    }

    /// <summary>
    /// All visual parameters for a single spell effect.
    ///
    /// DirectionalSprites: 8-element octant array [E,SE,S,SW,W,NW,N,NE], or null.
    /// LineSprites: one sprite for each way a path can cross a tile [E-W, NW-SE, N-S, NE-SW], or null.
    /// ImpactSprite: shown on the final path tile at impact scale, or null.
    /// AreaColor: ColorRect flash color used as background tint or glyph fallback color.
    /// GlyphFallback: ASCII character used when sprites are unavailable.
    /// Duration: base duration before SpeedMultiplier is applied.
    /// Shape: Area = burst, Path = sequential chain, Cone = directional area from caster.
    /// </summary>
    private sealed record SpellVfxConfig(
        string[]? DirectionalSprites,
        string[]? LineSprites,
        string? ImpactSprite,
        Color AreaColor,
        string GlyphFallback,
        float Duration,
        VfxShape Shape);

    // Helper: build a res:// path for a single FX sprite.
    private static string FxPath(string name) => $"res://src/Presentation/assets/cast/effects/{name}.png";

    // Helper: the eight pictures of an effect that points somewhere, in the octant order VfxOverlay asks for.
    private static string[] EightWays(string name) =>
        Array.ConvertAll(new[] { "E", "SE", "S", "SW", "W", "NW", "N", "NE" }, way => FxPath($"{name}_{way}"));

    private static SpellVfxConfig? GetSpellVfxConfig(string spellId) => spellId switch
    {
        "fireball" => new SpellVfxConfig(
            DirectionalSprites: EightWays("fireball"),
            LineSprites: null,
            ImpactSprite: null, // burst reuses the directional sprites
            AreaColor: new Color(1f, 0.5f, 0f),
            GlyphFallback: "*",
            Duration: 0.25f,
            Shape: VfxShape.Area),

        "lightning" or "lightning_bolt" => new SpellVfxConfig(
            DirectionalSprites: null,
            LineSprites: new[] { FxPath("lightning_1"), FxPath("lightning_4"), FxPath("lightning_2"), FxPath("lightning_3") },
            ImpactSprite: FxPath("lightning_strike"),
            AreaColor: new Color(1f, 1f, 0.3f),
            GlyphFallback: "~",
            Duration: 0.15f,
            Shape: VfxShape.Path),

        "dragon_fart" => new SpellVfxConfig(
            DirectionalSprites: EightWays("dragon_fart"),
            LineSprites: null,
            ImpactSprite: null,
            AreaColor: new Color(0.4f, 0.85f, 0.3f),
            GlyphFallback: "%",
            Duration: 0.25f,
            Shape: VfxShape.Cone),

        _ => null,
    };

    private static (string Glyph, Color Color) GetStatusGlyph(string effectName) => effectName switch
    {
        "slowed"                    => ("~", Colors.Cyan),
        "poisoned" or "plague"      => ("*", Colors.Green),
        "regeneration"              => ("+", new Color(0.3f, 1f, 0.3f)),
        "sleep" or "sleeping"       => ("z", Colors.Gray),
        "confused" or "disoriented" => ("?", Colors.Purple),
        "blinded"                   => ("-", Colors.DarkGray),
        _                           => ("!", Colors.White),
    };

    /// <summary>
    /// Animate a throw. Creates a temporary projectile label that travels from the thrower
    /// to the landing tile at PoC timing (50ms per tile).
    ///
    /// Projectile character by type:
    ///   Weapon → "/" (blade tumbling)
    ///   Potion → "*" (shatter on impact)
    ///   Junk   → "o" (generic object)
    ///
    /// The label is added to the animation root (scene-relative) and freed when the tween
    /// finishes its travel step. Impact flash follows for potion hits.
    /// </summary>
    private void AnimateThrow(Tween tween, ThrowEvent throwEvt)
    {
        var actorSprite = _entitySprites.GetSprite(throwEvt.ActorId);
        if (actorSprite == null) return;

        // Determine projectile glyph
        string glyph = throwEvt.ResultType switch
        {
            ThrowResultType.WeaponHit  or ThrowResultType.WeaponMiss  => "/",
            ThrowResultType.PotionShatter => "*",
            _ => "o",
        };

        // Timing: 50ms per tile (PoC reference), scaled by SpeedMultiplier
        var fromScreen = _renderer.GridToScreenCenter(throwEvt.ActorX, throwEvt.ActorY);
        var toScreen   = _renderer.GridToScreenCenter(throwEvt.LandX, throwEvt.LandY);

        // Approximate tile distance for timing
        int tileDist = Math.Max(1,
            Math.Abs(throwEvt.LandX - throwEvt.ActorX) + Math.Abs(throwEvt.LandY - throwEvt.ActorY));
        float travelDur = 0.05f * tileDist * _speedMultiplier;

        // Create projectile label in scene tree
        var projectile = new Label
        {
            Text = glyph,
            Position = fromScreen,
            ZIndex = 10,
            MouseFilter = Control.MouseFilterEnum.Ignore,
        };
        _root.AddChild(projectile);

        // Animate travel — InOut with linear transition = constant speed (PoC 50ms/tile)
        tween.TweenProperty(projectile, "position", toScreen, travelDur)
             .SetEase(Tween.EaseType.InOut)
             .SetTrans(Tween.TransitionType.Linear);
        _tweenHasSteps = true;

        // Free projectile after travel
        tween.TweenCallback(Callable.From(() => projectile.SafeFree()));

        // Impact flash for potion hit
        if (throwEvt.ResultType == ThrowResultType.PotionShatter && throwEvt.Hit)
        {
            var targetSprite = _entitySprites.GetSprite(throwEvt.TargetEntityId ?? -1);
            if (targetSprite != null)
            {
                tween.TweenProperty(targetSprite, "modulate", new Color(0.2f, 0.6f, 2.0f), 0.08f * _speedMultiplier);
                tween.TweenProperty(targetSprite, "modulate", Colors.White, 0.08f * _speedMultiplier);
            }
        }
    }
}
