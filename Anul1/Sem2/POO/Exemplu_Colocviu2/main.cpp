#include <algorithm>
#include <iostream>
#include <memory>
#include <vector>
#include <bits/ranges_algo.h>

struct Date {
    int day;
    int month;
    int year;

    Date() : year(0), month(0), day(0) {}
    Date(int day, int month, int year) : year(year), month(month), day(day) {}
};

class Malware {
protected:
    float rating;
    Date date;
    std::string name;
    std::string method;
    std::vector<std::string> registers;

    virtual void print(std::ostream& os) const {
        os << "Rating: " << rating << std::endl;
        os << "Date: " << date.day << "/" << date.month << "/" << date.year << std::endl;
        os << "Name: " << name << std::endl;
        os << "Method: " << method << std::endl;
        os << "Registers: ";
        for (const auto& r : registers) {
            os << r << " ";
        }
        os << std::endl;
    }

public:
    Malware() : rating(0) {}
    Malware(Date _date, const std::string& _name, const std::string& _method, const std::vector<std::string>& registers)
        : rating(0), name(_name), method(_method), registers(registers) {
        CalculateRating();
    }

    friend std::ostream& operator<<(std::ostream& os, const Malware& malware) {
        malware.print(os);
        return os;
    }

    virtual void CalculateRating() {
        for (const auto& r : registers) {
            if (r == "HKLM-run" || r == "HKCU-run") {
                rating += 20;
                break;
            }
        }
    }

    virtual float GetRating() const {
        return rating;
    }
};

class Rootkit : public virtual Malware {
protected:
    std::vector<std::string> imports;
    std::vector<std::string> strings;

    virtual void print(std::ostream& os) const {
        Malware::print(os);
        os << "Imports: ";
        for (const auto& i : imports) {
            os << i << " ";
        }
        os << std::endl;
        os << "Strings: ";
        for (const auto& s : strings) {
            os << s << " ";
        }
        os << std::endl;
    }

public:
    Rootkit() : Malware() {}
    Rootkit(Date _date, const std::string& _name, const std::string& _method, const std::vector<std::string>& _registers, const std::vector<std::string>& _imports, const std::vector<std::string>& _strings)
        : imports(_imports), strings(_strings), Malware(_date, _name, _method, _registers) {
        CalculateRating();
    }

    virtual void CalculateRating() override {
        for (const auto& s : strings) {
            if (s == "System Service Descriptor Table" || s == "SSDT" || s == "NtCreateFile") {
                rating += 100;
                break;
            }
        }
        for (const auto& i : imports) {
            if (i == "ntoskrnl.exe") {
                rating *= 2;
                break;
            }
        }
    }
};

class Keylogger : public virtual Malware {
protected:
    std::vector<std::string> functions;
    std::vector<std::string> keys;

    virtual void print(std::ostream& os) const {
        Malware::print(os);
        os << "Functions: ";
        for (const auto& f : functions) {
            os << f << " ";
        }
        os << std::endl;
        os << "Keys: ";
        for (const auto& k : keys) {
            os << k << " ";
        }
        os << std::endl;
    }

public:
    Keylogger() : Malware() {}
    Keylogger(Date _date, const std::string& _name, const std::string& _method, const std::vector<std::string>& _registers, const std::vector<std::string>& _functions, const std::vector<std::string>& _keys)
        : functions(_functions), keys(_keys), Malware(_date, _name, _method, _registers) {
        CalculateRating();
    }

    virtual void CalculateRating() override {
        for (const auto& k : keys) {
            if (k == "[Up]" || k == "[Num Lock]" || k == "[Down]" || k == "[Right]" || k == "[Left]" || k == "[UP]" || k == "[PageDown]") {
                rating += 10;
            }
        }
        for (const auto& f : functions) {
            if (f == "CreateFileW" || f == "OpneProcess" || f == "ReadFile" || f == "WriteFile" || f == "RegisterHotKey" || f == "SetWindowsHookEx") {
                rating += 30;
                break;
            }
        }
    }
};

class Kernel_Keylogger : public Rootkit, public Keylogger {
private:
    bool hides_files;
    bool hides_registers;

