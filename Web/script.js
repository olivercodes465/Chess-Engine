const piecesymbols = {
    "P": "♟︎",
    "N": "♞",
    "B": "♝",
    "R": "♜",
    "Q": "♛",
    "K": "♚",
    "p": "♟︎",
    "n": "♞",
    "b": "♝",
    "r": "♜",
    "q": "♛",
    "k": "♚"
};

function sendToPython(data) {
    return fetch("http://127.0.0.1:5000/start", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json());
}

function updateBoard(board, moveStart, moveEnd) {
    let update = []
    for (let row = 0; row < 8; row++) {
        for (let column = 0; column < 8; column++) {
            let buttonID = String.fromCharCode(97 + column) + (8 - row);
            update.push(`Updating square ${buttonID} with piece ${board[row][column]}`);
            let piece = board[row][column];
            let button = document.getElementById(buttonID);
            button.style.backgroundColor = "";
            if (moveStart !== null && moveEnd !== null) {
                if (buttonID === moveStart || buttonID === moveEnd) {
                    button.style.backgroundColor = "#F6D743";
                }
            }
            if (piece === ".") {
                button.textContent = "";
                button.style.color = "";
                continue;
            }
            let symbol = piecesymbols[piece];
            button.textContent = symbol;
            if(
                piece === piece.toUpperCase()
                && piece !== piece.toLowerCase()
            ) {
                button.style.color = "white";
            }
            else {
                button.style.color = "black";
            }
        }
    }
    console.log(update);
}

function handleGameResult(data) {
    if (data.result === 'continue') {
        return false;
    } else if (data.result === 'checkmate') {
        alert(`Checkmate! ${data.winner} wins!`);
        gameOver = true;
        if (data.winner === 'player') {
            document.getElementById("player-color").textContent = "Winner";
            document.getElementById("bot-color").textContent =  "Loser";
            document.querySelectorAll('.light').forEach(el => {
                el.style.backgroundColor = 'green';
            });
            document.querySelectorAll('.dark').forEach(el => {
                el.style.backgroundColor = 'purple';
            });
        } else {
            document.getElementById("player-color").textContent = "Loser";
            document.getElementById("bot-color").textContent =  "Winner";
            document.querySelectorAll('.light').forEach(el => {
                el.style.backgroundColor = 'darkred';
            });
        }
    } else if (data.result === 'stalemate') {
        alert("Stalemate! The game is a draw.");
        gameOver = true;
        document.querySelectorAll('.light').forEach(el => {
                el.style.backgroundColor = 'lightgray';
            });
            document.querySelectorAll('.dark').forEach(el => {
                el.style.backgroundColor = 'darkgray';
            });
    } else if (data.result === 'draw') {
        alert(`The game is a draw by ${data.drawtype}.`);
        gameOver = true;
        document.querySelectorAll('.light').forEach(el => {
                el.style.backgroundColor = 'lightgray';
            });
            document.querySelectorAll('.dark').forEach(el => {
                el.style.backgroundColor = 'darkgray';
            });
    return true;
    }
}

const board = document.getElementById("chessboard");
console.log("creating board");
creating_board = []
for (let row = 0; row < 8; row++) {
    for (let column = 0; column < 8; column++) {
        const square = document.createElement("div");
        square.classList.add("square");
        if ((row + column) % 2 === 0) {
            square.classList.add("light");
        } else {
            square.classList.add("dark");
        }
        const button = document.createElement("button");
        let buttonID = String.fromCharCode(97 + column) + (8-row);
        creating_board.push(`Creating button with ID ${buttonID}`);
        button.id = buttonID;
        button.style.width = "100%";
        button.style.height = "100%";
        square.appendChild(button);
        board.appendChild(square);
    } 
}
console.log(creating_board);

let squares = document.querySelectorAll(".square");
squares.forEach(function(square) {
    const button = square.querySelector("button");
})
let computermove = true;
let gameOver = false;
sendToPython({ action: "start" })
.then(data => {
    console.log(data);
    if (data.error === "overload") {
        alert("Server is busy, refresh and try again")
        return;
    }
    if (data.player_white === false) {
        board.classList.add("flipped");
        let startSquare = data.move[0];
        let endSquare = data.move[1];
        document.getElementById("player-color").textContent = "Black";
        document.getElementById("bot-color").textContent = "White";
        updateBoard(data.board, startSquare, endSquare);
    } else {
        board.classList.remove("flipped");
        document.getElementById("player-color").textContent = "White";
        document.getElementById("bot-color").textContent = "Black";
        updateBoard(data.board, null, null);
    }
    computermove = false;
});
let moveStart = null;
let moveEnd = null;
let resign = false;
const resign_button = document.getElementById("resign");
resign_button.addEventListener("click", function() {
    computermove = true;
    resign = true;
    document.getElementById("player-color").textContent = "Loser";
    document.getElementById("bot-color").textContent =  "Winner";
    document.querySelectorAll('.light').forEach(el => {
        el.style.backgroundColor = 'darkred';
    });
    alert("You lost by resignation")
});
squares.forEach(function(square) {
    const button = square.querySelector("button");
    button.addEventListener("click", function() {
        if (!computermove && !gameOver) {
            if (moveStart === null) {
                moveStart = button.id;
                document.getElementById(moveStart).style.backgroundColor = "lightblue";
            } else if (moveStart === button.id) {
                moveStart = null;
                button.style.backgroundColor = "";
            } else {
                moveEnd = button.id;
                sendToPython({
                    action: "playermove",
                    start: moveStart,
                    end: moveEnd
                })
                .then(data => {
                    console.log(data);
                    if (data.legal) {
                        updateBoard(data.board, moveStart, moveEnd);
                        moveStart = null;
                        moveEnd = null;
                        computermove = true;
                        let stop = handleGameResult(data)
                        if (stop) {
                            return;
                        }
                        if (!gameOver) {
                            sendToPython({ action: "computermove" })
                            .then(data => {
                                console.log(data);
                                moveStart = data.move[0];
                                moveEnd = data.move[1];
                                updateBoard(data.board, moveStart, moveEnd);
                                moveStart = null;
                                moveEnd = null;
                                computermove = false;
                                setTimeout(() => {
                                    handleGameResult(data);
                                }, 500);
                            });
                        } else {
                            alert("The game is over. Please refresh the page to start a new game.");
                        }
                    } else {
                        alert("Illegal move. Please try again.");
                        let startButton = document.getElementById(moveStart);
                        let endButton = document.getElementById(moveEnd);
                        startButton.style.backgroundColor = "darkred";
                        endButton.style.backgroundColor = "darkred";
                        setTimeout(() => {
                            startButton.style.backgroundColor = "";
                            endButton.style.backgroundColor = "";
                        }, 1000);
                        moveStart = null;
                        moveEnd = null;
                    }
                });
            }
        } else {
            if (resign) {
                alert("You have resigned, refresh to start again");
            } else if (gameOver) {
                alert("The game is over. Please refresh the page to start a new game.");
            } else {
                alert("Please wait for the computer to make its move.");
            }
        }
    });
});