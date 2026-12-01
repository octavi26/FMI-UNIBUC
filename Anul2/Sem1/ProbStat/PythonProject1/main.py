edges = 0

def DFS(x):
    global edges
    remaining_edges = False;
    for nod in g[x]:
        if viz[(x, nod)]:
            continue
        edges += 1
        remaining_edges = True
        viz[(x, nod)] = True
        viz[(nod, x)] = True

        if not DFS(nod):
            viz[(x, nod)] = False
            viz[(nod, x)] = False
            edges -= 1
            remaining_edges = False

    if not remaining_edges and edges != m:
        return False
    sol.append(x);
    return True


if __name__ == "__main__":
    viz = {}
    sol = []
    n, m = [int(x) for x in input().split()]
    g = [[] for _ in range(n + 1)]
    for _ in range(m):
        x, y = [int(x) for x in input().split()]
        g[x].append(y)
        g[y].append(x)
        viz[(x, y)] = False
        viz[(y, x)] = False

    DFS(1)

    for i in range(len(sol) - 1):
        print(sol[i], sol[i + 1])
