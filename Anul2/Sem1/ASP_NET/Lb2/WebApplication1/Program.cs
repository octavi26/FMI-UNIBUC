var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddControllersWithViews();

var app = builder.Build();

// Configure the HTTP request pipeline.
if (!app.Environment.IsDevelopment())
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
        name: "Concatenare",
        pattern: "/concatenare/{s1?}/{s2?}",
        defaults: new { controller = "Examples",  action = "Concatenare" })
    .WithStaticAssets();

app.MapControllerRoute(
        name: "Produs",
        pattern: "/produs/{n1}/{n2?}",
        defaults: new { controller = "Examples",  action = "Produs" })
    .WithStaticAssets();

app.MapControllerRoute(
        name: "Operatie",
        pattern: "/operatie/{n1?}/{n2?}/{s?}",
        defaults: new { controller = "Examples",  action = "Operatie" })
    .WithStaticAssets();

app.MapControllerRoute(
        name: "default",
        pattern: "{controller=Home}/{action=Index}/{id?}")
    .WithStaticAssets();


app.Run();