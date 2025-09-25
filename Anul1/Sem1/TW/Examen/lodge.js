function Choose(){
    fetch("quotes.json")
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
        document.getElementById("citat").innerHTML = "<b>" + response.character + ":</b> " + response.quote;

        document.getElementById("citat").addEventListener("mouseover", function(){
          document.getElementById("info").innerHTML = "Season " + response.season + ", Episode: <i>" + response.episode + "</i>";
        });
        document.getElementById("citat").addEventListener("mouseout", function(){
            document.getElementById("info").innerHTML = "";
        });
   }
}

window.onload = function(){
    image = document.getElementById("img");
    newImage = document.createElement("img");
    newImage.src = "images/rose.webp";
    newImage.style.width = "40%";
    newImage.style.transform = "translateY(-30%)";
    image.appendChild(newImage);
    image.style.display = "flex";
    image.style.justifyContent = "center";
    image.style.alignItems = "center";

    newImage.addEventListener("click", Choose);
}