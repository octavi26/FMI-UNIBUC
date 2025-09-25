window.onload = function() {
    fetch("albums.json")
   .then((response) => {
     if (!response.ok) {
       throw new Error(`HTTP error: ${response.status}`);
     }
     return response.json();
   })
   .then((json) => functie(json))
   .catch((err) => console.error(`Fetch problem: ${err.message}`));
 
   function functie(json){
    
   }
}