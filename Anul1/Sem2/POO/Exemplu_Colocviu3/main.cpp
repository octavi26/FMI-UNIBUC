#include <algorithm>
#include <iostream>
#include <memory>
#include <vector>
#include <bits/ranges_algo.h>

struct Date {
    int day;
    int month;
    int year;

    std::strong_ordering operator<=>(Date d2) const {
        return (year * 12 * 30 + month * 30 + day) <=> (d2.year * 12 * 30 + d2.month * 30 + d2.day);
    }
};

enum Activitate {
    spalare = "spalare",
    periere = "periere",
    joaca = "joaca",
    dresaj = "dresaj",
    socializare = "socializare",
};

class PachetClasic {
protected:
    int nr_mese;
    bool singur;
    std::vector<std::string> alergeni;

    virtual void print(std::ostream& os) const {
        os << "Numar Mese Zilnice: " << nr_mese << std::endl;
        os << "Singur: " << singur << std::endl;
        os << "Alergeni: " << std::endl;
        for (const auto& alergeni : alergeni) {
            os << alergeni << " ";
        }
        os << std::endl;
    }

    friend std::ostream& operator<<(std::ostream& os, const PachetClasic& obj) {
        obj.print(os);
        return os;
    }
public:
    PachetClasic() = default;
    PachetClasic(int _nr_mese, bool _singur, std::vector<std::string> _alergeni) : nr_mese(_nr_mese), singur(_singur), alergeni(_alergeni) {}

    float CalculeazaPret() {
        float pret = 100;
        if (singur) pret += 30;
        return pret;
    }
};

class PachetSportiv : virtual public PachetClasic {
protected:
    int nr_plimbari;

    virtual void print(std::ostream& os) const override {
        PachetClasic::print(os);
        os << "Numar plimbari: " << nr_plimbari << std::endl;
    }

public:
    PachetSportiv() = default;
    PachetSportiv(int _nr_mese, bool _singur, std::vector<std::string> _alergeni, int _nr_plimbari) : PachetClasic(_nr_mese, _singur, _alergeni), nr_plimbari(_nr_plimbari) {
        if (_nr_plimbari > 5) {
            throw std::invalid_argument("Numar plimari este limitat la 5");
        }
    }

    float CalculeazaPret() {
        float pret = PachetSportiv::CalculeazaPret();
        pret += (nr_plimbari * 30);
        return pret;
    }
};

class PachetConfort : virtual public PachetSportiv {
protected:
    std::vector<Activitate> activitati;

    virtual void print(std::ostream& os) const override {
        PachetSportiv::print(os);
        os << "Activitati Zilnice: " << std::endl;
        for (const auto& activitate : activitati) {
            os << activitate << " ";
        }
        os << std::endl;
    }

public:
    PachetConfort() = default;
    PachetConfort(int _nr_mese, bool _singur, std::vector<std::string> _alergeni, std::vector<Activitate> _activitati) : PachetClasic(_nr_mese, _singur, _alergeni), activitati(_activitati) {
        if (_activitati.size() > 2) {
            throw std::invalid_argument("Numarul de activitati este limitat la 2");
        }
    }

    float CalculeazaPret() {
        float pret = PachetClasic::CalculeazaPret();
        pret += (activitati.size() * 30);
        return pret;
    }
};

class PachetVIP : virtual public PachetSportiv, virtual public PachetConfort {
private:
    std::vector<int> ore;
    std::vector<int> durate;

    virtual void print(std::ostream& os) const override {
        PachetSportiv::print(os);
        os << "Activitati Zilnice: " << std::endl;
        for (const auto& activitate : activitati) {
            os << activitate << " ";
        }
        os << std::endl;

        os << "Plimbari: " << std::endl;
        for (int i=0; i< nr_plimbari; i++) {
            os << ore[i] << " " << durate[i] << std::endl;
        }
    }

public:
    PachetVIP() = default;
    PachetVIP(int _nr_mese, bool _singur, std::vector<std::string> _alergeni, int _nr_plimbari, std::vector<Activitate> _activitati, std::vector<int> _ore, std::vector<int> _durate) :
        PachetSportiv(_nr_mese, _singur, _alergeni, _nr_plimbari) {
        activitati = _activitati;
        ore = _ore;
        durate = _durate;

        for (int i=0; i< nr_plimbari; i++) {
            if (durate[i] < 30)
                throw std::invalid_argument("Durata este limitat la minim 30 minute");
        }
    }

    float CalculeazaPret() {
        float pret = PachetClasic::CalculeazaPret();
        for (const auto& durata : durate) {
            pret += (durata * 0.8);
        }
        pret += activitati.size() * 40;
        return pret;
    }
};

class Client {
private:
    std::string nume;
    int nr_telefon;
    std::string adresa;
    int CNP;

public:
    Client() = default;
    Client(const std::string& nume, int nr_telefon, const std::string& adresa, int CNP) : nume(nume), nr_telefon(nr_telefon), adresa(adresa), CNP(CNP) {}

    friend std::ostream& operator<<(std::ostream& os, const Client& client) {
        os << client.nume << " " << client.nr_telefon << " " << client.adresa << " " << client.CNP;
    }
};

class Animal {
private:
    std::string nume;
    int varsta;
    std::string rasa;
    static int global_id;
    int id;

public:
    Animal() : id(global_id++) {}
    Animal(const std::string& nume, int varsta, std::string rasa) : id(global_id++), nume(nume), varsta(varsta), rasa(rasa) {}

    friend std::ostream& operator<<(std::ostream& os, const Animal& obj) {
        os << obj.nume << " " << obj.varsta << " " << obj.rasa;
    }

    int GetID() const { return id; }
};

int Animal::global_id = 1;

class Formular {
private:
    Date inceput;
    Date final;
    std::shared_ptr<PachetClasic> pachet;
    Client client;
    Animal animal;
    float pret;
    int id;

public:
    Formular() : id(animal.GetID()) {}
    Formular(Date inceput, Date final, std::shared_ptr<PachetClasic> pachet, Client client, Animal animal, float pret)
        : inceput(inceput), final(final), pachet(pachet), client(client), animal(animal), pret(pachet->CalculeazaPret()), id(animal.GetID()) {}

    friend std::ostream& operator<<(std::ostream& os, const Formular& f) {
        os << "ID: " << f.id << std::endl;
        os << "Data inceput: " << f.inceput.day << "/" << f.inceput.month << "/" << f.inceput.year << std::endl;
        os << "Data final: " << f.final.day << "/" << f.final.month << "/" << f.final.year << std::endl;
        os << "Pachet:\n";
        os << *f.pachet << std::endl;
        os << "Client: " << f.client << std::endl;
        os << "Animal: " << f.animal << std::endl;
        os << "Pret: " << f.pret << std::endl;
    }

    bool InBetweenDates(Date date) {
        return inceput < date && date < final;
    }

    float GetPret() const {
        return pret;
    }
};

std::vector<Formular> formulare;

void AfisareZi(Date date) {
    std::vector<Formular> formulare_zi;
    for (auto formular : formulare) {
        if (formular.InBetweenDates(date)) formulare_zi.push_back(formular);
    }
    sort(formulare_zi.begin(), formulare_zi.end(), [](const Formular& f1, const Formular& f2) {return f1.GetPret() < f2.GetPret();});
    for (auto formular : formulare_zi) {
        std::cout << formular << std::endl;
    }
}

int main() {
    return 0;
}