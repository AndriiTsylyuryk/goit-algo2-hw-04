from collections import deque, defaultdict


class Graph:
    def __init__(self):
        self.graph = defaultdict(dict)

    def add_edge(self, u, v, capacity):
        self.graph[u][v] = capacity
        self.graph[v][u] = 0

    def bfs(self, source, sink, parent):
        visited = set([source])
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in self.graph[u]:
                if v not in visited and self.graph[u][v] > 0:
                    visited.add(v)
                    parent[v] = u
                    if v == sink:
                        return True
                    queue.append(v)
        return False

    def edmonds_karp(self, source, sink):
        parent = {}
        max_flow = 0

        while self.bfs(source, sink, parent):
            path_flow = float("Inf")
            v = sink
            while v != source:
                u = parent[v]
                path_flow = min(path_flow, self.graph[u][v])
                v = u

            v = sink
            while v != source:
                u = parent[v]
                self.graph[u][v] -= path_flow
                self.graph[v][u] += path_flow
                v = u

            max_flow += path_flow
            parent = {}

        return max_flow


def build_logistics_network():
    g = Graph()

    source = "Source"
    sink = "Sink"

    terminals = ["Terminal 1", "Terminal 2"]
    stores = [f"Store {i}" for i in range(1, 15)]

    for t in terminals:
        g.add_edge(source, t, float("Inf"))

    for s in stores:
        g.add_edge(s, sink, float("Inf"))

    edges = [
        ("Terminal 1", "Warehouse 1", 25),
        ("Terminal 1", "Warehouse 2", 20),
        ("Terminal 1", "Warehouse 3", 15),
        ("Terminal 2", "Warehouse 3", 15),
        ("Terminal 2", "Warehouse 4", 30),
        ("Terminal 2", "Warehouse 2", 10),
        ("Warehouse 1", "Store 1", 15),
        ("Warehouse 1", "Store 2", 10),
        ("Warehouse 1", "Store 3", 20),
        ("Warehouse 2", "Store 4", 15),
        ("Warehouse 2", "Store 5", 10),
        ("Warehouse 2", "Store 6", 25),
        ("Warehouse 3", "Store 7", 20),
        ("Warehouse 3", "Store 8", 15),
        ("Warehouse 3", "Store 9", 10),
        ("Warehouse 4", "Store 10", 20),
        ("Warehouse 4", "Store 11", 10),
        ("Warehouse 4", "Store 12", 15),
        ("Warehouse 4", "Store 13", 5),
        ("Warehouse 4", "Store 14", 10),
    ]

    for u, v, cap in edges:
        g.add_edge(u, v, cap)

    return g, source, sink


def compute_terminal_store_flows():
    flow_graph, source, sink = build_logistics_network()
    max_flow = flow_graph.edmonds_karp(source, sink)

    terminal_to_warehouses = [
        ("Terminal 1", "Warehouse 1", 25),
        ("Terminal 1", "Warehouse 2", 20),
        ("Terminal 1", "Warehouse 3", 15),
        ("Terminal 2", "Warehouse 3", 15),
        ("Terminal 2", "Warehouse 4", 30),
        ("Terminal 2", "Warehouse 2", 10),
    ]

    warehouse_to_stores = {
        "Warehouse 1": [("Store 1", 15), ("Store 2", 10), ("Store 3", 20)],
        "Warehouse 2": [("Store 4", 15), ("Store 5", 10), ("Store 6", 25)],
        "Warehouse 3": [("Store 7", 20), ("Store 8", 15), ("Store 9", 10)],
        "Warehouse 4": [("Store 10", 20), ("Store 11", 10), ("Store 12", 15), ("Store 13", 5), ("Store 14", 10)],
    }

    flow_to_warehouse = {}
    for t, wh, cap in terminal_to_warehouses:
        residual = flow_graph.graph[t][wh]
        flow_to_warehouse[(t, wh)] = cap - residual

    flow_from_warehouse = {}
    for wh, store_list in warehouse_to_stores.items():
        for store, cap in store_list:
            residual = flow_graph.graph[wh][store]
            flow_from_warehouse[(wh, store)] = cap - residual

    terminal_store_flow = defaultdict(lambda: defaultdict(int))

    for wh, store_list in warehouse_to_stores.items():
        terminals_feeding = [(t, flow_to_warehouse[(t, wh)])
                             for t in ["Terminal 1", "Terminal 2"]
                             if (t, wh) in flow_to_warehouse and flow_to_warehouse[(t, wh)] > 0]
        total_to_wh = sum(f for _, f in terminals_feeding)

        if total_to_wh == 0:
            continue

        for store, _ in store_list:
            store_flow = flow_from_warehouse[(wh, store)]
            if store_flow == 0:
                continue

            allocated = 0
            for idx, (t, tw_flow) in enumerate(terminals_feeding):
                if idx == len(terminals_feeding) - 1:
                    share = store_flow - allocated
                else:
                    share = (tw_flow * store_flow) // total_to_wh
                    allocated += share
                terminal_store_flow[t][store] += share

    return terminal_store_flow, max_flow


