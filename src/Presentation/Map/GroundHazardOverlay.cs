using UnderWarden.Logic.Core;
using Godot;

namespace UnderWarden.Presentation.Map;

/// <summary>
/// Renders active ground hazards as sprite overlays that cycle through animation frames
/// each turn, fading out as the hazard ages.
///
/// Fire: two pictures of low flames, alpha decays with remaining turns.
/// Poison gas: two pictures of drifting green wisps, same decay logic.
///
/// One Sprite2D per tile, created lazily and reused. ZIndex sits above the dungeon
/// floor but below entity sprites. Call Refresh() after every turn. Call Clear() on
/// floor transition.
/// </summary>
public sealed class GroundHazardOverlay
{
    // Animation frame paths — static so textures are cached across floor transitions.
    private static string FxPath(string name) => $"res://src/Presentation/assets/cast/effects/{name}.png";

    private static readonly string[] FireFrames = { FxPath("fire_1"), FxPath("fire_2") };
    private static readonly string[] GasFrames  = { FxPath("gas_1"), FxPath("gas_2") };

    // Texture cache — ResourceLoader.Load is expensive; never call it twice for the same path.
    private static readonly Dictionary<string, Texture2D> _texCache = new();

    private static Texture2D GetTexture(string path)
    {
        if (!_texCache.TryGetValue(path, out var tex))
            _texCache[path] = tex = ResourceLoader.Load<Texture2D>(path);
        return tex;
    }

    // Alpha envelope — intense at full duration, fades as hazard ages.
    private const float FireAlpha      = 0.90f;
    private const float PoisonGasAlpha = 0.85f;

    private readonly Node2D _layer;
    private readonly IMapRenderer _renderer;

    // Persistent sprites keyed by tile — created once, reused each turn.
    private readonly Dictionary<(int X, int Y), Sprite2D> _tileSprites = new();

    // Incremented each Refresh() so frame selection advances each turn.
    private int _turnCounter;

    public GroundHazardOverlay(Node2D layer, IMapRenderer renderer)
    {
        _layer    = layer;
        _renderer = renderer;
    }

    /// <summary>
    /// Sync overlay with current hazard state. Advances the animation frame counter.
    /// Call after every turn completion.
    /// </summary>
    public void Refresh(GameState state)
    {
        _turnCounter++;

        // Hide all first — active hazards are re-shown below.
        foreach (var sprite in _tileSprites.Values)
            sprite.Visible = false;

        foreach (var (pos, hazard) in state.GroundHazards.Hazards)
        {
            // A blast or a cloud is laid over a whole patch of the map, solid rock and rooms not found yet too. Neither shows a flame.
            if (!state.Map.IsExplored(pos.X, pos.Y) || state.Map.IsWallTile(pos.X, pos.Y)) continue;

            float intensity = hazard.RemainingTurns / (float)hazard.MaxDuration;
            bool isFire     = hazard.Type == HazardType.Fire;
            string[] frames = isFire ? FireFrames : GasFrames;
            float baseAlpha = isFire ? FireAlpha : PoisonGasAlpha;

            string texPath = frames[(_turnCounter + pos.X + pos.Y) % frames.Length];

            if (!_tileSprites.TryGetValue(pos, out var sprite))
            {
                sprite = new Sprite2D
                {
                    Position    = _renderer.GridToScreenCenter(pos.X, pos.Y),
                    ZIndex      = _renderer.GetTileSortOrder(pos.X, pos.Y) + 1,
                    ZAsRelative = false,
                    Centered    = true,
                    TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
                    FlipH = ((pos.X * 7 + pos.Y * 13) / 3 & 1) == 1,      // so that a burning room is not one flame repeated
                };
                _layer.AddChild(sprite);
                _tileSprites[pos] = sprite;
            }

            sprite.Texture  = GetTexture(texPath);
            sprite.Modulate = new Color(1f, 1f, 1f, baseAlpha * intensity);
            sprite.Visible  = true;
        }
    }

    /// <summary>Free all nodes. Call on floor transition.</summary>
    public void Clear()
    {
        foreach (var sprite in _tileSprites.Values)
            sprite.SafeFree();
        _tileSprites.Clear();
    }
}
