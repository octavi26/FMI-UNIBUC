#include <bits/stdc++.h>
#define N 200008

std::ifstream fin("maxq.in");
std::ofstream fout("maxq.out");

int n, m;
int v[N];

struct Node {
    long long s;
    long long st, dr;
    long long max;
} aib[4 * N], sol;

void CalculateNode(int nod) {
    aib[nod].s = aib[nod<<1].s + aib[nod<<1|1].s;
    aib[nod].st = std::max(aib[nod<<1].st, aib[nod<<1].s + aib[nod<<1|1].st);
    aib[nod].dr = std::max(aib[nod<<1].dr + aib[nod<<1|1].s, aib[nod<<1|1].dr);
    aib[nod].max = std::max({aib[nod<<1].max, aib[nod<<1|1].max, aib[nod<<1].dr + aib[nod<<1|1].st, aib[nod].st, aib[nod].dr});
}

void Initialize(int nod, int st, int dr) {
    if (st == dr) {
        aib[nod] = {v[st], v[st], v[st], v[st]};
        return;
    }

    int mid = (st + dr) / 2;
    Initialize(nod<<1, st, mid);
    Initialize(nod<<1|1, mid+1, dr);
    CalculateNode(nod);
}

void Update(int nod, int st, int dr, int poz) {
    if (st == dr) {
        aib[nod] = {v[st], v[st], v[st], v[st]};
        return;
    }

    int mid = (st + dr) / 2;
    if (poz <= mid)
        Update(nod<<1, st, mid, poz);
    else
        Update(nod<<1|1, mid+1, dr, poz);
    CalculateNode(nod);
}

Node Merge(Node left, Node right) {
    Node res;
    res.s = left.s + right.s;
    res.st = std::max(left.st, left.s + right.st);
    res.dr = std::max(right.dr, left.dr + right.s);
    res.max = std::max({left.max, right.max, left.dr + right.st, res.st, res.dr});
    return res;
}

void Query(int nod, int st, int dr, int a, int b) {
    if (b < st || dr < a)
        return;

    if (a <= st && dr <= b) {
        sol = Merge(sol, aib[nod]);
        return;
    }

    int mid = (st + dr) / 2;
    if (a <= mid)
        Query(nod<<1, st, mid, a, b);
    if (mid < b)
        Query(nod<<1|1, mid+1, dr, a, b);
}

void Citire() {
    fin >> n;
    for (int i = 1; i <= n; ++i)
        fin >> v[i];
    Initialize(1, 1, n);
}

void Rezolvare() {
    fin >> m;
    int task;
    int a, b, i, p;
    while (m--) {
        fin >> task;
        if (task == 0) {
            fin >> i >> p;
            v[i + 1] = p;
            Update(1, 1, n, i + 1);
        }
        if (task == 1) {
            fin >> a >> b;
            sol = {0, 0, 0, 0};
            Query(1, 1, n, a + 1, b + 1);
            fout << sol.max << "\n";
        }
    }
}

int main() {
    Citire();
    Rezolvare();
    return 0;
}