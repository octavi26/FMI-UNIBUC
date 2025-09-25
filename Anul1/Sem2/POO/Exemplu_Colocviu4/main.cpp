#include <algorithm>
#include <iostream>
#include <map>
#include <memory>
#include <unordered_map>
#include <vector>


class Drum {
protected:
    std::string name;
    float length;
    int tronsoane;
    int static global_id;
    int id;

    virtual void print(std::ostream& os) const {
        os << "Denumire: " << name << std::endl;
        os << "Lungimen: " << length << std::endl;
        os << "Tronsoane: " << tronsoane << std::endl;
    }

public:
    Drum() : id(++global_id), name(""), length(0), tronsoane(0) {}
    Drum(float length, int tronsoane) : id(++global_id), name(""), length(length), tronsoane(tronsoane) {}

    friend std::ostream& operator<<(std::ostream& os, const Drum& drum) {
        drum.print(os);
        return os;
    }

    virtual float Cost() const = 0;

    int GetTronsoane() const { return tronsoane; }

    int GetID() const { return id; }

    float GetLength() const { return length; }

    std::string GetName() const { return name; }
};

class DrumNational : public Drum {
private:
    int nr_judete;

    void print(std::ostream& os) const override {
        Drum::print(os);
        os << "Numar Judete: " << nr_judete << std::endl;
    }

public:
    DrumNational() : Drum(), nr_judete(1) {
        name = "DN" + std::to_string(id);
    }
    DrumNational(float length, int tronsoane, int nr_judete) : Drum(length, tronsoane), nr_judete(nr_judete) {
        name = "DN" + std::to_string(id);
    }

    float Cost() const override {
        return 3000 * (length / tronsoane);
    }
};

class DrumEuropean : virtual public Drum {
protected:
    int nr_tari;

    virtual void print(std::ostream& os) const override {
        Drum::print(os);
        os << "Numar Tari: " << nr_tari << std::endl;
    }

public:
    DrumEuropean() : Drum(), nr_tari(1) {
        name = "E" + std::to_string(id);
    }
    DrumEuropean(float length, int tronsoane, int nr_tari) : Drum(length, tronsoane), nr_tari(nr_tari) {
        name = "E" + std::to_string(id);
    }

    virtual float Cost() const override {
        return 3000 * (length / tronsoane) + 500 * nr_tari;
    }
};

class Autostrada : virtual public DrumEuropean {
    /// Autostrada se considera drum european daca trece prin mai mult de 1 tara
private:
    int nr_benzi;

    void print(std::ostream& os) const override {
        Drum::print(os);
        if (nr_tari > 1) {
            os << "Numar Tari: " << nr_tari << std::endl;
        }
        os << "Numar Benzi: " << nr_benzi << std::endl;
    }

public:
    Autostrada() : Drum(), nr_benzi(1) {
        name = "A" + std::to_string(id);
    }
    Autostrada(float length, int tronsoane, int nr_benzi, int nr_tari = 1) : Drum(length, tronsoane), nr_benzi(nr_benzi) {
        this->nr_tari = nr_tari;
        name = "A" + std::to_string(id);

        if (nr_benzi < 2) {
            throw std::invalid_argument("Benzi macar 2");
        }
    }

    float Cost() const override {
        return 2500 * nr_benzi * (length / tronsoane) + 500 * nr_benzi * (nr_tari > 1);
    }
};

int Drum::global_id = 0;

class Contract {
private:
    static std::map<std::pair<int, int>, bool> M;
    /// M[(id_drum,tronson)] = 1 daca exista un contract pt drumul "id_drum" la tronsonul "tronson"

    int id;
    int static global_id;
    std::string name;
    std::string CIF;

    std::shared_ptr<Drum> drum;
    int tronson;

public:
    friend std::ostream& operator<<(std::ostream& os, const Contract& contract) {
        os << "ID: " << contract.id << std::endl;
        os << "Denumire: " << contract.name << std::endl;
        os << "CIF: " << contract.CIF << std::endl;
        os << "Drum:\n" << *contract.drum << std::endl;
        os << "Tronson: " << contract.tronson << std::endl;
    }

    Contract() : id(++global_id), name(""), CIF("") {}
    Contract(const std::string& name, const std::string& CIF, std::shared_ptr<Drum> drum, int tronson)
        : id(++global_id), name(name), CIF(CIF), drum(drum), tronson(tronson) {
        if (tronson >= drum->GetTronsoane()) {
            throw std::invalid_argument("Tronsoane massimo");
        }
        if (M[{drum->GetID(),tronson}] == 1) {
            throw std::invalid_argument("Contract Efectuat");
        }
        M[{drum->GetID(),tronson}] = 1;
    }
    ~Contract() {
        M[{drum->GetID(),tronson}] = 0;
    }

    float Cost() const{
        return drum->Cost();
    }

    std::string getCIF() const {
        return CIF;
    }

    std::string getDrumName() const {
        return drum->GetName();
    }
};

int Contract::global_id = 0;

std::vector<std::shared_ptr<Drum>> drumuri;

float TotalLength() {
    float total = 0;
    for (auto& drum : drumuri) {
        total += drum->GetLength();
    }
    return total;
}

float TotalLengthHighway() {
    float total = 0;
    for (auto& drum : drumuri) {
        std::shared_ptr<Drum> autostrada = std::dynamic_pointer_cast<Autostrada>(drum);
        if (autostrada != nullptr)
            total += drum->GetLength();
    }
    return total;
}

std::vector<Contract> contracte;

void Remove(std::string CIF) {
    for (int i=0; i<contracte.size(); i++) {
        if (contracte[i].getCIF() == CIF) {
            contracte.erase(contracte.begin() + i);
        }
    }
}

float TotalCost(std::string name) {
    float total = 0;
    for (int i=0; i<contracte.size(); i++) {
        if (contracte[i].getDrumName() == name) {
            total += contracte[i].Cost();
        }
    }
    return total;
}

int main() {
    try {
        std::shared_ptr<Drum> drumNational(new DrumNational(100, 20, 4));
        std::shared_ptr<Drum> autostrada(new Autostrada(250, 5, 2));
        drumuri.push_back(drumNational);
        drumuri.push_back(autostrada);
        std::cout << "Total length: " << TotalLength() << std::endl;
        std::cout << "Total length highway: " << TotalLengthHighway() << std::endl;

        Contract contract("Nume", "CIF", drumNational, 5);
        contracte.push_back(contract);
        Remove("CIF");
        std::cout << "_________________________\n";
    } catch (const std::exception& e) {
        std::cout << e.what() << std::endl;
    }
    return 0;
}