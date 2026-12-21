from utilities import theirpiece, castlepiece
from constants import WHITEPAWN_MOVES, BLACKPAWN_MOVES, ROOK_DIRECTIONS, BISHOP_DIRECTIONS, KNIGHT_MOVES, KING_MOVES
from board import makemove, undomove
from game_class import GameMove


#checks if its a legal move
def legalmove(state, move):
  if (
      theirpiece(state, state.board[move.start[0]][move.start[1]])
      and oppositepiece(state, move) #needs to be included
      and canmove(state, move)
  ):
      makemove(state, move)
      state.white = not state.white
      if check(state):
          state.white = not state.white
          undomove(state, move)
          return False
      state.white = not state.white
      undomove(state, move)
      return True
      
#checks the piece to move is moving legally
def canmove(state, move):
  piecetype = state.board[move.start[0]][move.start[1]]
  dr = move.end[0] - move.start[0]
  df = move.end[1] - move.start[1]
  #checks pawns are moving legally
  if piecetype.lower() == "p":
      if state.white:
          pawn_moves = WHITEPAWN_MOVES
      else:
          pawn_moves = BLACKPAWN_MOVES
      #for pawns moving one of two moves foward
      if(
          move.start[1] == move.end[1]
           and state.board[move.end[0]][move.end[1]] == "."
      ):
          if move.end[0]-move.start[0] == pawn_moves[0][0]:
              return True
          if(
              move.end[0]-move.start[0] == pawn_moves[2][0] 
              and ((state.white and move.start[0] == 6) or (not state.white and move.start[0] == 1))
              and state.board[
                  move.start[0] + pawn_moves[0][0]
              ][
                  move.start[1]
              ] == "."
          ):
              return True
          return False
      #for pawn captures
      elif (
          abs(move.start[1]-move.end[1]) == 1
          and move.end[0] - move.start[0] == pawn_moves[0][0]
      ):
          #normal pawn captures
          if (
              state.board[move.end[0]][move.end[1]] != "."
          ):
              return True
          #enpassant captures
          if (
              state.enpassantplace != None
              and state.enpassantplace[0] == move.start[0]
              and state.enpassantplace[1] == move.end[1]
              and state.enpassantnum == (state.movenum-1)
          ):
              return True
          return False
      else:
          return False
  #checks bishops are moving legally
  elif piecetype.lower() == "b":
      if (
          abs(move.start[1]-move.end[1]) == abs(move.start[0]-move.end[0])
          and clearpath(state, move, BISHOP_DIRECTIONS)
      ):
          return True
      else:
          return False
  #checks rooks are moving legally
  elif piecetype.lower() == "r":
      if (
          (move.start[1] == move.end[1] or move.start[0] == move.end[0])
          and clearpath(state, move, ROOK_DIRECTIONS)
      ):
          return True
      else:
          return False
  #checks queens are moving legally
  elif piecetype.lower() == "q":
      if (
          (move.start[1] == move.end[1]
          or move.start[0] == move.end[0]
          or abs(move.start[1]-move.end[1]) == abs(move.start[0]-move.end[0]))
          and clearpath(state, move, ROOK_DIRECTIONS + BISHOP_DIRECTIONS)
      ):
          return True
      else:
          return False
  #checks knights are moving legally
  elif piecetype.lower() == "n":
      if (dr, df) in KNIGHT_MOVES:
          return True
      else:
          return False
  #checks kings are moving legally
  elif piecetype.lower() == "k":
      if (dr,df) in ROOK_DIRECTIONS + BISHOP_DIRECTIONS:
          return True
      elif (
          abs(move.end[1]-move.start[1]) == 2
          and abs(move.end[0]-move.start[0]) == 0
      ):
          if (
              state.white
              and state.castling_rights["WK"]
          ):
              if (
                  move.end == (7, 6)
                  and state.castling_rights["WKR"]
                  and state.board[7][5] == "."
                  and state.board[7][6] == "."
                  and not check(state, (7, 5))
                  and not check(state, (7, 4))
              ):
                  return True
              elif (
                  move.end == (7, 2)
                  and state.castling_rights["WQR"]
                  and state.board[7][1] == "."
                  and state.board[7][2] == "."
                  and state.board[7][3] == "."
                  and not check(state, (7, 3))
                  and not check(state, (7, 4))
              ):
                  return True
              else:
                  return False
          elif (
              not state.white
              and state.castling_rights["BK"]
          ):
              if (
                  move.end == (0, 6)
                  and state.castling_rights["BKR"]
                  and state.board[0][5] ==  "."
                  and state.board[0][6] ==  "."
                  and not check(state, (0, 5))
                  and not check(state, (0, 4))
              ):
                  return True
              elif (
                  move.end == (0, 2)
                  and state.castling_rights["BQR"]
                  and state.board[0][1] == "."
                  and state.board[0][2] == "."
                  and state.board[0][3] == "."
                  and not check(state, (0, 3))
                  and not check(state, (0, 4))
              ):
                  return True
              else:
                  return False
          else:
              return False
      else:
          return False
  else:
      return False

