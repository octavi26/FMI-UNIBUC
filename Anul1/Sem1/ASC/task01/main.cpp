#include <bits/stdc++.h>

using namespace std;

ifstream fin("data01.txt");

// .data
const int MAX = 8;
int mem[MAX * MAX];
int last = 0;

int O;
int n;
int id;
int dim;
int size;

void AFISARE(){
    for( int i=0; i<MAX; i++ ){
        for( int j=0; j<MAX; j++ )
            cout << mem[i * MAX + j] << " ";
        cout << "\n";
    }
}

void AfisareMemorie(){
    int prim_i, ultim_i, prim_j, ultim_j;
    for( int i=0; i<MAX; i++ ){
        for( int j=0; j<MAX; j++ ){
            if( mem[i * MAX + j] == 0 ) continue;

            prim_i = i; prim_j = j;
            while( mem[i * MAX + j] == mem[i * MAX + j + 1] ) j++;
            ultim_i = i; ultim_j = j;

            cout << mem[i * MAX + j] << ": ((" << prim_i << ", " << prim_j << "), ("; // %d : ((%d, %d), (%d, %d))
            cout << ultim_i << ", " << ultim_j << "))\n";
        }
    }
}

int NrZero(int pos){
    int nr = 0;
    int aux = mem[pos];
    if( pos % MAX == 0 ) pos++, nr++;
    while( true ){
        if( pos % MAX == 0 || mem[pos] != aux ) break;
        //cout << "flori\n";
        nr++;
        pos++;
    }
    return nr;
}

void ADD( int id, int dim ){
    int pos = -1;
    for( int i=0; i < MAX * MAX; i++ ){
        //if( mem[i] != 0 || NrZero(i) < dim ) continue;
        if( mem[i] != 0 ) continue;
        if( NrZero(i) < dim ) continue;
        pos = i;
        break;
    }

    if( pos == -1 ) return;

    for( int i=0; i<dim; i++ )
            mem[i + pos] = id;
}

void GET( int id ){
    int i=0, j=0;
    int prim_i = 0, ultim_i = 0, prim_j = 0, ultim_j = 0;
    for( i=0; i<MAX; i++ ){
        for( j=0; j<MAX; j++ ){
            if( mem[i * MAX + j] != id ) continue;
            prim_i = i;
            prim_j = j;
            break;
        }
    }

    for( i = 0; i<MAX; i++ ){
        for( j = 0; j<MAX; j++ ){
            if( mem[i * MAX + j] != id ) continue;
            ultim_i = i;
            ultim_j = j;
        }
    }

    cout << "(";
    cout << "(" << prim_i << ", " << prim_j << "), ";
    cout << "(" << ultim_i << ", " << ultim_j << ")";
    cout << ")\n";
}

void DELETE( int id ){
    for( int i=0; i < MAX * MAX; i++ ){
        if( mem[i] != id ) continue;
        mem[i] = 0;
    }
}

void DEFRAGMENTATION(){
    int pas, aux, space;
    space = 0;
    for( int i=0; i<MAX; i++ ){
        pas = space;
        for( int j=i * MAX; j<MAX * MAX; j++ ){
            //if( j % MAX == 0 && mem[j] == 0 && NrZero(j) == MAX ) break;
            if( mem[j] == 0 ) {pas++; continue;}
            if( NrZero(j) > space ) break;

            aux = mem[j];
            mem[j] = 0;
            mem[j - pas] = aux;
            space--;
        }

        pas = 0;
        for( int j=0; j<MAX; j++ ){
            if( mem[i * MAX + j] == 0 ){
                pas++;
            }
            else{
                aux = mem[i * MAX + j];
                mem[i * MAX + j] = 0;
                mem[i * MAX + j - pas] = aux;
            }
        }

        space = 0;
        for( int j=0; j<MAX; j++ ){
            if( mem[i * MAX + j] != 0 ) continue;
            space = NrZero(i * MAX + j);
            break;
        }
    }
}

void CONCRETE(){
    char filePath[256];
    fin >> filePath;

    for (const auto& file : directory_iterator(folderPath)) {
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
            ///AFISARE();
        }

        if( task == 2 ){ // GET
            fin >> id;
            GET(id);
        }

        if( task == 3 ){ // DELETE
            fin >> id;
            DELETE(id);
            AfisareMemorie();
            ///AFISARE();
        }

        if( task == 4 ){ // DEFRAGMENTATION
            DEFRAGMENTATION();
            AfisareMemorie();
            AFISARE();
        }

        if( task == 5 ){ // CONCRETE
            CONCRETE();
        }
        cout << "\n";
    }
    return 0;
}
