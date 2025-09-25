/* Radu Dimitrie Octavian 152
 * MinGW
 * Tiberiu Maxim
 */
#include <iostream>
#include <memory>
#include <vector>

enum Servire {
    felie,
    cupa,
    portie,
};

enum Preluare {
    optim,
    prioritate,
    FIFO
};

class Produs {
protected:
    std::string nume;
    float gramaj;

public:
    Produs();
    Produs(const std::string& nume, float gramaj) : nume(nume), gramaj(gramaj) {};

    virtual float Energie() const = 0;

    std::string GetNume() const { return nume; }
};

class Bautura : public Produs {
private:
    bool sticla;

public:
    Bautura();
    Bautura(const std::string& nume, float gramaj, bool sticla) : Produs(nume, gramaj), sticla(sticla) {};

    float Energie() const {
        return sticla ? 25 : 0.25 * gramaj;
    }
};

class Desert : public Produs {
private:
    Servire servire;

public:
    Desert();
    Desert(const std::string& nume, float gramaj, Servire servire) : Produs(nume, gramaj), servire(servire) {};

    float Energie() const {
        if (servire == felie) return 25;
        if (servire == portie) return 0.5 * gramaj;
        if (servire == cupa) return 2 * gramaj;
        return 0;
    }
};

class Burger : public Produs {
private:
    std::vector<std::string> ingredient;

public:
    Burger();
    Burger(const std::string& nume, float gramaj, const std::vector<std::string>& ingredient) : Produs(nume, gramaj), ingredient(ingredient) {};

    float Energie() const {
        return gramaj * 0.25 * ingredient.size();
    }
};

class Comanda {
private:
    static int global_id;
    int id;
    static std::vector<std::shared_ptr<Produs>> meniu;
    std::vector<std::shared_ptr<Produs>> produs;
    int energie;

    virtual void read(std::istream& is) {
        std::cout << "Alegeti cate din urmatoarele produse doriti:\n";
        int n;
        bool ok = 0;
        for (auto& produs : meniu) {
            n = 0;
            std::cout << produs->GetNume() << ": ";
            is >> n;
            for (int i=0; i<n; i++) AddProdus(produs);
        }
        CalculeazaEnergie();
    }
public:
    Comanda() : id(++global_id) {
        CalculeazaEnergie();
    };
    Comanda(const std::vector<std::shared_ptr<Produs>> produs) : id(++global_id), produs(produs) {
        CalculeazaEnergie();
    };

    void AddProdus(std::shared_ptr<Produs> p) {
        produs.push_back(p);
    }

    void CalculeazaEnergie() {
        for (int i = 0; i < produs.size(); i++) {
            energie += produs[i]->Energie();
        }
    }

    void Prepara(int energie) {
        this->energie -= energie;
    }

    bool Ready() const {
        return energie <= 0;
    }

    static void AddToMenu(std::shared_ptr<Produs> p) {
        meniu.push_back(p);
    }

    int GetEnergie () const {
        return energie;
    }

    friend std::istream& operator>>(std::istream& is, Comanda& comanda) {
        comanda.read(is);
        return is;
    }
};

int Comanda::global_id = 0;
std::vector<std::shared_ptr<Produs>> Comanda::meniu;

class Angajat {
protected:
    int energie;
    int cost_preluare;
    int cost_livrare;

public:
    Angajat() : energie(100), cost_preluare(100), cost_livrare(100) {};
    Angajat(int energie) : Angajat() {
        this->energie = energie;
    }

    virtual void PreiaComanda() {
        energie -= cost_preluare;
    }

    virtual void LivreazaComanda() {
        energie -= cost_livrare;
    }

    virtual void Prepara(Comanda comanda) {
        comanda.Prepara(energie);
        energie = 0;
    }

    virtual void ResetCycle() {
        energie = 100;
    }

    bool ReadyToTakeOrder() const {
        return energie >= cost_preluare;
    }

    bool ReadyToGiveOrder() const {
        return energie >= cost_livrare;
    }

    int GetEnergie() const {
        return energie;
    }
};

class Casier : public Angajat {
public:
    Casier() : Angajat() {
        cost_preluare = 25;
    }
};

class Livrator : public Angajat {
public:
    Livrator() : Angajat() {
        cost_livrare = 25;
    }
};

class Bucatar : public Angajat {
public:
    Bucatar() : Angajat() {}
    Bucatar(int energie) : Bucatar() {
        this->energie = energie;
    }

    void Prepara(Comanda comanda) override {
        comanda.Prepara(2 * energie);
        energie = 0;
    }

    void ResetCycle() override {
        energie += 100;
    }
};

void AfisareAngajati(std::vector<std::shared_ptr<Angajat>> angajati) {
    int nr_livratori = 0, nr_casieri = 0, nr_bucatari = 0;
    for (auto& angajat : angajati) {
        std::shared_ptr<Livrator> livrator = std::dynamic_pointer_cast<Livrator>(angajat);
        std::shared_ptr<Casier> casier = std::dynamic_pointer_cast<Casier>(angajat);
        std::shared_ptr<Bucatar> bucatar = std::dynamic_pointer_cast<Bucatar>(angajat);

        if (livrator != nullptr) nr_livratori++;
        if (casier != nullptr) nr_casieri++;
        if (bucatar != nullptr) nr_bucatari++;
    }
    std::cout << "Livratori: " << nr_livratori << std::endl;
    std::cout << "Casieri: " << nr_casieri << std::endl;
    std::cout << "Bucatari: " << nr_bucatari << std::endl;
    return;
}

