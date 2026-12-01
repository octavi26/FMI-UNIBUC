m = 0
n = 0
edges = 0
g = []
viz = {}
sol = []

def Citire():
    m, n = [int(x) for x in input().split()]
    n = [[] for i in range(n + 1)]
    for _ in range(m):
        x, y = [int(x) for x in input().split()]
        g[x].append(y)
        g[y].append(x)
        viz[(x, y)] = False
        viz[(y, x)] = False

def DFS(x):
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
    Citire()
    DFS(1)

    for i in range(len(sol) - 1):
        print(sol[i], sol[i + 1])