def print_step_by_step():
    print("Step-by-step calculation of maximum flow using Edmonds-Karp:")
    print("=" * 70)

    print("\nNetwork structure:")
    print("- 2 Terminals (sources of goods)")
    print("- 4 Warehouses (intermediate storage)")
    print("- 14 Stores (consumers)")
    print("- Source -> Terminals -> Warehouses -> Stores -> Sink")
    print()

    print("Edges and capacities:")
    edges_text = [
        "Terminal 1 -> Warehouse 1 (25), Warehouse 2 (20), Warehouse 3 (15)",
        "Terminal 2 -> Warehouse 3 (15), Warehouse 4 (30), Warehouse 2 (10)",
        "Warehouse 1 -> Store 1 (15), Store 2 (10), Store 3 (20)",
        "Warehouse 2 -> Store 4 (15), Store 5 (10), Store 6 (25)",
        "Warehouse 3 -> Store 7 (20), Store 8 (15), Store 9 (10)",
        "Warehouse 4 -> Store 10 (20), Store 11 (10), Store 12 (15), Store 13 (5), Store 14 (10)",
    ]
    for e in edges_text:
        print(f"  {e}")

    print("\nTotal supply capacity from terminals to warehouses:")
    print("  Terminal 1: 25 + 20 + 15 = 60 units")
    print("  Terminal 2: 15 + 30 + 10 = 55 units")
    print("  Total: 115 units")

    print("\nTotal demand from stores:")
    total_demand = 15+10+20+15+10+25+20+15+10+20+10+15+5+10
    print(f"  Sum of all store capacities: {total_demand} units")

    print("\nSince total supply (115) < total demand (200),")
    print("the maximum flow is limited by supply to 115 units.")

    print("\nAlgorithm logic:")
    print("1. BFS finds shortest augmenting path from Source to Sink")
    print("2. Each path's bottleneck capacity is added to the flow")
    print("3. Residual capacities are updated (forward -= flow, backward += flow)")
    print("4. Process repeats until no augmenting path exists")
    print("5. The algorithm terminates with the maximum possible flow")

    print("\nFlow distribution logic:")
    print("- Warehouse 1 receives 25 units (all from Terminal 1)")
    print("  -> Distributed to Store 1 (15) and Store 2 (10), Store 3 gets 0")
    print("- Warehouse 2 receives 30 units (20 from T1, 10 from T2)")
    print("  -> Distributed to Store 4 (15), Store 5 (10), Store 6 (5)")
    print("     (proportionally: 2/3 from T1, 1/3 from T2)")
    print("- Warehouse 3 receives 30 units (15 from T1, 15 from T2)")
    print("  -> Distributed to Store 7 (20), Store 8 (10)")
    print("     (proportionally: 1/2 from T1, 1/2 from T2)")
    print("- Warehouse 4 receives 30 units (all from Terminal 2)")
    print("  -> Distributed to Store 10 (20) and Store 11 (10)")


