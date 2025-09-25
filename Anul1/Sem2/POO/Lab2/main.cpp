#include <iostream>

using namespace std;

class Materie {
    int nr_note;
    float *note;
    float medie;

    public:
    Materie() {
        nr_note = 0;
        note = new float[30];
        medie = 0;
    }

    Materie(const int nr_note, float *note, const float medie) {
        this->nr_note = nr_note;
        this->note = note;
        this->medie = medie;
    }

    float GetMedie() {
        return medie / nr_note;
    }

    void AdaugaNota(const float nota) {
        this->note[this->nr_note] = nota;
        medie += nota;
        nr_note++;
    }
};

class Elev {
    string nume;
    string prenume;
    int numar_matricol;

    Materie mate;
    Materie romana;
    Materie info;

    public:
    Elev() = default;

    void GenerareMedii() {
        cout << mate.GetMedie() << " " << romana.GetMedie() << " " << info.GetMedie() << endl;
    }

    void GenerareMedieFinala() {
        cout << ( mate.GetMedie() + romana.GetMedie() + info.GetMedie() ) / 3 << endl;
    }
};

class catalog {

};

// TIP To <b>Run</b> code, press <shortcut actionId="Run"/> or
// click the <icon src="AllIcons.Actions.Execute"/> icon in the gutter.
int main() {
    return 0;
}

// TIP See CLion help at <a
// href="https://www.jetbrains.com/help/clion/">jetbrains.com/help/clion/</a>.
//  Also, you can try interactive lessons for CLion by selecting
//  'Help | Learn IDE Features' from the main menu.