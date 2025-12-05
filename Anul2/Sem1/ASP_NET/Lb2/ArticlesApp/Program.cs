using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using ArticlesApp.Data;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
// Folosim localhost explicit
// Sterge sau comenteaza orice alta linie cu AddDbContext sau connectionString
// Punem conexiunea direct aici. "Data Source=app.db" inseamna ca va crea un fisier langa proiect.

// Modifica numele fisierului ca sa fortam crearea unei baze noi noute
builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlite("Data Source=Articles_Final.db"));

builder.Services.AddDatabaseDeveloperPageExceptionFilter();

builder.Services.AddDefaultIdentity<IdentityUser>(options => options.SignIn.RequireConfirmedAccount = true)
    .AddEntityFrameworkStores<ApplicationDbContext>();
builder.Services.AddControllersWithViews();

var app = builder.Build();

// --- ZONA DE SEEDING ROLURI (Start) ---
using (var scope = app.Services.CreateScope())
{
    var services = scope.ServiceProvider;
    var roleManager = services.GetRequiredService<RoleManager<IdentityRole>>();
    
    // Definim rolurile necesare
    string[] roleNames = { "Admin", "Editor", "User" };
    
    foreach (var roleName in roleNames)
    {
        // Daca rolul nu exista, il cream
        if (!await roleManager.RoleExistsAsync(roleName))
        {
            await roleManager.CreateAsync(new IdentityRole(roleName));
        }
    }
    
    // ... interiorul using-ului de mai sus ...
    var userManager = services.GetRequiredService<UserManager<IdentityUser>>();
    
    // Gasim userul tau (inlocuieste cu emailul tau real folosit la inregistrare)
    var myUser = await userManager.FindByEmailAsync("octavi26@yahoo.com"); 
    
    if (myUser != null)
    {
        // Ii dam rolul de Admin daca nu il are deja
        if (!await userManager.IsInRoleAsync(myUser, "Admin"))
        {
            await userManager.AddToRoleAsync(myUser, "Admin");
        }
    }
}
// --- ZONA DE SEEDING ROLURI (End) ---

// ... restul codului (app.UseHttpsRedirection, etc.)

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{
    app.UseMigrationsEndPoint();
}
else
{
    app.UseExceptionHandler("/Home/Error");
    // The default HSTS value is 30 days. You may want to change this for production scenarios, see https://aka.ms/aspnetcore-hsts.
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseRouting();

app.UseAuthorization();

app.MapStaticAssets();

app.MapControllerRoute(
        name: "default",
        pattern: "{controller=Home}/{action=Index}/{id?}")
    .WithStaticAssets();

app.MapRazorPages()
    .WithStaticAssets();

app.Run();