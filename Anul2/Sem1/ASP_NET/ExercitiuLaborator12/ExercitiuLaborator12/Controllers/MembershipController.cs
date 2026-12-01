using ExercitiuLaborator12.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;

namespace ExercitiuLaborator12.Controllers
{
    public class MembershipController : Controller
    {
        private readonly AppDbContext _context;

        public MembershipController(AppDbContext context)
        {
            _context = context;
        }

        public IActionResult Index()
        {
            var memberships = _context.Memberships.Include(m => m.Gym).ToList();
            return View(memberships);
        }

        public IActionResult New()
        {
            PopulateGymsDropdown();
            return View();
        }

        [HttpPost]
        public IActionResult New(Membership membership)
        {
            membership.DataEmitere = DateTime.Now;

            if (ModelState.IsValid)
            {
                _context.Memberships.Add(membership);
                _context.SaveChanges();
                return RedirectToAction("Index");
            }

            PopulateGymsDropdown();
            return View(membership);
        }
 
        public IActionResult Edit(int id)
        {
            var membership = _context.Memberships.FindAsync(id).Result;
            if (membership == null) return NotFound();

            PopulateGymsDropdown();
            return View(membership);
        }

        [HttpPost]
        public IActionResult Edit(Membership membership)
        {
            var existingMembership = _context.Memberships.AsNoTracking().FirstOrDefault(m => m.Id == membership.Id);

            if (existingMembership != null)
            {
                membership.DataEmitere = existingMembership.DataEmitere;

                if (ModelState.IsValid)
                {
                    _context.Memberships.Update(membership);
                    _context.SaveChanges();
                    return RedirectToAction("Index");
                }
            }

            PopulateGymsDropdown();
            return View(membership);
        }

        [HttpPost]
        public IActionResult Delete(int id)
        {
            var membership = _context.Memberships.Find(id);
            if (membership != null)
            {
                _context.Memberships.Remove(membership);
                _context.SaveChanges();
                
                TempData["Message"] = "Abonamentul a fost sters cu succes!";
            }
            return RedirectToAction("Index");
        }

        private void PopulateGymsDropdown()
        {
            ViewBag.Gyms = new SelectList(_context.Gyms, "Id", "Nume");
        }
    }
}