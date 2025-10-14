using Microsoft.AspNetCore.Mvc;

namespace WebApplication1.Controllers;

public class StudentsController : Controller
{
    public string Index()
    {
        return "Index";
    }

    public string Show(int id)
    {
        return "Afișare student cu ID: " + id;
    }

    public string Create()
    {
        return "Creare student în baza de date";
    }

    public string Edit(int id)
    {
        return "Editare student cu ID: " + id;
    }

    public string Delete(int id)
    {
        return "Ștergere student cu ID: " + id;
    }
}