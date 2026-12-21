from flask import Flask, request, jsonify
from flask_cors import CORS
import random
from engine import bestmove
from game_class import GameMove, GameState
from board import makemove, movename
from utilities import validformat, checkrank, checkfile, revertcheck
from legal import check, legalmove, mate, the_end
from zobrist import generate_position_hash

app = Flask(__name__)
CORS(app)
state = GameState()
state.current_hash = generate_position_hash(state)
running = False


@app.route('/start', methods=['POST'])
def start():
    global running
    print("THIS IS RUNNING")
    data = request.get_json()
    if data.get('action') == 'start' and not running:
        running = True
        state.__init__()
        state.current_hash = generate_position_hash(state)
        player_white = random.choice([True, False])
        state.computer_move = not player_white
        data = {
            'message': 'Game started',
            'player_white': player_white,
            'board': state.board,
            'movenum': state.movenum
        }
        print(f"Player is {'white' if player_white else 'black'}")
        if not player_white:
            move = bestmove(state)
            makemove(state, move)
            start_square = revertcheck(move.start[1], 0, move.start[0], 0)
            end_square = revertcheck(move.end[1], 0, move.end[0], 0)
            print(f"Computer moved from {start_square} to {end_square}")
            data['move'] = (start_square, end_square)
            data['board'] = state.board
            data['movename'] = movename(state, move)
    elif data.get('action') == 'playermove' and not running:
        running = True
        print("Player move")
        whichpiece = data.get('start')
        whereto = data.get('end')
        data = {
            'message': "Move proccessed",
            'board': state.board,
            'game_over': False
        }
        if validformat(whichpiece) and validformat(whereto):
                start = (checkrank(whichpiece), checkfile(whichpiece))
                end = (checkrank(whereto), checkfile(whereto))
                capture = state.board[end[0]][end[1]]
                piecetype = state.board[start[0]][start[1]]
                move = GameMove(start, end, capture, piecetype, state.white)
                if legalmove(state, move):
                    if end[0] == 0 and piecetype == 'P':
                        print("White pawn promotion")
                        move.promote = 'Q'
                    elif end[0] == 7 and piecetype == 'p':
                        print("Black pawn promotion")
                        move.promote = 'q'
                    makemove(state, move)
                    print(state.current_hash)
                    print(generate_position_hash(state, move))
                    legal = True
                    the_end(state)
                    if state.end:
                        print("Game over")
                        data['game_over'] = True
                        if mate(state) and check(state):
                            print("Player wins by checkmate")
                            data['result'] = 'checkmate'
                            data['winner'] = 'player'
                        elif mate(state):
                            print("Game ends in a stalemate")
                            data['result'] = 'stalemate'
                            data['winner'] = 'none'
                        else:
                            print("Game ends in a draw")
                            data['result'] = 'draw'
                            data['drawtype'] = state.drawtype
                    else:
                        data['result'] = 'continue'
                else:
                    print("Illegal move attempted")
                    legal = False
        else:
            print("Invalid format attempted")
            legal = False
        data['legal'] = legal
        data['movename'] = movename(state, move) if legal else None
    elif data.get('action') == 'computermove' and not running:
        running = True
        print("Computer move")
        move = bestmove(state)
        makemove(state, move)
        start_square = revertcheck(move.start[1], 0, move.start[0], 0)
        end_square = revertcheck(move.end[1], 0, move.end[0], 0)
        print(f"Computer moved from {start_square} to {end_square}")
        data['board'] = state.board
        data['move'] = (start_square, end_square)
        the_end(state)
        data['movename'] = movename(state, move)
        if state.end:
            print("Game over")
            data['game_over'] = True
            if state.checkmate:
                print("Computer wins by checkmate")
                data['result'] = 'checkmate'
                data['winner'] = 'computer'
            elif state.stalemate:
                print("Game ends in a stalemate")
                data['result'] = 'stalemate'
                data['winner'] = 'none'
            else:
                print("Game ends in a draw")
                data['result'] = 'draw'
                data['drawtype'] = state.drawtype
        else: 
            data['result'] = 'continue'
    else:
        print("Someones begging it")
        data = {
            'error': "overload"
        }
    running = False
    return jsonify(data)
app.run()