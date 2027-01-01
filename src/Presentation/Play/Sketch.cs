using Godot;
using UnderWarden.Logic.Core;
using UnderWarden.Logic.ECS;

namespace UnderWarden.Presentation.Play;

/// <summary>A place to draw on that takes no taps.</summary>
internal partial class Sketch : Control
{
    public Action<Sketch>? Paint;
    public Sketch() => MouseFilter = MouseFilterEnum.Ignore;
    public override void _Draw() => Paint?.Invoke(this);
}

/// <summary>What Sasha has seen of the floor, drawn on nothing: small over the room, or large when the chart is taken out.</summary>
internal static class Charted
{
    public static void Draw(CanvasItem on, GameState state, Vector2 middle, Vector2 about, float dot, float radius, float alpha = 1)
    {
        var map = state.Map;
        int r = Mathf.CeilToInt(radius / dot), cx = Mathf.RoundToInt(about.X), cy = Mathf.RoundToInt(about.Y);
        void Spot(int x, int y, Color c, float grow = 0)
        {
            var d = new Vector2(x - about.X, y - about.Y) * dot;
            float a = Mathf.Clamp((radius - d.Length()) / (radius * .25f), 0, 1) * alpha;
            if (a <= 0) return;
            on.DrawRect(new Rect2((middle + d).Round() - new Vector2(grow, grow), new Vector2(dot + 2 * grow, dot + 2 * grow)), new Color(c, c.A * a));
        }
        for (int y = Math.Max(0, cy - r); y <= Math.Min(map.Height - 1, cy + r); y++)
            for (int x = Math.Max(0, cx - r); x <= Math.Min(map.Width - 1, cx + r); x++)
            {
                if (!map.IsExplored(x, y)) continue;
                bool now = map.IsVisible(x, y), floor = map.IsWalkable(x, y);
                var kind = map.GetTileKind(x, y);
                Spot(x, y, kind is TileKind.StairDown or TileKind.StairUp ? Ink.Sky : kind is TileKind.Door or TileKind.LockedDoor ? new Color(Ink.Brass, .9f)
                    : floor ? new Color("8a7a60", now ? .95f : .55f) : new Color("3a342c", now ? .9f : .7f));
            }
        foreach (var i in state.FloorItems) if (map.IsVisible(i.X, i.Y)) Spot(i.X, i.Y, new Color("ffd070"));
        foreach (var m in state.AliveMonsters) if (map.IsVisible(m.X, m.Y)) Spot(m.X, m.Y, new Color("ff5a44"), 1);
        Spot(state.ControlledEntity.X, state.ControlledEntity.Y, Colors.White, 2);
    }
}

/// <summary>The chart, held up. Any tap puts it away.</summary>
internal sealed partial class ChartSheet : Control
{
    private GameState? _state;
    private Spring _open = new(0);

    public ChartSheet() { Visible = false; MouseFilter = MouseFilterEnum.Stop; SetAnchorsPreset(LayoutPreset.FullRect); }

    public void Unroll(GameState state) { _state = state; _open.To = 1; Visible = true; SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect); }

    public override void _GuiInput(InputEvent @event)
    {
        if (@event is InputEventMouseButton { Pressed: false } or InputEventScreenTouch { Pressed: false }) { _open.To = 0; }
        AcceptEvent();
    }

    public override void _Process(double delta)
    {
        if (!Visible) return;
        _open.Step(delta, 20, _open.To > .5f ? .7f : 1);
        if (_open.To < .5f && _open.At < .03f) Visible = false;
        QueueRedraw();
    }

    public override void _Draw()
    {
        if (_state == null) return;
        float s = Mathf.Clamp(_open.At, 0, 1.1f);
        DrawRect(new Rect2(Vector2.Zero, Size), new Color(Ink.Black, .82f * Mathf.Min(1, s)));
        var map = _state.Map;
        int x0 = map.Width, y0 = map.Height, x1 = 0, y1 = 0;
        for (int y = 0; y < map.Height; y++) for (int x = 0; x < map.Width; x++) if (map.IsExplored(x, y)) { x0 = Math.Min(x0, x); x1 = Math.Max(x1, x); y0 = Math.Min(y0, y); y1 = Math.Max(y1, y); }
        if (x1 < x0) return;
        float dot = Mathf.Clamp(Mathf.Floor(Mathf.Min((Size.X - 60) / (x1 - x0 + 1), (Size.Y - 260) / (y1 - y0 + 1))), 3, 14);
        Charted.Draw(this, _state, Size / 2, new Vector2((x0 + x1) / 2f, (y0 + y1) / 2f), dot * s, 2000, Mathf.Min(1, s));
        this.Write($"Floor {_state.CurrentDepth}", new Vector2(Size.X / 2, 90), new Color(Ink.Bone, Mathf.Min(1, s)), Ink.Big, Ink.Side.Middle);
    }
}
