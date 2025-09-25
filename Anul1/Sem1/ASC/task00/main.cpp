#include <bits/stdc++.h>

using namespace std;

ifstream fin("data00.txt");

// .data
const int MAX = 1024;
int mem[MAX];
int last = 0;

int O;
int n;
int id;
int dim;
int size;

void AfisareMemorie(){
    for( int i=0; i<=last; i++ ){
        int prim, ultim;
        if( mem[i] == 0 ) continue;

        prim = i;
        while( mem[i] == mem[i + 1] ) i++;
        ultim = i;
        cout << mem[i] << ": (" << prim << ", " << ultim << ")\n"; // %d : (%d, %d)
    }
}

int NrZero(int pos){
    int nr = 0;
    while( true ){
        if( pos > MAX || mem[pos] != 0 ) break;
        //cout << "flori\n";
        nr++;
        pos++;
    }
    return nr;
}

void ADD( int id, int dim ){
    int pos = -1;
    for( int i=0; i<=last + 1 && i < MAX; i++ ){
        if( mem[i] != 0 || NrZero(i) < dim ) continue;
        pos = i;
        break;
    }

    if( pos == -1 ) return;

    for( int i=0; i<dim; i++ )
            mem[i + pos] = id;

    last = max( last, pos + dim - 1 );
}

void GET( int id ){
    int i=0;
    int prim = 0, ultim = 0;
    for( i=0; i<=last; i++ ){
        if( mem[i] != id ) continue;
        prim = i;
        break;
    }
    for( i; i<=last; i++ ){
        if( mem[i] != id ) continue;
        ultim = i;
    }

    cout << "(" << prim << ", " << ultim << ")\n";
}

void DELETE( int id ){
    for( int i=0; i<=last; i++ ){
        if( mem[i] != id ) continue;
        mem[i] = 0;
    }
}

void DEFRAGMENTATION(){
    int pas = 0, aux;
    for( int i=0; i<=last; i++ ){
        if( mem[i] == 0 ){
            pas++;
        }
        else{
            aux = mem[i];
            mem[i] = 0;
            mem[i - pas] = aux;
        }
    }

    last -= pas;
}

int main()
{
    fin >> O;
    for( int i=0; i<O; i++ ){
        int task;
        fin >> task;

        if( task == 1 ){ // ADD
            fin >> n;
            for( int j=0; j<n; j++ ){
                fin >> id;
                fin >> size;
                dim = size / 8;
                if(size % 8) dim++;
                ADD(id, dim);
                cout << id << ": ";
                GET(id);
            }
            // AfisareMemorie();
        }

        if( task == 2 ){ // GET
            fin >> id;
            GET(id);
        }

        if( task == 3 ){ // DELETE
            fin >> id;
            DELETE(id);
            AfisareMemorie();
        }

        if( task == 4 ){ // DEFRAGMENTATION
            DEFRAGMENTATION();
            AfisareMemorie();
        }
    }
    return 0;
}
