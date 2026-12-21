# Chess Engine

Amateur chess engine made in Python with a HTML interface

## Features

-Interactive HTML interface to represent the chess board and has a simpler terminal interface
-Can detect and generate legal moves
-Can evaluate positions
-Evaluated based legal move using a minimax algorithm (currently set to depth 4)
-Use zobrist hashing to generate unique identifiers for different chess positions in order to detect draw by repetitions (could be later used to optimise the minimax)
-Understands all pieces, en passant, double pawn pushes, castling, handling checks and terminal results
-Understands all checkmates, stalemates, 3-fold repetition draws, insufficient material draws, 50-move rule and has a resignation features (although does not have a timer)

## Technologies

-Python
-JavaScript
-HTML
-CSS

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