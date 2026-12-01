#include <iostream>
#include <fstream>
#define N 104

using namespace std;

ifstream fin("data.in");

int n, m, X;
int M[N][N];

void Citire() {
    int x, y;
    fin >> n >> m >> X;
    for (int i = 0; i < m; i++) {
        cin >> x >> y;
        M[x][y] = 1;
        M[y][x] = 1;
    }
}

int main() {
}