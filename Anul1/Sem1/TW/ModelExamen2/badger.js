function Dancing1(badger){
    let number = parseInt(localStorage.getItem("number"));
    number += 1;
    localStorage.setItem("number", number);
    document.getElementById("text").innerHTML = number

    if(number % 5 == 0) CreateMushroom();

    badger.src = "images/badger-1.png";
    setTimeout(function(){Dancing2(badger);}, 100);
}

function Dancing2(badger){
    badger.src = "images/badger-2.png";
    setTimeout(function(){Dancing3(badger);}, 100);
}

function Dancing3(badger){
    badger.src = "images/badger-3.png";
    setTimeout(function(){Dancing4(badger);}, 100);
}

function Dancing4(badger){
    badger.src = "images/badger-4.png";
    setTimeout(function(){Dancing1(badger);}, 100);
}

function CreateBadger(){
    badger = document.createElement("img");
    document.body.appendChild(badger);
    badger.src = "images/badger-1.png"
    badger.alt = "false";
    badger.style.position = "absolute";
    badger.style.left = Math.random() * 2000 + "px";
    badger.style.top = Math.random() * 1000 + "px";

    badger.addEventListener("click", function(){
        if(badger.alt == "false"){
            badger.alt = "true"
            setTimeout(function(){Dancing2(badger);}, 200);
        }
        else{
            badger.remove();
        }
    });
}

function CreateMushroom(){
    mushroom = document.createElement("img");
    document.body.appendChild(mushroom);
    mushroom.src = "images/mush.png"
    mushroom.alt = "false";
    mushroom.style.position = "absolute";
    mushroom.style.left = Math.random() * 2000 + "px";
    mushroom.style.top = Math.random() * 1000 + "px";
}

window.onload = function(){
    localStorage.setItem("number", 0);
    document.body.addEventListener("keydown", function(event){
        switch (event.key) {
            case "b":
                CreateBadger();
            break;
            case "p":
                audio = document.createElement("audio");
                audio.src = "badger.mp3";
                document.body.appendChild(audio);
                audio.play();
            break;
            default:
        }
    });
}


