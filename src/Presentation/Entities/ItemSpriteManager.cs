using UnderWarden.Logic.Combat;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;
using UnderWarden.Logic.Content;
using UnderWarden.Presentation.Map;
using Godot;

namespace UnderWarden.Presentation.Entities;

/// <summary>
/// Manages floor sprites for items sitting on dungeon tiles.
///
/// Sprite selection priority:
///   1. KeyItemComponent → the tileset's "key", or the old world_24x24 key (tile 5039), with lock color tint
///   2. ItemTag.TypeId → SpriteMapping.GetItemSpritePath() (primary path)
///   3. item.Name.ToLower().Replace(' ', '_') → SpriteMapping (legacy fallback, GD.PrintErr fires)
///   4. A tied bundle if neither lookup finds a sprite.
///
/// Items are FOV-gated — only shown when their tile is currently visible.
/// Call RemoveItem when the player picks up an item to free its sprite node.
/// </summary>
public sealed class ItemSpriteManager
{
    // A tied bundle: there is something here, and nobody has drawn it yet. Used when no sprite is registered for an item.
    private const string FallbackTilePath = "res://src/Presentation/assets/cast/items/bundle.png";

    private readonly Node2D _parent;
    private readonly SpriteMapping _spriteMapping;
    private readonly IMapRenderer _renderer;
    private readonly TileThemeConfig? _tileThemeConfig;
    private readonly Dictionary<int, Sprite2D> _sprites = new();

    /// <summary>
    /// Cached reference to the current game state. Used by ResolveItemSpritePath to look up
    /// identification state when creating sprites. Updated on Initialize() and when sprites
    /// are refreshed after identification events.
    /// </summary>
    private GameState? _lastState;

    /// <param name="tileThemeConfig">
    /// Optional TileThemeConfig used to resolve world-sprite item paths (e.g. key items
    /// that use tile IDs from world_24x24 rather than the items_16x16 tileset).
    /// </param>
    public ItemSpriteManager(Node2D itemLayerNode, SpriteMapping spriteMapping, IMapRenderer renderer,
        TileThemeConfig? tileThemeConfig = null)
    {
        _parent = itemLayerNode;
        _spriteMapping = spriteMapping;
        _renderer = renderer;
        _tileThemeConfig = tileThemeConfig;
    }

    /// <summary>Number of live item floor sprites. Useful for debug overlay.</summary>
    public int SpriteCount => _sprites.Count;

    /// <summary>The picture of one that lies on the floor, or null.</summary>
    public Sprite2D? GetSprite(int itemId) => _sprites.GetValueOrDefault(itemId);

    /// <summary>
    /// Create sprites for all floor items in the game state.
    /// Call once when a floor is loaded.
    /// </summary>
    public void Initialize(GameState state)
    {
        _lastState = state;
        foreach (var item in state.FloorItems)
            CreateSprite(item);
    }

    /// <summary>
    /// Apply FOV visibility to item sprites. Call after each turn's FOV recompute.
    /// </summary>
    public void UpdateVisibility(GameState state)
    {
        foreach (var (itemId, sprite) in _sprites)
        {
            var item = state.FloorItems.FirstOrDefault(i => i.Id == itemId);
            sprite.Visible = item != null && state.Map.IsVisible(item.X, item.Y);
        }
    }

    /// <summary>Remove the sprite for a picked-up item.</summary>
    public void RemoveItem(int itemId)
    {
        if (_sprites.Remove(itemId, out var sprite))
            sprite.SafeFree();
    }

    /// <summary>
    /// Re-resolve textures for all floor item sprites after an identification event.
    /// When a potion/scroll/wand type is identified, its mystery sprite should flip to the
    /// true sprite on all floor items of that type.
    /// </summary>
    public void RefreshIdentifiedSprites(GameState state)
    {
        _lastState = state;
        foreach (var item in state.FloorItems)
        {
            if (!_sprites.TryGetValue(item.Id, out var sprite)) continue;

            var newPath = ResolveItemSpritePath(item, state);
            if (newPath == null) continue;

            var newTexture = GD.Load<Texture2D>(newPath);
            if (newTexture == null || newTexture == sprite.Texture) continue;

            sprite.Texture  = newTexture;
            sprite.Modulate = Colors.White;
            ContactShade.Attach(sprite);
        }
    }

