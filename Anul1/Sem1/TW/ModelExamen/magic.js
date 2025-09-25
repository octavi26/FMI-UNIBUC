function Ask(){
    fetch("magic.json")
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
    color = ""
    switch (response.bool) {
        case "yes":
            color = "lime";
        break;
        case "maybe":
            color = "orange";
        break;
        case "no":
            color = "red"
        break;
        default:
    }
    inside = document.getElementById("interior");
    inside.innerHTML = "";
    inside.style.backgroundColor = color;
    text = document.getElementById("text");
    text.innerHTML = response.text;
    text.style.color = color;
   }
}

window.onload = function() {
    document.getElementById("ball").addEventListener("click", Ask);
}