#checks if the path is clear for a piece to move
def clearpath(state, move, piece_directions):
    for dr, df in piece_directions:
        column = move.start[1] + df
        row = move.start[0] + dr
        while 0 <= row <= 7 and 0 <= column <= 7:
            if(
                column == move.end[1]
                and row == move.end[0]
            ):
                 return True
            if state.board[row][column] != ".":
                break
            row += dr
            column += df
    return False

#ensures a player cannot capture their own pieces
def oppositepiece(state, move):
    if (
        state.board[move.end[0]][move.end[1]] == "."
    ):
        return True
    elif (
        state.white and
        state.board[move.end[0]][move.end[1]].islower()
    ):
        return True
    elif (
        not state.white and
        state.board[move.end[0]][move.end[1]].isupper()
    ):
        return True
    else:
        return False
        
#checks if a square is in check
def check(state, tobechecked = None):
  if tobechecked is None:
    tobechecked = state.whitekingposition if state.white else state.blackkingposition
  kingrank = tobechecked[0]
  kingfile = tobechecked[1]
  #checks for rooks and queens along the ranks and files
  for dr, df in ROOK_DIRECTIONS:
    if check_direction(state, kingrank, kingfile, dr, df, ("R", "Q")):
        return True
  #checks for bishops and queens along the diagonals
  for dr, df in BISHOP_DIRECTIONS:
    if check_direction(state, kingrank, kingfile, dr, df, ("B", "Q")):
        return True
  #checks for pawns
  if state.white:
    for dr, df in WHITEPAWN_MOVES[1::2]:
        if 0 <= kingrank + dr <= 7 and 0 <= kingfile + df <= 7:
            if state.board[kingrank + dr][kingfile + df] == "p":
                return True
  else:
    for dr, df in BLACKPAWN_MOVES[1::2]:
        if 0 <= kingrank + dr <= 7 and 0 <= kingfile + df <= 7:
            if state.board[kingrank + dr][kingfile + df] == "P":
                return True
  #checks for knights
  for dr, df in KNIGHT_MOVES:
    if 0 <= kingrank + dr <= 7 and 0 <= kingfile + df <= 7:
        if state.white and state.board[kingrank + dr][kingfile + df] == "n":
            return True
        if not state.white and state.board[kingrank + dr][kingfile + df] == "N":
            return True
  #checks for kings (for when checking moves ahead)
  for dr, df in ROOK_DIRECTIONS + BISHOP_DIRECTIONS:
    if 0 <= kingrank + dr <= 7 and 0 <= kingfile + df <= 7:
        if state.white and state.board[kingrank + dr][kingfile + df] == "k":
            return True
        if not state.white and state.board[kingrank + dr][kingfile + df] == "K":
            return True
  return False

#checks a direction for hostile pieces
def check_direction(state, kingrank, kingfile, rank_change, file_change, threat):
    temp_rank = kingrank + rank_change
    temp_file = kingfile + file_change
    while 0 <= temp_rank <= 7 and 0 <= temp_file <= 7:
        piece = state.board[temp_rank][temp_file]
        if state.white:
            threat = tuple(piece.lower() for piece in threat)
        if piece == ".":
            temp_rank += rank_change
            temp_file += file_change
            continue
        if piece in threat:
            return True
        break
    return False
    
#checks if the current player is in mate (check or stale)
def mate(state):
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
                    return False
                else:
                    continue
    return True
    
