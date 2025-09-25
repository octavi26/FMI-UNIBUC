function win(){
    if( tabla[0] != "?" ){
        if( tabla[0] == tabla[1] && tabla[1] == tabla[2] ) return tabla[0];
        if( tabla[0] == tabla[3] && tabla[3] == tabla[6] ) return tabla[0];
        if( tabla[0] == tabla[4] && tabla[4] == tabla[8] ) return tabla[0];
    }
    
    if( tabla[4] != "?" ){
        if( tabla[1] == tabla[4] && tabla[4] == tabla[7] ) return tabla[4];
        if( tabla[3] == tabla[4] && tabla[4] == tabla[5] ) return tabla[4];
    }
    
    if( tabla[8] != "?" ){
        if( tabla[6] == tabla[7] && tabla[7] == tabla[8] ) return tabla[8];
        if( tabla[2] == tabla[5] && tabla[5] == tabla[8] ) return tabla[8];
        if( tabla[0] == tabla[4] && tabla[4] == tabla[8] ) return tabla[8];
    }

    return 0;
}

function printtt(){
    text = ""
    for( let i=0; i < 3; i++ ){
        for( let j=0; j < 3; j++ ){
            if (tabla[3*i + j] != "?")
                text += ("| " + tabla[3*i + j] + " ");
            else
                text += ("| " + (3*i + j + 1) + " ");
        }
        text += "|\n";
    }
    return text;
}

function valid(pos){
    if(pos < 1 || pos > 9) return false;
    if( tabla[pos - 1] != '?' ) return false;
    return true;
}

function ComputerPos(){
    var pos = 0;
    while( !valid(pos) ) pos = Math.floor(Math.random() * 8) + 1;
    return pos;
}

var tabla = ["?", "?", "?", "?", "?", "?", "?", "?", "?", "?", "?", "?"];
var nume = prompt("Hai sa jucam X si 0! Cum te cheama?");
var jucator = prompt("Buna, " + nume + "! Cu ce vrei sa joci, X sau 0?");

var playerTurn = true;
var semn = true;
if(jucator == "0"){
    playerTurn = false;
}

var winning = false;
for( let i=0; i<9; i++ ){
    var c = "0";
    if(semn == true)
        c = "X";

    var pos = -1;
    if( playerTurn ){
        pos = parseInt(prompt(printtt() + "Acum, unde vrei sa pui?"));
        while(!valid(pos)){
            pos = parseInt(prompt(printtt() + "Spuneti o pozitie valida"));
        }
    }
    else pos = ComputerPos();

    tabla[pos - 1] = c;
    // if( !playerTurn ) alert(printtt());

    semn = !semn;
    playerTurn = !playerTurn;

    if( win() ){
        if( jucator == win() ) alert("The winner is You! Bravo!");
        else alert("Sorry, you lost, maybe next time");
        winning = true;
        break;
    }
}
if( !winning ) alert("Womp Womp. No-body won! It's a draw!");
alert(printtt());
