from legal import possiblemove, legalmove, the_end, check
from board import makemove, undomove
import random
from game_class import GameMove
from constants import PIECE_VALUES, KNIGHT_SQUARE_VALUES, BISHOP_SQUARE_VALUES, ROOK_SQUARE_VALUES, QUEEN_SQUARE_VALUES, ROOK_DIRECTIONS, BISHOP_DIRECTIONS, KING_MOVES, KNIGHT_MOVES, WHITEPAWN_MOVES, BLACKPAWN_MOVES

#returns the best move that the computer ca  make
def bestmove(state):
  possible_moves = get_possible_moves(state)
  best_move = None
  best_value = float('-inf')
  for move in possible_moves:
    makemove(state, move)
    move_value = minimax(state, 3, float('-inf'), float('inf'), False)
    undomove(state, move)
    if best_move is None or move_value > best_value:
      best_value = move_value
      best_move = move
  return best_move

#evaluates a move
def minimax(state, depth, alpha, beta, maximizing_player):
  the_end(state)
  if depth  == 0 or state.end:
    return evaluate(state, depth)
  if maximizing_player:
    max_eval = float('-inf')
    for move in get_possible_moves(state):
      makemove(state, move)
      eval = minimax(state, depth - 1, alpha, beta, False)
      undomove(state, move)
      max_eval = max(max_eval, eval)
      alpha = max(alpha, eval)
      if beta <= alpha:
        break
    return max_eval
  else:
    min_eval = float('inf')
    for move in get_possible_moves(state):
      makemove(state, move)
      eval = minimax(state, depth - 1, alpha, beta, True)
      undomove(state, move)
      min_eval = min(min_eval, eval)
      beta = min(beta, eval)
      if beta <= alpha:
        break
    return min_eval

#returns all possible legal moves for the current player
def get_possible_moves(state):
  possible_moves = []
  for row in range(len(state.board)):
    for column in range(len(state.board[row])):
        temp_piecetype = state.board[row][column]
        #checks if the piece is the same colour as the king
        if (
            temp_piecetype == "."
            or (state.white and temp_piecetype.islower())
            or (not state.white and temp_piecetype.isupper())
        ):
            continue
        #iterates through possible moves for each piece
        move = GameMove((row, column), None, None, temp_piecetype, state.white)
        temp_moves = possiblemove(state, move)
        for end in temp_moves:
            move = GameMove((row, column), (end[0], end[1]), state.board[end[0]][end[1]], temp_piecetype, state.white)
            if legalmove(state, move):
              if move.piecetype.upper() == "P" and (move.end[0] == 0 or move.end[0] == 7):
                for promote in ["Q", "R", "B", "N"]:
                  temp_promote = promote if state.white else promote.lower()
                  move = GameMove((row, column), (end[0], end[1]), state.board[end[0]][end[1]], temp_piecetype, state.white)
                  move.promote = temp_promote
                  possible_moves.append(move)
                continue
              possible_moves.append(move)
            else:
                continue
  possible_moves.sort(key=capture_value)
  return possible_moves

def capture_value(move):
  if move.capture is None:
    return 0
  if move.capture == ".":
    return 0
  elif move.capture.upper() == "K":
    print("Warning - unexpected king capture (this should not be possible)")
    return 0
  else:
    return -PIECE_VALUES[move.capture.upper()]

#evaluates the board from the computers perspective
def evaluate(state, depth):
   value = whiteposition(state, depth)
   if state.computer_move:
     return value
   else:
     return value*-1

#evaluates the board from the white perspective
def whiteposition(state, depth):
  total_material = 0
  total_mobility = 0
  total_position = 0
  total_king_safety = 0
  total_pawn_structure = 0
  total_control = 0
  if state.end:
    if  state.checkmate:
      if state.white:
        return -6_000_000 - depth
      else:
        return 6_000_000 + depth
    elif state.stalemate or state.draw:
      return 0
    else:
      print("Error")
  for row in range(8):
    for column in range(8):
      piecetype = state.board[row][column]
      if piecetype == ".":
        continue
      move = GameMove((row, column), None, None, piecetype, piecetype.isupper())
      temp_moves = possiblemove(state, move)
      total_material += material(state, piecetype)
      if piecetype.upper() in ["N", "B", "R", "Q"]:
        total_position += position(state, piecetype, row, column)
      if piecetype.upper() in ["B", "R", "Q"]:
        total_mobility += mobility(state, piecetype, row, column, temp_moves)
      if piecetype.upper() == "K":
        total_king_safety += king_safety(state, row, column, temp_moves)
      if piecetype.upper() == "P":
        total_pawn_structure += pawn_structure(state, piecetype, row, column)
      if piecetype != ".":
        total_control += control(state, piecetype, row, column, temp_moves)
  value = 0
  value = value + total_material * 150
  value = value + total_position *1
  value = value + total_king_safety *1
  value = value + total_pawn_structure *1
  value = value + total_mobility *2
  value = value + total_control *1
  return value

