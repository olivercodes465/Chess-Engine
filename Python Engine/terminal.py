import random
from utilities import checkfile, checkrank, revertcheck, validformat, theirpiece, castlepiece
from board import makemove, undomove, movename
from legal import legalmove, check, mate, draw, possiblemove, the_end
from engine import bestmove
from constants import PIECE_SYMBOLS
from game_class import GameState, GameMove
from zobrist import generate_position_hash
    

state = GameState()
state.current_hash = generate_position_hash(state)
move = GameMove(None, None, None, None, None)
option = None
print("Welcome to Chess!")
print("Please select an option:")
print("1. Play")
print("2. Exit")
while option != "1" and option != "2":
  option = input()
  if option  == "1":
    print("Starting game...")
  elif option == "2":
    print("Exiting...")
    end = True
  else:
    print("Invalid option. Please try again.")

computer_white = random.choice([True, False])
if computer_white:
  print("Computer is playing as white.")
  print("You are playing as black.")
  state.computer_move = True
else:
  print("Computer is playing as black.")
  print("You are playing as white.")
  state.computer_move = False
for row in state.board:
  for piece in row:
    if piece != ".":
      piece = PIECE_SYMBOLS[piece]
    print(piece, end=" ")
  print("")
print("")
while not state.end:
  illegal = False
  if state.computer_move:
    print("Thinking...")
    move = bestmove(state)
    makemove(state, move)
  else:
      print("Your move:")
      whichpiece = input("Start: ")
      whereto = input("End: ")
      if validformat(whichpiece) and validformat(whereto):
        start = (checkrank(whichpiece), checkfile(whichpiece))
        end = (checkrank(whereto), checkfile(whereto))
        capture = state.board[end[0]][end[1]]
        piecetype = state.board[start[0]][start[1]]
        move = GameMove(start, end, capture, piecetype, state.white)
        if legalmove(state, move):
          if(
              state.board[move.start[0]][move.start[1]].lower() == "p"
              and (move.end[0] == 0 or move.end[0] == 7)
          ):
            while move.promote not in ["Q", "R", "B", "N"]:
              move.promote = input("Promote to (Q/R/B/N): ").upper()
          makemove(state, move)
        else:
          print("Illegal move. Please try again.")
          illegal = True
      else:
        print("Invalid format. Please try again.")
        illegal = True
  if not illegal:
    the_end(state)
    movename(state, move)
    state.computer_move = not state.computer_move
if state.draw or state.stalemate:
   print("Draw!")
   if state.stalemate:
      print("Stalemate!")
if state.drawtype != None:
  print(f"Draw by {state.drawtype}!")
if state.checkmate:
  if state.white:
    print("Black wins!")
  else:
    print("White wins!")
print("Game over.")