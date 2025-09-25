function ChooseMatch(){
    fetch("fibacup.json")
   .then((response) => {
     if (!response.ok) {
       throw new Error(`HTTP error: ${response.status}`);
     }
     return response.json();
   })
   .then((json) => functie(json))
   .catch((err) => console.error(`Fetch problem: ${err.message}`));
 
   function functie(json){
        response = json[Math.floor(Math.random() * json.length)];
        document.getElementById("home").src = response.homeflag;
        document.getElementById("home").alt = response.home;
        document.getElementById("guest").src = response.guestflag;
        document.getElementById("guest").alt = response.guest;
        document.getElementById("match").innerHTML = response.date + " at " + response.time;

        document.getElementById("home").addEventListener("mouseover", function(){
            document.getElementById("info").innerHTML = document.getElementById("home").alt;
        });
        document.getElementById("home").addEventListener("mouseout", function(){
            document.getElementById("info").innerHTML = "";
        });

        document.getElementById("guest").addEventListener("mouseover", function(){
            document.getElementById("info").innerHTML = document.getElementById("guest").alt;
        });
        document.getElementById("guest").addEventListener("mouseout", function(){
            document.getElementById("info").innerHTML = "";
        });
   }
}

window.onload = function(){
    document.getElementById("field").addEventListener("click", ChooseMatch);
}