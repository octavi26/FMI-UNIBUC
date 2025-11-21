#include <bits/stdc++.h>
#define N 200008

using namespace std;

ifstream fin("cablaj.in");
ofstream fout("cablaj.out");

int n;
pair<int, int> g[N];
set< pair<double, int> > q;
double v[N];
bool viz[N];

void Citire()
{
    int i;
    int x, y, c;
    fin >> n;
    for( i=1; i<=n; i++ )
    {
        fin >> x >> y;
        g[i] = {x, y};
    }
}

int sol[N];

double dist(int i, int j) {
    double dx = g[j].first - g[i].first;
    double dy = g[j].second - g[i].second;
    return sqrt(dx * dx + dy * dy);
}

void Rezolvare()
{
    for( int i=1; i<=n; i++ )
        v[i] = 1e9;

    double s = 0;
    v[1] = 0;
    q.insert( {0, 1} );
    while( !q.empty() )
    {
        int nod = q.begin()->second;
        s += q.begin()->first;
        q.erase(q.begin());
        viz[nod] = 1;

        for( int e = 1; e <= n; e++ ) if (e != nod)
        {
            if( !viz[e] && dist(nod, e) < v[e] )
            {
                if( v[e] != 1e9 )
                    q.erase(q.find({v[e], e}));
                v[e] = dist(nod, e);
                q.insert({v[e], e});
                // sol[e] = nod;
            }
        }
    }
    fout << fixed << setprecision(6) << s;
    // fout << n - 1 << "\n";
    // for( int i=1; i<=n; i++ )
    //     if( sol[i] != 0 )
    //         fout << sol[i] << " " << i << "\n";
}

int main()
{
    Citire();
    // fin >> n;
    // cout << n;
    Rezolvare();
    return 0;
}