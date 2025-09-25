#include<bits/stdc++.h>
#define N 1000008

std::ifstream fin("bleach.in");
std::ofstream fout("bleach.out");

int n, k;
std::priority_queue<int> Q;

void Citire() {
    fin >> n >> k;
    for ( int i = 1 ; i <= k ; ++ i ) {
        int x;
        fin >> x;
        Q.push(-x);
    }
}

void Rezolvare() {
    long long putereInitiala = 0;
    long long putereActuala = 0;

    int i = k + 1;
    while (!Q.empty()) {
        if (i <= n) {
            int x;
            fin >> x;
            Q.push(-x);
            i++;
        }

        int putere = -Q.top();
        Q.pop();

        if (putereActuala < putere)
            putereInitiala += (putere * 1LL - putereActuala),
            putereActuala = putere * 2LL;
        else
            putereActuala += putere * 1LL;
    }

    fout << putereInitiala;
}

int main() {
    Citire();
    Rezolvare();
    return 0;
}