    public void CreateSprite(Entity item)
    {
        string? itemPath = ResolveItemSpritePath(item);
        Texture2D? texture = null;

        if (itemPath != null)
            texture = GD.Load<Texture2D>(itemPath);

        if (texture == null)
        {
            texture = GD.Load<Texture2D>(FallbackTilePath);
            if (texture == null)
            {
                GD.PrintErr($"ItemSpriteManager: no texture found for item '{item.Name}'");
                return;
            }
        }

        // Key items use the lock color tint so the floor sprite matches the locked chest color.
        Color modulate = Colors.White;
        var keyComp = item.Get<KeyItemComponent>();
        if (keyComp != null)
            modulate = DungeonRenderer.GetLockColor(keyComp.LockColorId);

        // Sprites are 48×48; tile bounding box is 32×48.
        // GridToScreenCenter = tile top-left + (16, 24) = horizontal center, vertical center.
        // Centered=true + no offset → sprite center at tile center → perfect alignment.
        var screenPos = _renderer.GridToScreenCenter(item.X, item.Y);

        var sprite = new Sprite2D
        {
            Texture = texture,
            Position = screenPos,
            Centered = true,
            // Items sit on the floor — above the tile but below standing entities
            ZIndex = _renderer.GetTileSortOrder(item.X, item.Y) + 1,
            TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
            Modulate = modulate,
            Visible = false, // Hidden until FOV reveals tile
        };

        ContactShade.Attach(sprite);
        _parent.AddChild(sprite);
        _parent.MoveChild(sprite, 0);      // same depth as whoever stands on it, so the first in line is behind: a dropped ring lies under the troll
        _sprites[item.Id] = sprite;
    }

    /// <summary>
    /// Resolve the sprite resource path for an item entity.
    ///
    /// Key items (KeyItemComponent): the tileset's "key". The old tilesets have none, and take the world_24x24 key via
    ///   TileThemeConfig.
    ///
    /// Identification-aware: what you haven't worked out yet shows one picture for its whole category: a tagged bottle, a scroll in
    /// strange writing, a plain wand, a tagged ring.
    ///
    /// Primary: ItemTag.TypeId → mystery sprite (unidentified) or true sprite (identified).
    /// Fallback: name-based key derivation for items without ItemTag.
    /// </summary>
    private string? ResolveItemSpritePath(Entity item, GameState? state = null)
    {
        if (item.Get<KeyItemComponent>() != null && (_spriteMapping.GetItemSpritePath("key") ?? _tileThemeConfig?.GetTexturePath(5039)) is { } key)
            return key;

        var registry = state?.IdentificationRegistry;
        var pool     = state?.AppearancePool;

        // Use ItemDisplay helper which handles identification state
        var spriteKey = ItemDisplay.GetSpriteKey(item, registry, pool);
        var path = _spriteMapping.GetItemSpritePath(spriteKey);

        // If mystery sprite key doesn't resolve (tileset might not have it), fall back to TypeId
        if (path == null)
        {
            var tag = item.Get<ItemTag>();
            if (tag != null)
                path = _spriteMapping.GetItemSpritePath(tag.TypeId);
        }

        if (path == null)
        {
            GD.PrintErr($"[ItemSpriteManager] Item '{item.Name}' (id={item.Id}) has no sprite — check tileset YAML.");
        }

        return path;
    }

    /// <summary>Legacy overload used by CreateSprite (called before state is always available).</summary>
    private string? ResolveItemSpritePath(Entity item)
        => ResolveItemSpritePath(item, _lastState);
}
