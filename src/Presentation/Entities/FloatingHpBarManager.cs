using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Core;
using UnderWarden.Presentation.Map;
using Godot;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// Manages small red HP bar nodes above damaged enemy sprites.
///
/// Not a Godot Node — this is a plain C# class that creates and owns child nodes
/// parented to the EntityLayer (world space). Bars move with the camera automatically
/// because they are children of a world-space Node2D.
///
/// Bars are only shown when:
///   - The monster is visible (in player FOV)
///   - The monster has taken damage (Hp &lt; MaxHp)
///
/// Bar node structure per monster:
///   Node2D (root, child of entityLayer)
///   ├── ColorRect (background, dark semi-transparent, 32×4px)
///   └── ColorRect (fill, red, (hp/maxHp)*32 × 4px)
///
/// Positioning: just above the top of what is drawn, so a troll's bar is higher than a spider's.
/// The bar root is offset left by half the bar width so it centers over the sprite.
/// </summary>
public sealed class FloatingHpBarManager
{
    private const float BarWidth    = 22f;  // slightly narrower than 24px tile
    private const float BarHeight   = 3f;
    private const float Gap         = 4f;   // from the top of the figure to the top of the bar

    private static readonly Color BgColor   = new(0.1f, 0.1f, 0.1f, 0.8f);
    private static readonly Color FillColor = new(0.85f, 0.15f, 0.15f, 1f);
    private static readonly Color LostColor = new(0.95f, 0.85f, 0.65f, 1f);

    private readonly Node2D _entityLayer;
    private readonly IMapRenderer _renderer;

    // Keyed by entity ID. Each value is a Node2D root containing bg + fill ColorRects.
    private readonly Dictionary<int, Bar> _bars = new();

    private sealed class Bar { public required Node2D Root; public required ColorRect Fill, Lost; public Vector2 Above; public float Is, Was, Wait; }

    /// <summary>What health to show for someone. It runs behind the rules by as much as the turn is still being shown.</summary>
    public Func<Logic.ECS.Entity, int> HealthOf { get; init; } = e => e.Get<Fighter>()?.Hp ?? 0;

    public FloatingHpBarManager(Node2D entityLayer, IMapRenderer renderer)
    {
        _entityLayer = entityLayer;
        _renderer = renderer;
    }

    /// <summary>
    /// Update HP bars for all alive monsters. Call after entity visibility has been updated
    /// for the turn (i.e. after EntitySpriteManager.UpdateVisibility).
    ///
    /// - Creates a bar if the monster is visible and damaged (Hp &lt; MaxHp).
    /// - Updates an existing bar's fill width to reflect current HP.
    /// - Hides/removes bars for full-HP or non-visible monsters.
    /// - Cleans up bars for monsters no longer in AliveMonsters.
    ///
    /// Where the bar is each frame is Follow's work: it goes along with the picture.
    /// </summary>
    public void Refresh(GameState state, EntitySpriteManager spriteManager)
    {
        // Build a set of IDs that are currently alive so we can prune stale bars below.
        var aliveIds = new HashSet<int>(state.AliveMonsters.Count);

        foreach (var monster in state.AliveMonsters)
        {
            aliveIds.Add(monster.Id);

            var fighter = monster.Get<Fighter>();
            if (fighter == null) continue;

            bool visible = state.Map.IsVisible(monster.X, monster.Y);
            int hp = HealthOf(monster);
            bool damaged = hp < fighter.MaxHp;

            if (!visible || !damaged)
            {
                // Hide or remove existing bar — not worth showing right now.
                RemoveBar(monster.Id);
                continue;
            }

            // Monster is visible and damaged — check sprite exists (guard, not expected to fail).
            var sprite = spriteManager.GetSprite(monster.Id);
            if (sprite?.Texture == null)
            {
                RemoveBar(monster.Id);
                continue;
            }

            // The sprite is centered on its spot, moved by its own offset, and may be mostly empty at the top.
            float top = (sprite.Offset.Y - sprite.Texture.GetHeight() / 2f + PictureBounds.DrawnPart(sprite.Texture).Position.Y) * sprite.Scale.Y;
            if (!_bars.TryGetValue(monster.Id, out var bar))
            {
                bar = _bars[monster.Id] = CreateBar(sprite.Position);
                bar.Was = 1;
            }
            // Sasha right behind a tall one would have it across their face. Then it lies at the feet of the one it belongs to.
            var sasha = state.ControlledEntity;
            bar.Above = new Vector2(-BarWidth / 2f, monster.X == sasha.X && monster.Y == sasha.Y + 1 ? _renderer.TileHeight / 2f + 1 : Mathf.Floor(top) - Gap);
            float now = Math.Clamp((float)hp / Math.Max(1, fighter.MaxHp), 0f, 1f);
            if (now < bar.Is || bar.Is == 0) bar.Wait = 0.25f;
            bar.Is = now;
        }

        // Remove bars for monsters that are no longer alive (died this turn).
        var toRemove = new List<int>();
        foreach (var id in _bars.Keys)
        {
            if (!aliveIds.Contains(id))
                toRemove.Add(id);
        }
        foreach (var id in toRemove)
            RemoveBar(id);
    }

    /// <summary>Each frame: stay above its owner on a walk, and let what was just lost linger a moment before it drains.</summary>
    public void Follow(EntitySpriteManager sprites, double delta)
    {
        foreach (var (id, bar) in _bars)
        {
            if (sprites.GetSprite(id) is { } sprite && GodotObject.IsInstanceValid(sprite)) { bar.Root.Position = sprite.Position + bar.Above; bar.Root.Visible = sprite.Visible; }
            if ((bar.Wait -= (float)delta) <= 0) bar.Was = Mathf.MoveToward(bar.Was, bar.Is, (float)delta * 1.6f);
            bar.Was = Math.Max(bar.Was, bar.Is);
            bar.Fill.Size = new Vector2(BarWidth * bar.Is, BarHeight);
            bar.Lost.Size = new Vector2(BarWidth * bar.Was, BarHeight);
        }
    }

    /// <summary>
    /// Remove all bars immediately. Call on floor transitions.
    /// </summary>
    public void Clear()
    {
        foreach (var bar in _bars.Values)
            bar.Root.SafeFree();
        _bars.Clear();
    }

    // -------------------------------------------------------------------------

    private Bar CreateBar(Vector2 position)
    {
        var root = new Node2D
        {
            // position is in entityLayer local space (from GridToScreenCenter).
            Position = position,
            ZIndex = IMapRenderer.OverTheRoom,
        };

        var bg = new ColorRect
        {
            Color = BgColor,
            Material = Map.GameLook.Unlit,
            Size  = new Vector2(BarWidth, BarHeight),
            // Position is relative to root — (0,0) puts the bg flush with root.
            Position = Vector2.Zero,
        };

        var lost = new ColorRect { Color = LostColor, Material = Map.GameLook.Unlit, Size = new Vector2(BarWidth, BarHeight) };

        var fill = new ColorRect
        {
            Color = FillColor,
            Material = Map.GameLook.Unlit,
            Size  = new Vector2(BarWidth, BarHeight),
            Position = Vector2.Zero,
        };

        root.AddChild(bg);
        root.AddChild(lost);
        root.AddChild(fill);
        _entityLayer.AddChild(root);

        return new Bar { Root = root, Fill = fill, Lost = lost };
    }

    private void RemoveBar(int entityId)
    {
        if (_bars.Remove(entityId, out var entry))
            entry.Root.SafeFree();
    }
}