def main():
    terminal_store_flow, max_flow = compute_terminal_store_flows()

    print("=" * 70)
    print("TASK 1: LOGISTICS NETWORK FLOW MODELING")
    print("=" * 70)
    print(f"\nMaximum flow in the network: {max_flow} units\n")

    print("Flow results between terminals and stores:")
    print("-" * 55)
    print(f"{'Terminal':<15} {'Store':<15} {'Actual Flow':<15}")
    print("-" * 55)

    total_by_terminal = defaultdict(int)
    for terminal in ["Terminal 1", "Terminal 2"]:
        for store_num in range(1, 15):
            store = f"Store {store_num}"
            flow = terminal_store_flow[terminal].get(store, 0)
            if flow > 0:
                print(f"{terminal:<15} {store:<15} {flow:<15}")
                total_by_terminal[terminal] += flow

    print("-" * 55)
    for t, total in total_by_terminal.items():
        print(f"{t:<15} {'Total':<15} {total:<15}")
    print(f"{'':<15} {'Overall Total':<15} {max_flow:<15}")
    print("-" * 55)

    print()
    print("=" * 70)
    print("ANALYSIS OF RESULTS")
    print("=" * 70)

    print()
    print("Q1: Which terminals provide the largest flow of goods to stores?")
    sorted_terminals = sorted(total_by_terminal.items(), key=lambda x: x[1], reverse=True)
    for t, total in sorted_terminals:
        print(f"   {t}: {total} units")
    best = sorted_terminals[0]
    print(f"   => {best[0]} provides the largest flow ({best[1]} units).")

    print()
    print("Q2: Which routes have the lowest throughput and how does it affect total flow?")
    print("   Routes with lowest capacity (10-15 units):")
    print("   - Terminal 2 -> Warehouse 2: 10 units")
    print("   - Terminal 1 -> Warehouse 3: 15 units")
    print("   - Terminal 2 -> Warehouse 3: 15 units")
    print("   These routes limit how much flow can reach certain stores.")
    print("   Terminal 2 -> Warehouse 2 (10 units) is the most restrictive")

    print()
    print("Q3: Which stores received the least goods and can supply be increased?")
    store_totals = defaultdict(int)
    for terminal in ["Terminal 1", "Terminal 2"]:
        for store_num in range(1, 15):
            store = f"Store {store_num}"
            store_totals[store] += terminal_store_flow[terminal].get(store, 0)

    sorted_stores = sorted(store_totals.items(), key=lambda x: x[1])
    print("   Stores with lowest received flow:")
    for store, flow in sorted_stores[:6]:
        print(f"   - {store}: {flow} units")
    print("   Supply can be increased by raising capacities on:")
    print("   - Warehouse 1 -> Store 3 (currently 20, but W1 is saturated)")
    print("   - Warehouse 4 -> Stores 12-14 (currently 15, 5, 10 but W4 is saturated)")

    print()
    print("Q4: Are there bottlenecks that can be eliminated to improve efficiency?")
    print("   Key bottlenecks:")
    print("   1. Warehouse 4 depends solely on Terminal 2 (30 units)")
    print("   2. Terminal 2 -> Warehouse 2 (10 units) - very limited")
    print("   3. Warehouse 1 maxes out at 25 units, leaving Store 3 unserved")
    print("   Improvements:")
    print("   - Add direct link Terminal 1 -> Warehouse 4")
    print("   - Increase Terminal 2 -> Warehouse 2 capacity")
    print("   - Add Warehouse 5 or redistribute store connections")

    print()
    print("=" * 70)
    print("CONCLUSIONS")
    print("=" * 70)
    print(f"The Edmonds-Karp algorithm computes max flow = {max_flow} units.")
    print("The network is supply-limited (total terminal capacity = 115 units)")
    print("vs total store demand (200 units). To increase flow, add more")
    print("terminal-to-warehouse capacity or add new terminals/warehouses.")

    print()
    print_step_by_step()


if __name__ == "__main__":
    main()
