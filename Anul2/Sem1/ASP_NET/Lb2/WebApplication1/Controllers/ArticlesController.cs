using Microsoft.AspNetCore.Mvc;
using WebApplication1.Models;

namespace WebApplication1.Controllers;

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

    // GET
    public IActionResult Index()
    {
        Article[] articles = GetArticles();
        // Se adauga array-ul de articole in View
        ViewBag.Articles = articles;
        return View();
    }
}