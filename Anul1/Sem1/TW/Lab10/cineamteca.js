text = '<?xml version="1.0" encoding="UTF-8"?> <film_library><film genra="fiction"><title lang="en">Star Wars: Episode III - Revange Of The Sith</title>        <director>George Lucas</director>        <year>2005</year>        <scenarist>George Lucas</scenarist>        <producer>Rick McCallum</producer>        <actor role="main">Hayden Christensen</actor>        <actor role="main">Ewan McGregor</actor>    </film>    <film genra="triller">        <title lang="en">Gone Girl</title>        <director>David Fincher</director>        <year>2014</year>        <scenarist>Gillian Flynn</scenarist>        <producer>Arnon Milchan</producer>        <actor role="main">Ben Affleck</actor>        <actor role="secondary">Tyler Pary</actor>    </film></film_library>';

parser = new DOMParser();

xmlDoc = parser.parseFromString(text,"text/xml");

window.onload = function(){
    filmLibrary = xmlDoc.getElementsByTagName("film_library")[0];
    
    // filmLibrary.childNodes[0].nodeValue.getElementByTagName()
    for( let i=0; i<filmLibrary.children.length; i++ ){
        for( let j=0; j<filmLibrary.children[i].children.length; j++ ){
            document.getElementById("xml").innerHTML += "<li>" + filmLibrary.children[i].children[j].textContent + "</li>";
        }
        document.getElementById("xml").innerHTML += "<br>";
    }
}