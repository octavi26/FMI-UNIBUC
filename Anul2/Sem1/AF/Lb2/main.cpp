#include <bits/stdc++.h>
#define N 100000

using namespace std;

ifstream fin("data.in");
ofstream fout("data.out");

int n, m;
vector<int> g[N];
int viz[N], t[N];
int solErase, cc;

void read() {
    int i, x, y;
    fin >> n >> m;
    for (i = 0; i < n; i++) {
        fin >> x >> y;
        g[x].push_back(y);
        g[y].push_back(x);
    }
}

void dfs(int nod) {
    viz[nod] = 1;
    for (auto son : g[nod])
        if (!viz[son])
            dfs(son),
            t[son] = nod;
        else if (t[nod] != son)
            solErase++;
}

void DFS() {

}

int main() {
    return 0;
}