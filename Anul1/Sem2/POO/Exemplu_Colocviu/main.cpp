#include <iostream>
#include <map>
#include <memory>
#include <string>
#include <utility>
#include <vector>

class Drum {
protected:
    static int global_id;
    int id = global_id;
    std::string denumire;
    float lungime;
    int tronsoane;

public:
    Drum() {
        global_id++;
    };
    Drum(float _lungime, int _tronsoane) : lungime(_lungime), tronsoane(_tronsoane) {
        global_id++;
    }
    virtual ~Drum() = default;

    virtual void print(std::ostream& os) const {
        os << denumire << " " << lungime << " " << tronsoane << " ";
    }

    virtual void read(std::istream& is) {
        std::cout << "Lungime: ";
        is >> lungime;
        std::cout << "Tronsoane: ";
        is >> tronsoane;
        if (tronsoane < 1) {
            tronsoane = 1;
            throw std::invalid_argument("Nr de tronsoane minim 1");
        }
    }

    friend std::ostream& operator<<(std::ostream& os, const Drum& drum) {
        drum.print(os);
        return os;
    }

    friend std::istream& operator>>(std::istream& is, Drum& drum) {
        drum.read(is);
        return is;
    }

    virtual int cost() const = 0;

    int get_lungime() const {
        return lungime;
    }
};

class DrumNational : public Drum {
protected:
    int nrJudete;

public:
    DrumNational() {
        global_id++;
        denumire = "DN" + std::to_string(id);
    }
    DrumNational(float _lungime, int _tronsoane, int _nrJudete) : Drum(_lungime, _tronsoane), nrJudete(_nrJudete) {
        denumire = "DN" + std::to_string(id);
    }

    void print(std::ostream& os) const {
        Drum::print(os);
        os << nrJudete << " ";
    }

    void read(std::istream& is) {
        Drum::read(is);
        std::cout << "Nr Judete: ";
        is >> nrJudete;
    }

    int cost() const {
        return 3000*lungime/tronsoane;
    }
};

class DrumEuropean : public Drum {
protected:
    int nrTari;

public:
    DrumEuropean() {
        global_id++;
        denumire = "E" + std::to_string(id);
    }
    DrumEuropean(float _lungime, int _tronsoane, int _nrTari) : Drum(_lungime, _tronsoane), nrTari(_nrTari) {
        denumire = "E" + std::to_string(id);
    }

    void print(std::ostream& os) const {
        Drum::print(os);
        os << nrTari << " ";
    }

    void read(std::istream& is) {
        Drum::read(is);
        std::cout << "Nr Tari: ";
        is >> nrTari;
    }

    int cost() const {
        return 3000*lungime/tronsoane + 500*nrTari;
    }
};

class Autostrada : public DrumEuropean {
private:
    int nrBenzi;

public:
    Autostrada() {
        DrumEuropean();
        denumire = "A" + std::to_string(id);
    }
    Autostrada(float _lungime, int _tronsoane, int _nrBenzi, int _nrTari = 1) : DrumEuropean(_lungime, _tronsoane, _nrTari), nrBenzi(_nrBenzi) {
        denumire = "A" + std::to_string(id);
    }

    void print(std::ostream& os) const {
        DrumEuropean::print(os);
        os << nrBenzi << " ";
    }

    void read(std::istream& is) {
        DrumEuropean::read(is);
        std::cout << "Nr Benzi: ";
        is >> nrBenzi;
        if (nrBenzi < 2) {
            nrBenzi = 2;
            throw std::invalid_argument("Nr Benzi minim 2");
        }
    }

    int cost() const {
        return 2500*nrBenzi*lungime/tronsoane + (nrTari > 1) * 500*nrTari;
    }
};

int Drum::global_id = 1;

std::map<std::pair<int, int>, bool> M;

class Contract {
private:
    static int global_id;
    int id = global_id;
    std::string firma;
    std::string CIF;

    std::shared_ptr<Drum> drum;
    int tronson;

public:
    Contract() {
        global_id++;
    }

    Contract(const std::string& firma, const std::string& CIF) : firma(firma), CIF(CIF) {
        global_id++;
    }

    void asociereDrum(std::shared_ptr<Drum>& drum, int tronson) {
        this->drum = drum;
        this->tronson = tronson;
    }

    friend std::ostream& operator<<(std::ostream& os, const Contract& contract) {
        os << contract.firma << " " << contract.CIF << " " << *contract.drum << " " << contract.tronson;
    }

    friend std::istream& operator>>(std::istream& is, Contract& contract) {
        std::cout << "Nume: ";
        is >> contract.firma;
        std::cout << "CIF: ";
        is >> contract.CIF;
    }
};

int Contract::global_id = 1;

int LungimeDrumuri(std::vector<std::shared_ptr<Drum>> drumuri) {
    int lungime = 0;
    for (auto drum : drumuri) {
        lungime += drum->get_lungime();
    }
    return lungime;
}

int LungimeAutostrazi(std::vector<std::shared_ptr<Drum>> drumuri) {
    int lungime = 0;
    for (auto drum : drumuri) {
        std::shared_ptr<Drum> autostrada = std::dynamic_pointer_cast<Autostrada>(drum);
        if (autostrada != nullptr) {
            lungime += autostrada->get_lungime();
        }
    }
    return lungime;
}

int main() {
    std::vector<std::shared_ptr<Drum>> drumuri;
    drumuri.push_back(std::make_shared<DrumEuropean>(200, 20, 2));
    drumuri.push_back(std::make_shared<DrumNational>(100, 20, 5));
    drumuri.push_back(std::make_shared<Autostrada>(150, 50, 2, 2));

    std::cout << "Lungime: " << LungimeDrumuri(drumuri) << std::endl;
    std::cout << "Lungime: " << LungimeAutostrazi(drumuri) << std::endl;

    for (auto drum : drumuri) {
        std::cout << *drum << std::endl;
    }
    return 0;
}