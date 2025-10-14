using Microsoft.AspNetCore.Mvc;

namespace WebApplication1.Controllers;

public class ExamplesController : Controller
{
    public string Concatenare(string? s1, string? s2)
    {
        return s1 + s2;
    }

    public string Produs(int n1, int? n2)
    {
        if (n2 == null) return "Introduceti ambele valori";
        return (n1 * n2).ToString();
    }
    
    public string Operatie(float? n1, float? n2, string? s)
    {
        string rezultat = "";
        if (n1 == null) rezultat += "Introduceti parametrul 1\n";
        if (n2 == null) rezultat += "Introduceti parametrul 2\n";
        if (s == null) rezultat += "Introduceti parametrul 3\n";
        if (rezultat != "") return rezultat;

        if (s == "plus") return (n1 + n2).ToString();
        if (s == "minus") return (n1 - n2).ToString();
        if (s == "ori") return (n1 * n2).ToString();
        if (s == "div") return (n1 / n2).ToString();

        return "Operatie gresita";
    }
}