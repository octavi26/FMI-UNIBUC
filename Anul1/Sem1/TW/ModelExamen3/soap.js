function Burst2(bubble){
    bubble.src = "images/bubble-2.png";
    setTimeout(function(){Burst3(bubble);}, 10);
}

function Burst3(bubble){
    bubble.src = "images/bubble-3.png";
    setTimeout(function(){Burst4(bubble);}, 10);
}

function Burst4(bubble){
    bubble.src = "images/bubble-4.png";
    setTimeout(function(){
        sessionStorage.setItem("number", parseInt(sessionStorage.getItem("number")) + 1);
        document.getElementById("text").innerHTML = sessionStorage.getItem("number");
        bubble.remove();
    }, 10);
}

function Move(bubble){
    if(sessionStorage.getItem("move") == "true"){
        console.log(parseInt(bubble.style.left.substring(0, bubble.style.left.length - 2)), parseInt((bubble.alt-.5) * 20));
        bubble.style.left = parseInt(bubble.style.left.substring(0, bubble.style.left.length - 2)) + parseInt((bubble.alt-.5) * 20) + "px";
        bubble.style.top = parseInt(bubble.style.top.substring(0, bubble.style.top.length - 2)) + parseInt((bubble.id-.5) * 20) + "px";
    }
}

function AddBubble(){
    let bubble = document.createElement("img");
    document.body.appendChild(bubble);
    bubble.src = "images/bubble-1.png"
    bubble.alt = Math.random();
    bubble.id = Math.random();
    bubble.style.position = "absolute";
    bubble.style.left = Math.random() * 2000 + "px";
    bubble.style.top = Math.random() * 1000 + "px";

    bubble.addEventListener("click", function(){
        setTimeout(function(){Burst2(bubble);}, 0);
    });

    setInterval(function(){Move(bubble);}, 20);
}

window.onload = function() {
    sessionStorage.setItem("number", 0);
    sessionStorage.setItem("move", "false");

    document.body.addEventListener("keydown", function(event){
        switch (event.key) {
            case "s":
                AddBubble();
            break;
            case "p":
                sessionStorage.setItem("move", "true");
            break;
            case "f":
                sessionStorage.setItem("move", "false");
            break;
            default:
        }
    });
}