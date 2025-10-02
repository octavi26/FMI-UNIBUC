#include <bits/stdc++.h>
#define N 16008

using namespace std;

ifstream fin("asmin.in");
ofstream fout("asmin.out");

int n, k;
int r[N];
vector<vector<int> > g;

void read() {
    int i, x, y;
    fin >> n >> k;
    g.resize(n+1);
    for (i = 1; i < n; i++) {
        fin >> x >> y;
        g[x].push_back(y);
        g[y].push_back(x);
    }
    for (i = 1; i <= n; i++)
        fin >> r[i];
}

vector<int> f;
vector<int> viz;
vector<int> S;
int solve() {
    int s = 0;
    f.resize(n+1);
    viz.resize(n+1);
    S.resize(n+1);
    queue<int> q;
    f[1] = r[1] % k;
    s += f[1];
    S[1] = f[1];
    viz[1] = 1;
    q.push(1);

    while (!q.empty()) {
        int nod = q.front(); q.pop();
        for (auto son : g[nod]) if (!viz[son]) {
            viz[son] = 1;
            q.push(son);
            f[son] = (k + r[son] - S[nod]) % k;
            S[son] = (S[nod] + f[son]) % k;
            s += f[son];
        }
    }

    return s;
}

void reroot(int nod, int& mn, int s) {
    viz[nod] = 1;
    for (auto son : g[nod]) if (!viz[son]) {
        int S = s - f[son] + r[son] - f[nod] + (k - r[son] + r[nod]) % k;
        int fson = f[son], fnod = f[nod];
        f[son] = r[son];
        f[nod] = (k - r[son] + r[nod]) % k;
        if (S < mn) mn = S;

        reroot(son, mn, S);

        f[son] = fson;
        f[nod] = fnod;
        s = S;
    }
}

int main()
{
    read();
    int mn = solve();
    reroot(1, mn, mn);
    fout << mn;
    return 0;
}