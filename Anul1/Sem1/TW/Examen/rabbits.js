function Burst2(element){
    element.src = "images/rabbit-02.png";
    element.removeEventListener("click", function(){
        Burst2(element);
    });

    element.addEventListener("click", function(){
        Burst3(element);
    });
}

function Burst3(element){
    element.src = "images/rabbit-03.png";
    element.removeEventListener("click", function(){
        Burst3(element);
    });

    element.addEventListener("click", function(){
        element.remove();
    });
}

function Move(element){
    if(sessionStorage.getItem("move") == "true"){
        console.log(parseInt(element.style.left.substring(0, element.style.left.length - 2)), parseInt((element.alt-.5) * 20));
        element.style.left = parseInt(element.style.left.substring(0, element.style.left.length - 2)) + parseInt((element.alt-.5) * 20) + "px";
        element.style.top = parseInt(element.style.top.substring(0, element.style.top.length - 2)) + parseInt((element.id-.5) * 20) + "px";


        // Daca vrem ca Iepurii sa dispara cand ies din ecran
        
        // if(parseInt(element.style.left.substring(0, element.style.left.length - 2)) > parseInt(window.innerWidth) || parseInt(element.style.left.substring(0, element.style.left.length - 2)) < -100)
        //     element.remove();
        // if(parseInt(element.style.top.substring(0, element.style.top.length - 2)) > parseInt(window.innerHeight) || parseInt(element.style.top.substring(0, element.style.top.length - 2)) < -100)
        //     element.remove();
    }
}

function Add(){
    let element = document.createElement("img");
    document.body.appendChild(element);
    element.src = "images/rabbit-01.png"
    element.style.position = "absolute";
    element.style.left = Math.random() * window.innerWidth + "px";
    element.style.top = Math.random() * window.innerHeight + "px";

    element.alt = Math.random();
    element.id = Math.random();

    element.addEventListener("click", function(){
        Burst2(element);
    });

    setInterval(function(){Move(element);}, 10);
    
    sessionStorage.setItem("number", parseInt(sessionStorage.getItem("number")) + 1);
    document.getElementById("text").innerHTML = sessionStorage.getItem("number");
}

window.onload = function() {
    sessionStorage.setItem("move", "false");
    sessionStorage.setItem("number", "0");

    document.body.addEventListener("keydown", function(event){
        switch (event.key) {
            case "r":
                Add();
            break;
            case "p":
                sessionStorage.setItem("move", "true");
            break;
            case "s":
                sessionStorage.setItem("move", "false");
            break;
            case "a":
                audio = document.createElement("audio");
                audio.src = "rabbits-ambience.mp3";
                document.body.appendChild(audio);
                audio.play();
            break;
            default:
        }
    });
}