#checks if the game is a draw (incomplete)
def draw(state):
    if state.halfmove_clock >= 100:
        state.drawtype = "50-move rule"
        return True
    for hash in state.hashlist:
        if state.hashlist[hash] == 3:
            state.drawtype = "three-fold repition"
            return True
    white_material = 0
    black_material = 0
    for row in range(len(state.board)):
        for column in range(len(state.board[row])):
            piece = state.board[row][column]
            if piece == ".":
                continue
            elif piece.isupper() and white_material<1:
                if piece.upper() in ["Q", "R", "P"]:
                    white_material += 10
                elif piece.upper() == "N":
                    white_material += 0.4
                elif piece.upper() == "B":
                    white_material += 0.7
                if white_material > 1:
                    return False
            elif piece.islower() and black_material<1:
                if piece.upper() in ["Q", "R", "P"]:
                    black_material += 10
                elif piece.upper() == "N":
                    black_material += 0.4
                elif piece.upper() == "B":
                    black_material += 0.7
                if white_material > 1:
                    return False
            else:
                return False
    if white_material < 1 and black_material < 1:
        state.drawtype = "insufficient material"
        return True
    else:
        return False

#returns possible psuedo moves from a piece
def possiblemove(state, move):
    temp_moves = []
    piecetype = state.board[move.start[0]][move.start[1]]
    row = move.start[0]
    column = move.start[1]
    if state.board[row][column] == "P":
        for dr, df in WHITEPAWN_MOVES:
            if 0 <= row + dr <= 7 and 0 <= column + df <= 7:
                temp_moves.append(((row + dr), (column + df)))
        return temp_moves
    elif state.board[row][column] == "p":
        for dr, df in BLACKPAWN_MOVES:
            if 0 <= row + dr <= 7 and 0 <= column + df <= 7:
                temp_moves.append(((row + dr), (column + df)))
        return temp_moves
    elif state.board[row][column].upper() == "N":
        for dr, df in KNIGHT_MOVES:
            if 0 <= row + dr <= 7 and 0 <= column + df <= 7:
                if(
                    (piecetype.isupper() and state.board[row+dr][column+df].isupper())
                    or (piecetype.islower() and state.board[row+dr][column+df].islower())
                    ):
                    continue
                temp_moves.append(((row + dr), (column + df)))
        return temp_moves
    elif state.board[row][column].upper() == "K":
        for dr, df in KING_MOVES:
            if 0 <= row + dr <= 7 and 0 <= column + df <= 7:
                if(
                    (piecetype.isupper() and state.board[row+dr][column+df].isupper())
                    or (piecetype.islower() and state.board[row+dr][column+df].islower())
                    ):
                    continue
                temp_moves.append(((row + dr), (column + df)))
        return temp_moves
    elif state.board[row][column].upper() == "R":
        for dr, df in ROOK_DIRECTIONS:
            slidemove(state, move, dr, df, temp_moves)
        return temp_moves
    elif state.board[row][column].upper() == "B":
        for dr, df in BISHOP_DIRECTIONS:
            slidemove(state, move, dr, df, temp_moves)
        return temp_moves
    elif state.board[row][column].upper() == "Q":
        for dr, df in ROOK_DIRECTIONS + BISHOP_DIRECTIONS:
            slidemove(state, move, dr, df, temp_moves)
        return temp_moves
    else:
        return temp_moves
        
#returns possible moves for sliding pieces
def slidemove(state, move, dr, df, temp_moves):
    row = move.start[0]
    column = move.start[1]
    piecetype = state.board[row][column]
    while 0 <= row + dr <= 7 and 0 <= column + df <= 7:
        if (
            (piecetype.isupper() and state.board[row+dr][column+df].isupper())
            or (piecetype.islower() and state.board[row+dr][column+df].islower())
        ):
            break
        temp_moves.append(((row + dr), (column + df)))
        if (
            state.board[row+dr][column+df] != "."
        ):
            break
        row += dr
        column += df
        
#checks if the game has ended
def the_end(state):
    mates = mate(state)
    if check(state):
        state.check = True
    else:
        state.check = False
    if mates and state.check:
        state.checkmate = True
    else:
        state.checkmate = False
    if mates and not state.check:
        state.stalemate = True
        state.drawtype = "Stalemate"
    else:
        state.stalemate = False
    if draw(state):
        state.draw = True
    else:
         state.draw = False
    if state.checkmate or state.stalemate or state.draw:
         state.end = True
    else:
        state.end = False
    return