    virtual void print(std::ostream& os) const {
        Rootkit::print(os);
        os << "Functions: ";
        for (const auto& f : functions) {
            os << f << " ";
        }
        os << std::endl;
        os << "Keys: ";
        for (const auto& k : keys) {
            os << k << " ";
        }
        os << std::endl;
        os << "Hides_Files: " << hides_files << std::endl;
        os << "Hides_Registers: " << hides_registers << std::endl;
    }

public:
    Kernel_Keylogger() : Malware() {}
    Kernel_Keylogger(Date _date, const std::string& _name, const std::string& _method, const std::vector<std::string>& _registers, const std::vector<std::string>& _imports, const std::vector<std::string>& _strings, const std::vector<std::string>& _functions, const std::vector<std::string>& _keys, bool _hides_files, bool _hides_registers)
        : hides_files(_hides_files), hides_registers(_hides_registers), Malware(_date, _name, _method, _registers) {
        imports = _imports;
        strings = _strings;
        functions = _functions;
        keys = _keys;
        CalculateRating();
    }

    virtual void CalculateRating() override {
        Keylogger::CalculateRating();

        if (hides_files) rating += 20;
        if (hides_registers) rating += 30;
        
        Rootkit::CalculateRating();
    }
};

class Ransomware : public Malware {
private:
    int cry_rating;
    float ob_rating;

    virtual void print(std::ostream& os) const {
        Malware::print(os);
        os << "Cry Rating: " << cry_rating << std::endl;
        os << "Ob Rating: " << ob_rating << std::endl;
    }

public:
    Ransomware() : Malware() {}
    Ransomware(Date _date, const std::string& _name, const std::string& _method, const std::vector<std::string>& _registers, int _cry_rating, int _ob_rating)
        : cry_rating(_cry_rating), ob_rating(_ob_rating), Malware(_date, _name, _method, _registers) {
        if (cry_rating < 1 || cry_rating > 10) {
            throw std::invalid_argument("Invalid cry rating, must be  between [1, 10].");
        }
        if (ob_rating < 0 || ob_rating > 100) {
            throw std::invalid_argument("Invalid ob rating, must be a procentage.");
        }
        CalculateRating();
    }

    void CalculateRating() override {
        rating += cry_rating;
        rating += ob_rating;
    }
};

class Computer {
private:
    static int global_id;
    int id;
    std::vector<std::shared_ptr<Malware>> malware;
    float final_rating;

public:
    Computer() : id(global_id++), final_rating(0) {}
    Computer(const std::vector<std::shared_ptr<Malware>>& _malware) : id(global_id++), final_rating(0), malware(_malware) {}

    friend std::ostream& operator<<(std::ostream& os, const Computer& c) {
        os << "Computer ID: " << c.id << std::endl;
        os << "Final Rating: " << c.final_rating << std::endl;
        os << "Malwares: " << std::endl;
        for (const auto& m : c.malware) {
            os << *m << std::endl;
        }
    }

    void AddMalware(std::shared_ptr<Malware> _malware) {
        malware.push_back(_malware);
        final_rating += _malware->GetRating();
    }

    float GetFinalRating() const {
        return final_rating;
    }
};

int Computer::global_id = 0;

int main() {
    std::vector<std::string> registers;
    registers.push_back("HKLM-run");
    registers.push_back("EAX");
    registers.push_back("EBX");
    registers.push_back("HKCU-run");
    try {
        std::shared_ptr<Malware> ransomeware( new Ransomware({26, 10, 2005}, "JRPG", "USB", registers, 8, 66.66));
        std::cout << *ransomeware;
        Computer computer;
        computer.AddMalware(ransomeware);
        // std::cout << computer << std::endl;
        std::vector<Computer> computers;
        computers.push_back(computer);

        sort(computers.begin(), computers.end(), [](const Computer& a, const Computer& b) {return a.GetFinalRating() < b.GetFinalRating(); });

        int ct = 0;
        for (const Computer& computer : computers) {
            if (computer.GetFinalRating() > 0) ct++;
        }
        std::cout << (float)ct / computers.size() * 100 << std::endl;
    } catch (const std::exception& e) {
        std::cout << e.what() << std::endl;
    }
    return 0;
}