#include<iostream>
#include<vector>>
#include<string>

class Artefact {
private:
    int id = global_id;
    static int global_id;
    std::string name;
    std::string date;
    int pret;

public:
    Artefact() {
        global_id++;
    }
    Artefact(std::string name, std::string date, int pret) : name(name), date(date), pret(pret) {
        global_id++;
    }

    virtual void read(std::istream& in) {
        std::cout << "Name: ";
        in >> name;
        std::cout << "Date: ";
        in >> date;
        std::cout << "Pret: ";
        in >> pret;
    }

    virtual void print(std::ostream& out) const {
        out << "Name: " << name << "\n";
        out << "Date: " << date << "\n";
        out << "Pret: " << pret << "\n";
    }

    friend std::istream& operator>>(std::istream& in, Artefact& artefact) {
        artefact.read(in);
        return in;
    }

    friend std::ostream& operator<<(std::ostream& out, const Artefact& artefact) {
        artefact.print(out);
        return out;
    }

    virtual bool Colectibilitate() = 0;

    int GetPret() {
        return pret;
    }
};

class ArtefactIstoric : public Artefact {
    std::vector<std::string> persoane;

public:
    ArtefactIstoric(std::string name, std::string date, int pret, std::vector<std::string> persoane) : Artefact(name, date, pret), persoane(persoane) {}

    void read(std::istream& in) {
        Artefact::read(in);
        std::cout << "Numar Persoane: ";
        int n;
        in >> n;
        for (int i = 0; i < n; i++) {
            std::string persoana;
            std::cout << "Persoana " << i + 1 << ": ";
            in >> persoana;
            persoane.push_back(persoana);
        }
    }

    void print(std::ostream& out) {
        Artefact::print(out);
        for (int i = 0; i < persoane.size(); i++) {
            std::cout << persoane[i] << ", ";
        }
        std::cout << "\n";
    }

    bool Colectibilitate() {
        return persoane.size() >= 3;
    }
};

class ArtefactArtisitc : public Artefact {
    std::string tip;
    std::string material;

public:
    ArtefactArtisitc(std::string name, std::string date, int pret, std::string tip, std::string material) : Artefact(name, date, pret), tip(tip), material(material) {}

    void read(std::istream& in) {
        Artefact::read(in);
        std::cout << "Tip: ";
        in >> tip;
        std::cout << "Material: ";
        in >> material;
    }

    void print(std::ostream& out) {
        Artefact::print(out);
        std::cout << "Tip: " << tip << "\n";
        std::cout << "Material: " << material << "\n";
    }

    bool Colectibilitate() {
        return material == "ulei" || material == "marmura";
    }
};

class ArtefactPretios : public Artefact {
    std::string designer;
    int greutate;

public:
    ArtefactPretios(std::string name, std::string date, int pret, std::string designer, int greutate) : Artefact(name, date, pret), designer(designer), greutate(greutate) {}

    void read(std::istream& in) {
        Artefact::read(in);
        std::cout << "Designer: ";
        in >> designer;
        std::cout << "Greutate: ";
        in >> greutate;
    }

    void print(std::ostream& out) {
        Artefact::print(out);
        std::cout << "Designer: " << designer << "\n";
        std::cout << "Greutate: " << greutate << "\n";
    }

    bool Colectibilitate() {
        return greutate >= 250;
    }
};

int Artefact::global_id = 0;

enum TipArtefact {
    ISTORIC = "istoric",
    ARTISITIC = "artisitic",
    PRETIOS = "pretios"
};

class Persoana {
private:
    int id = global_id;
    static int global_id;
    int buget;
    int pas;
    int confort;
    TipArtefact favorit;
    TipArtefact ignor;

public:
    Persoana() {
        global_id++;
    }
    Persoana(int buget, int pas, int confort, TipArtefact favorit, TipArtefact ignor) : buget(buget), pas(pas), confort(confort), favorit(favorit), ignor(ignor) {
        global_id++;
    }

    virtual void read(std::istream& in) {
        std::cout << "Buget: ";
        in >> buget;
        std::cout << "Pas: ";
        in >> pas;
        std::cout << "Confort: ";
        in >> confort;
        std::cout << "Favorit: ";
        try {
            std::string tip;
            in >> tip;
            if (tip != "istoric" || tip != "artisitic" || tip != "pretios")
                throw tip;
            favorit = (TipArtefact)std::stoi(tip);
        }
        catch (std::string tip) {
            std::cout << "Tipul " + tip + " este invalid" << std::endl;
        }
        std::cout << "Ignor: ";
        try {
            std::string tip;
            in >> tip;
            if (tip != "istoric" || tip != "artisitic" || tip != "pretios")
                throw tip;
            ignor = (TipArtefact)std::stoi(tip);
        }
        catch (std::string tip) {
            std::cout << "Tipul " + tip + " este invalid" << std::endl;
        }
    }

    virtual void print(std::ostream& out) const {
        out << "Buget: " << buget << "\n";
        out << "Pas: " << pas << "\n";
        out << "Confort: " << confort << "\n";
        out << "Favorit: " << favorit << "\n";
        out << "Ignor: " << ignor << "\n";
    }

    friend std::istream& operator>>(std::istream& in, Persoana& persoana) {
        persoana.read(in);
        return in;
    }

    friend std::ostream& operator<<(std::ostream& out, const Persoana& persoana) {
        persoana.print(out);
        return out;
    }

    virtual bool Buy(Artefact* artefact) = 0;
};

class PersoanaFizica : public Persoana {
    std::string nume;

public:
    PersoanaFizica() {};
    PersoanaFizica(int buget, int pas, int confort, TipArtefact favorit, TipArtefact ignor, std::string nume) : Persoana(buget, pas, confort, favorit, ignor), nume(nume) {}

    void read(std::istream& in) {
        Persoana::read(in);
        std::cout << "Nume: ";
        in >> nume;
    }

    void print(std::ostream& out) const {
        Persoana::print(out);
        out << "Nume: " << nume << "\n";
    }

    bool Buy(Artefact* artefact) {
        TipArtefact tip;
        
    }
};

class PersoanaJuridica : public Persoana {
    std::string numeCompanie;
    std::vector<Persoana*> persoaneFizice;

public:
    PersoanaJuridica() {};
    PersoanaJuridica(int buget, int pas, int confort, TipArtefact favorit, TipArtefact ignor, std::string numeCompanie, std::vector<Persoana*> persoaneFizice) : Persoana(buget, pas, confort, favorit, ignor), numeCompanie(numeCompanie), persoaneFizice(persoaneFizice) {}

    void read(std::istream& in) {
        Persoana::read(in);
        std::cout << "Nume Companie: ";
        in >> numeCompanie;
        std::cout << "Numar Persoane Fizice: ";
        int n;
        in >> n;
        for (int i = 0; i < n; i++) {
            std::cout << "Persoana Fizica " << i + 1 << ": \n";
            Persoana *pers = new PersoanaFizica();
            in >> *pers;
            persoaneFizice.push_back(pers);
        }
    }

    void print(std::ostream& out) const {
        Persoana::print(out);
        out << "Nume Companie: " << numeCompanie << "\n";
        for (int i = 0; i < persoaneFizice.size(); i++) {
            out << "Persoana Fizica " << i + 1 << ": \n";
            out << *persoaneFizice[i] << "\n";
        }
    }


};

int Persoana::global_id = 0;

int main() {
    return 0;
}