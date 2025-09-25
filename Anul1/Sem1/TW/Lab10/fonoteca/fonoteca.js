function Display(i){
  console.log(i);

  fetch("albums.json")
  .then((response) => {
    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }
    return response.json();
  })
  .then((json) => SetDisplay(json))
  .catch((err) => console.error(`Fetch problem: ${err.message}`));

  function SetDisplay(json){
    albumImage = document.getElementById("AlbumImage");
    albumImage.src = "images/" + json[i].image;

    albumName = document.getElementById("AlbumName");
    albumName.innerHTML = json[i].name;

    albumArtist = document.getElementById("AlbumArtist");
    albumArtist.innerHTML = json[i].artist;
  }
}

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
    const gallery = document.getElementById('gallery');
    const info = document.getElementById('info');
    for(let i=0; i<json.length; i++){
      console.log(json[i].name);
      album = document.createElement("img");
      album.setAttribute("id", toString(0));
      gallery.appendChild(album);

      album.style.width = "30%";
      album.style.height = "30%";
      album.style.borderRadius = "1em";
      album.src = "images/" + json[i].image;
      album.style.backgroundSize = "contain";
      album.style.cursor = "pointer";
      
      album.addEventListener("click", function(){Display(i)});
    }

    album = document.createElement("div");
    album.setAttribute("id", "Album");
    info.appendChild(album);
    album.style.display = "flex";
    album.style.flexDirection = "column";
    album.style.alignItems = "center";
    album.style.gap = "1em";

    albumImage = document.createElement("img");
    albumImage.setAttribute("id", "AlbumImage");
    albumImage.style.width = "500px";
    albumImage.style.height = "500px";
    albumImage.style.borderRadius = "1em";
    albumImage.src = "images/" + json[0].image;
    albumImage.style.backgroundSize = "contain";
    album.appendChild(albumImage);

    albumName = document.createElement("div");
    albumName.setAttribute("id", "AlbumName");
    albumName.innerHTML = json[0].name;
    albumName.style.color = "white";
    albumName.style.fontSize = "2em";
    albumName.style.fontFamily = "Normal,Charcoal,sans-serif";
    album.appendChild(albumName);

    albumArtist = document.createElement("div");
    albumArtist.setAttribute("id", "AlbumArtist");
    albumArtist.innerHTML = json[0].artist;
    albumArtist.style.color = "grey";
    albumArtist.style.fontSize = "1.3em";
    albumArtist.style.fontFamily = "Normal,Charcoal,sans-serif";
    album.appendChild(albumArtist);
  }
}

