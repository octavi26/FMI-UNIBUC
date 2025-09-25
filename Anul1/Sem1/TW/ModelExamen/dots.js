function CreateDot(color, size){
    localStorage.setItem("number", parseInt(localStorage.getItem("number")) + 1);
    document.getElementById("number").innerHTML = localStorage.getItem("number");

    console.log(color + " " + size);
    dot = document.createElement("div");
    document.getElementById("canvas").appendChild(dot);
    dot.style.backgroundColor = color;
    dot.style.width = size + "px";
    dot.style.height = size + "px";
    dot.style.position = "absolute";
    dot.style.borderRadius = "50%";
    dot.style.left = Math.random() * 2000 + "px";
    dot.style.top = Math.random() * 1000 + "px";
    dot.addEventListener("click", function(){CreateDot(color, size);});
}

window.onload = function(){
    localStorage.setItem("number", 0);

    document.body.addEventListener("keydown", function(event){
        let size = document.getElementById("size").value;
        switch (event.key) {
            case "r":
                CreateDot("red", size);
            break;
            case "b":
                CreateDot("blue", size);
            break;
            case "g":
                CreateDot("green", size);
            break;
            case "y":
                CreateDot("yellow", size);
            break;
            default:
        }
    });
}


