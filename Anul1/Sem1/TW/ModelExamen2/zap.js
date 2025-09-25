function ChooseMovie(){
    fetch("zap.json")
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
        document.getElementById("date").innerHTML = response.date;
        document.getElementById("hour").innerHTML = response.time + " - " + response.title;
        document.getElementById("image").src = response.poster;
        document.getElementById("image").addEventListener("mouseover", function(){
            document.getElementById("info").innerHTML = "Cu: " + response.starring + ". Rating: " + response.rate;
        });
        document.getElementById("image").addEventListener("mouseout", function(){
            document.getElementById("info").innerHTML = "";
        });
   }
}

window.onload = function(){
    document.getElementById("tv").addEventListener("click", ChooseMovie);
}