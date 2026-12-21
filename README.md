# Chess Engine

Amateur chess engine (estimated at around 700-1000 Elo) made in Python with an HTML interface

## Features

- Interactive HTML chessboard with a simpler terminal interface
- Legal move generation and detection
- Position evaluation
- Selects moves using a minimax algorithm (currently set to depth 4)
- Use zobrist hashing to generate position hashes for different chess positions in order to detect draws by repetition
- Understands all pieces, en passant, double pawn pushes, castling, handling checks and terminal results
- Understands all checkmates, stalemates, 3-fold repetition draws, insufficient material draws, 50-move rule and has a resignation feature (although does not have a timer)

## Technologies

- Python
- JavaScript
- HTML
- CSS

## Installation

### Prerequisites

- Python 3
- Git (optional, for cloning the repository)

### Setup

1. Clone or download the repository.
2. Open a terminal in the project folder.
3. Create a virtual environment.

   ```bash
   python3 -m venv .venv
   ```

4. Activate the virtual environment on macOS or Linux.

   ```bash
   source .venv/bin/activate
   ```

5. Install the dependencies.

   ```bash
   python3 -m pip install -r requirements.txt
   ```

## Running the Web Interface

From the project folder, run

```bash
python3 "Python Engine/server.py"
```

Then open `Web/index.html` in your browser.

Keep the terminal running while playing.

## Running the Terminal Interface

```bash
python3 "Python Engine/terminal.py"
```

## Security considerations

The project is designed for local use and should not be exposed to the public internet until further security measures are added, due to the following reasons:
- The Flask server currently permits cross-origin requests from all origins.
- The API does not implement authentication or rate limiting. 
- Game state is shared between requests.
- Input validation could be strengthened.

## Known issues

- Captures may not reset the 50-move clock
- The starting position may not be counted towards threefold repetition
- Invalid coordinates such as a0 may pass input validation and may cause an error

## Future improvements
 
- The Zobrist hashing could be used to optimise the minimax
- The webpage is still primative and could be improved
- Evaluation function is still basic and could be developed further or optimised to improve the engine's quality of moves and search speed
- A move timer

## AI Assistance

Most of the code was handwritten. AI tools were used to write short snippets, learning, debugging, code review and documentation