#evaluates the material on the board
def material(state, piecetype):
  if piecetype.isupper():
      return PIECE_VALUES.get(piecetype.upper(), 0)
  else:
      return PIECE_VALUES.get(piecetype.upper(), 0) * -1
    
#evaluates the position of the pieces on the board relative to piece sqaure tables
def position(state, piecetype, row, column):
  value = 0
  if piecetype.upper() == "N":
    values = KNIGHT_SQUARE_VALUES
  elif piecetype.upper() == "B":
    values = BISHOP_SQUARE_VALUES
  elif piecetype.upper() == "R":
    values = ROOK_SQUARE_VALUES
  elif piecetype.upper() == "Q":
    values = QUEEN_SQUARE_VALUES
  else:
    return 0
  if piecetype.islower():
    row = 7 - row
    column = 7 - column
  value = values[row][column]
  if piecetype.islower():
    value = value * -1
  return value
  
#evaluates the king safety
def king_safety(state, row, column, temp_moves):
  value = 0
  kingposition = (row, column)
  piecetype = state.board[row][column]
  if check(state, (row, column)):
    value -= 150
  for dr, df in ROOK_DIRECTIONS + BISHOP_DIRECTIONS:
    if 0 <= kingposition[0] + dr <= 7 and 0 <= kingposition[1] + df <= 7:
      if check(state, (kingposition[0] + dr, kingposition[1] + df)):
        value -= 5
  value += (len(temp_moves)*5)
  for dr, df in ROOK_DIRECTIONS + BISHOP_DIRECTIONS:
    if 0 <= kingposition[0] + dr <= 7 and 0 <= kingposition[1] + df <= 7:
      if(
        piecetype.isupper() 
        and (state.board[kingposition[0] + dr][kingposition[1] + df] == "." or state.board[kingposition[0] + dr][kingposition[1] + df].islower())
        ):
        value -= 3
      elif(
        piecetype.islower()
        and (state.board[kingposition[0] + dr][kingposition[1] + df] == "." or state.board[kingposition[0] + dr][kingposition[1] + df].isupper())
      ):
        value -= 3
      else:
        continue
  if(
  (piecetype.isupper() and state.white_castled)
  or (piecetype.islower() and state.black_castled)
  ):
    value += 20
  if piecetype.islower():
    value = value * -1
  return value
  
#evaluates the pawn structure
def pawn_structure(state, piecetype, row, column):
  value = 0
  passerpawn = True
  isolated_pawn = True
  for temp_row in range(8):
    if(
      piecetype.isupper() and ((column-1 >= 0 and state.board[temp_row][column-1] == "P") or (column+1 <= 7 and state.board[temp_row][column+1] == "P"))
      or piecetype.islower() and ((column-1 >= 0 and state.board[temp_row][column-1] == "p") or (column+1 <= 7 and state.board[temp_row][column+1] == "p"))
      ):
        isolated_pawn = False
    if piecetype.isupper() and temp_row <= row:
      continue
    if not piecetype.isupper() and temp_row >= row:
      continue
    #checks if there is a pawn in front of the pawn
    if(
      (piecetype.isupper() and state.board[temp_row][column] == "P")
      or (piecetype.islower() and state.board[temp_row][column] == "p")
    ):
      value -= 10
    #checks if its  passerpawn (needs to iterate)
    if(
      (piecetype.isupper() and (state.board[temp_row][column] == "p"
                        or (column-1 >= 0 and state.board[temp_row][column-1] == "p")
                        or (column+1 <= 7 and state.board[temp_row][column+1] == "p")))
      or (piecetype.islower() and (state.board[temp_row][column] == "P"
                                or (column-1 >= 0 and state.board[temp_row][column-1] == "P")
                                or (column+1 <= 7 and state.board[temp_row][column+1] == "P")))
    ):
      passerpawn = False
  if passerpawn:
    if piecetype.isupper():
      value += (7 - row) * 10
    else:
      value += row * 10
  if isolated_pawn:
    value -= 10
  value += (row * 3) if piecetype.isupper() else ((7 - row) * 3)
  if(state.movenum < 10 
     and (column == 3 or column == 4)
     and (row == 3 or row == 4)
     ):
    value += 20
  if piecetype.islower():
    value = value * -1
  return value
  
#evalutes how many potential moves a piece has
def mobility(state, piecetype, row, column, temp_moves):
  value = len(temp_moves)
  if piecetype.islower():
    value = value * -1
  return value
    
#evaluates central control/threatening captures
def control(state, piecetype, row, column, temp_moves):
  value = 0
  for end in temp_moves:
     if(
       (piecetype.isupper() and state.board[end[0]][end[1]].islower())
       or (piecetype.islower() and state.board[end[0]][end[1]].isupper())
     ):
       value += PIECE_VALUES.get(state.board[end[0]][end[1]].upper(), 0)
     if(
       (piecetype.isupper() and (end[0] == 3 or end[0] == 4) and (end[1] == 3 or end[1] == 4))
       or (piecetype.islower() and (end[0] == 3 or end[0] == 4) and (end[1] == 3 or end[1] == 4))
     ):
       value += 5
  if piecetype.islower():
    value = value * -1
  return value