using System.Runtime.InteropServices.JavaScript;
using Laborator4.Models;
using Microsoft.AspNetCore.Mvc;

namespace Laborator4.Controllers;

public class ArticlesController : Controller
{
    [NonAction]
    public Article[] GetArticles()
    {
        // Se instantiaza un array de articole
        Article[] articles = new Article[3];
        // Se creeaza articolele
        for (int i = 0; i < 3; i++)
        {
            Article article = new Article();
            article.Id = i;
            article.Title = "Articol " + (i + 1).ToString();
            article.Content = "Continut articol " + (i + 1).ToString();
            article.Date = DateTime.Now;
            // Se adauga articolul in array
            articles[i] = article;
        }

        return articles;
    }
    
    // INDEX - listare articole
    public IActionResult Index()
    {
        Article[] articles = GetArticles();
        ViewBag.Articles = articles;
        return View();
    }
    
    // SHOW - afisare articol dupa id
    public IActionResult Show(int? id)
    {
        Article[] articles = GetArticles();
        try
        {
            if (id == null) throw new ArgumentNullException(nameof(id));
            ViewBag.Article = articles[(int)id];
            return View();
        }
        catch (Exception e)
        {
            ViewBag.ErrorMessage = e.Message;
            return View("Error");
        }
    }
    
    // NEW - afisare formular (GET)
    [HttpGet]
    public IActionResult New()
    {
        return View();
    }
    
    // NEW - prelucrare formular (POST)
    [HttpPost]
    public IActionResult New(Article article)
    {
        return View("NewPostMethod");
        // return Content("Articolul a fost adaugat cu succes!");
    }
    
    // EDIT - afisare formular edit (GET)
    [HttpGet]
    public IActionResult Edit(int? id)
    {
        ViewBag.Id = id;
        return View();
    }
    
    // EDIT - prelucrare edit (POST)
    [HttpPost]
    public IActionResult Edit(Article article)
    {
        return View("EditMethod");
    }
    
    // DELETE - stergere (POST)
    [HttpPost]
    public IActionResult Delete(int? id)
    {
        return Content("Articolul a fost sters din baza de date!");
    }
}