using Microsoft.AspNetCore.Mvc;

namespace WebApplication1.Controllers;

public class StudentsController : Controller
{
    // GET
    public IActionResult Index()
    {
        return View();
    }
}