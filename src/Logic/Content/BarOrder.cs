namespace UnderWarden.Logic.Content;

/// <summary>
/// Where each thing lies on the bar: 7 places in the front row and up to two more rows that come out below it. It knows things by a name (the
/// item's type, or "boots" and "spirit") and not by the item, so that a potion that is used up and found again comes back to its place. What finds no place waits in the bag, and
/// takes the first one that comes free.
///
/// A place the player chose is kept from run to run. A place a thing merely fell into is kept for the run. A new thing never moves another.
/// </summary>
public sealed class BarOrder
{
    public const int Across = 7, Rows = 3, Places = Across * Rows;
    public const string Boots = "boots", Spirit = "spirit";

    private readonly Dictionary<string, int> _at = new();
    private readonly HashSet<string> _chosen = new();

    /// <summary>Which run the places are from.</summary>
    public int Run { get; private set; }
    /// <summary>How many rows are out below the front one, as the player left them.</summary>
    public int Out { get; set; }
    /// <summary>The player has had the rows out at least once, and needs no telling.</summary>
    public bool Known { get; set; }

    /// <summary>Another run: only what the player chose stays.</summary>
    public void Begin(int run)
    {
        if (run == Run) return;
        Run = run;
        Out = 0;
        foreach (var name in _at.Keys.Where(k => !_chosen.Contains(k)).ToList()) _at.Remove(name);
    }

    /// <summary>What lies in each place now (null is empty). `things` are in the order they were found.</summary>
    public string?[] Seat(IEnumerable<string> things)
    {
        var seats = new string?[Places];
        var here = things.Distinct().ToList();
        // First whoever was put somewhere by hand, then whoever has a place already, then the new ones.
        foreach (var name in here.OrderByDescending(_chosen.Contains))
            if (_at.TryGetValue(name, out int at) && seats[at] == null) seats[at] = name;
        foreach (var name in here)
        {
            if (Array.IndexOf(seats, name) >= 0) continue;
            int at = name switch { Boots when seats[0] == null => 0, Spirit when seats[Across] == null => Across, _ => Free(seats) };
            if (at < 0) break;
            seats[at] = name;
            _at[name] = at;
        }
        return seats;
    }

    /// <summary>The first empty place of the front row, but rather not one that is kept for a thing that has run out; then the rows behind.</summary>
    private int Free(string?[] seats)
    {
        var kept = _chosen.Where(_at.ContainsKey).Select(n => _at[n]).ToHashSet();
        for (int i = 0; i < Across; i++) if (seats[i] == null && !kept.Contains(i)) return i;
        return Array.IndexOf(seats, null);
    }

    /// <summary>Put what lies in one place into another. What lay there goes the other way.</summary>
    public void Move(string?[] seats, int from, int to)
    {
        if (from == to || seats[from] is not { } moved) return;
        var other = seats[to];
        (seats[from], seats[to]) = (other, moved);
        Choose(moved, to);
        if (other != null) Choose(other, from);

        void Choose(string name, int at) { _at[name] = at; _chosen.Add(name); }
    }

    public string Write() => $"run {Run} {Out} {(Known ? 1 : 0)}\n" + string.Concat(_at.OrderBy(p => p.Value).Select(p => $"{p.Value} {(_chosen.Contains(p.Key) ? 1 : 0)} {p.Key}\n"));

    /// <summary>Whatever can't be read is left out. An unreadable file is a bar in its first order and nothing worse.</summary>
    public static BarOrder Read(string text)
    {
        var order = new BarOrder();
        foreach (var line in text.Split('\n', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            var w = line.Split(' ');
            if (w[0] == "run") { if (w.Length == 4 && int.TryParse(w[1], out int run) && int.TryParse(w[2], out int rows)) (order.Run, order.Out, order.Known) = (run, Math.Clamp(rows, 0, Rows - 1), w[3] == "1"); }
            else if (w.Length == 3 && int.TryParse(w[0], out int at) && at is >= 0 and < Places) { order._at[w[2]] = at; if (w[1] == "1") order._chosen.Add(w[2]); }
        }
        return order;
    }

    /// <summary>The names the usable things in the bag go by, in the order they lie there. The second of a kind is "#1", and so on.</summary>
    public static List<(string Name, QuickSlotEntry Entry)> Name(Core.GameState state)
    {
        var seen = new Dictionary<string, int>();
        var named = new List<(string, QuickSlotEntry)>();
        foreach (var e in QuickSlotModel.Build(state))
        {
            var item = state.PlayerInventory?.FindFirst(i => i.Id == e.ItemId);
            string type = (item?.Get<ECS.ItemTag>()?.TypeId ?? item?.Name ?? "thing").Replace(' ', '_');
            int n = seen[type] = seen.GetValueOrDefault(type, -1) + 1;
            named.Add((n == 0 ? type : $"{type}#{n}", e));
        }
        return named;
    }
}
