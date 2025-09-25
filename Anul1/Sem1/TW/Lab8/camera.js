
window.onload = function(){
    
    var top = 0;
    var left = 0;
    var scale = 100;
    var image = document.getElementById("image");
    document.body.addEventListener("keydown", function(event){
        switch (event.key) {
            case "ArrowUp":
                top += 10;
            break;
            case "ArrowDown":
                top -= 10;
            break;
            default:
        }
        if( top > 0 ) top = 0;
        image.style.marginTop = top + "px";
    });
    
    document.body.addEventListener("keydown", function(event){
        switch (event.key) {
            case "ArrowRight":
                left -= 10;
            break;
            case "ArrowLeft":
                left += 10;
            break;
            default:
        }
        if( left > 0 ) left = 0;
        image.style.marginLeft = left + "px";
    });

    document.body.addEventListener("keydown", function(event){
        switch (event.key) {
            case "+":
                scale += 10;
            break;
            case "-":
                scale -= 10;
            break;
            default:
        }
        image.style.transformOrigin = (150-top) + "px " + (200+left) + "px";
        image.style.scale = scale + "%";
    });

}