std::shared_ptr<Angajat> ReadyToTakeOrder(std::vector<std::shared_ptr<Angajat>> angajati) {
    for (auto& angajat : angajati) {
        std::shared_ptr<Casier> casier = std::dynamic_pointer_cast<Casier>(angajat);
        if (casier != nullptr && casier->ReadyToTakeOrder()) return casier;
    }

    for (auto& angajat : angajati) {
        if (angajat != nullptr && angajat->ReadyToTakeOrder()) return angajat;
    }

    return nullptr;
}

std::shared_ptr<Angajat> ReadyToGiveOrder(std::vector<std::shared_ptr<Angajat>> angajati) {
    for (auto& angajat : angajati) {
        std::shared_ptr<Livrator> livrator = std::dynamic_pointer_cast<Livrator>(angajat);
        if (livrator != nullptr && livrator->ReadyToGiveOrder()) return livrator;
    }

    for (auto& angajat : angajati) {
        if (angajat != nullptr && angajat->ReadyToGiveOrder()) return angajat;
    }

    return nullptr;
}

std::shared_ptr<Angajat> ReadyToCook(std::vector<std::shared_ptr<Angajat>> angajati) {
    std::shared_ptr<Angajat> ang = nullptr;
    int maxE = 0;
    for (auto& angajat : angajati) {
        std::shared_ptr<Bucatar> bucatar = std::dynamic_pointer_cast<Bucatar>(angajat);
        if (bucatar != nullptr && bucatar->GetEnergie() * 2 > maxE) {
            maxE = bucatar->GetEnergie() * 2;
            ang = bucatar;
        }
        if ( angajat != nullptr && angajat->GetEnergie() > maxE ) {
            maxE = angajat->GetEnergie();
            ang = angajat;
        }
    }

    return nullptr;
}

bool MaiECeva(std::vector<bool> ready) {
    for (auto r : ready) {
        if (r == 0) return true;
    }
    return false;
}

void Cycle(std::vector<std::shared_ptr<Angajat>> angajati, std::vector<Comanda> comenzi, Preluare preluare = optim, std::vector<bool> ready = {}) {
    std::cout << "== START ==" << std::endl;
    std::shared_ptr<Angajat> chelner = ReadyToTakeOrder(angajati);
    if (chelner == nullptr) {
        std::cout << "== END ==" << std::endl;
        return;
    }

    bool another_order = true;
    bool order;
    std::cout << "Adaugare Comanda? (1/0) ";
    std::cin >> order;
    another_order = order;
    if (order) {
        Comanda comandaNoua;
        std::cin >> comandaNoua;
        comenzi.push_back(comandaNoua);
        ready.push_back(false);
        chelner->PreiaComanda();
    }

    if (!another_order) {
        std::cout << "== END ==" << std::endl;
        return;
    }

    std::shared_ptr<Angajat> bucatar = ReadyToCook(angajati);
    while (bucatar && MaiECeva(ready)) {
        Comanda comandaSelectata;
        if (preluare == optim) {
            for (int i = 0; i<comenzi.size(); i++) {
                if (ready[i] == false) comandaSelectata = comenzi[i];
            }
        }
        if (preluare == FIFO) {
            int maxE = 0;
            for (int i = 0; i<comenzi.size(); i++) {
                if (ready[i] == false && comenzi[i].GetEnergie() > maxE) {
                    comandaSelectata = comenzi[i];
                    maxE = comenzi[i].GetEnergie();
                }
            }
        }

        bucatar->Prepara(comandaSelectata);
        for (int i = 0; i<comenzi.size(); i++) {
            ready[i] = comenzi[i].Ready();
        }

        bucatar = ReadyToCook(angajati);
    }

    std::shared_ptr<Angajat> livrator = ReadyToGiveOrder(angajati);
    while (livrator != nullptr && MaiECeva(ready)) {
        Comanda comandaSelectata;
        for (int i = 0; i<comenzi.size(); i++) {
            if (ready[i] == false) {
                comenzi.erase(comenzi.begin() + i);
                ready.erase(ready.begin() + i);
                break;
            };
        }
        livrator->LivreazaComanda();
        std::shared_ptr<Angajat> livrator = ReadyToGiveOrder(angajati);
    }
}

int main() {
    std::shared_ptr<Produs> bautura(new Bautura("cola", 0.5, true));
    std::shared_ptr<Produs> desert(new Desert("cake", 0.25, felie));
    std::shared_ptr<Produs> burger(new Burger("clasic", 0.5, {"salata", "carne", "sos"}));
    Comanda::AddToMenu(bautura);
    Comanda::AddToMenu(desert);
    Comanda::AddToMenu(burger);

    std::vector<Comanda> comenzi;

    std::shared_ptr<Angajat> livrator(new Livrator());
    std::shared_ptr<Angajat> bucatar1(new Bucatar(125));
    std::shared_ptr<Angajat> bucatar2(new Bucatar());
    std::shared_ptr<Angajat> casier(new Casier());
    std::vector<std::shared_ptr<Angajat>> angajati{livrator, bucatar1, bucatar2, casier};

    AfisareAngajati(angajati);
    Cycle(angajati, comenzi);
    return 0;
}