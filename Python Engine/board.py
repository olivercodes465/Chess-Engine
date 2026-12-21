from utilities import revertcheck, theirpiece, castlepiece
from constants import PIECE_SYMBOLS
from zobrist import update_hash

#adjuts state to reflect the move
def makemove(state, move):
    state.board[move.end[0]][move.end[1]] = state.board[move.start[0]][move.start[1]]
    state.board[move.start[0]][move.start[1]] = "."
    #checks whether the king or rook has moved and removes castling rights if they have
    move.old_castling_rights = dict(state.castling_rights)
    if (
      move.piecetype.upper() == "K"
      or move.piecetype.upper() == "R"
      or move.capture.upper() == "R"
    ):
        if (
          move.piecetype.upper() == "K"
          or move.piecetype.upper() == "R"
        ):
          key = castlepiece(move.start)
          if key != None:
              state.castling_rights[key] = False
        if (
          move.capture.upper() == "R"
        ):
          key = castlepiece(move.end)
          if key != None:
              state.castling_rights[key] = False
    #checks if a pawn has moved two squares and sets enpassant
    if move.piecetype.upper() == "P" and abs(move.start[0]-move.end[0]) == 2:
        move.old_enpassantnum = state.enpassantnum
        move.old_enpassantplace = state.enpassantplace
        state.enpassantnum = state.movenum
        state.enpassantplace = move.end
    #checks if a pawn has captured enpassant and removes the captured pawn
    if (
      move.piecetype.upper() == "P"
      and abs(move.start[1]-move.end[1]) == 1
      and move.capture == "."
    ):
        state.board[state.enpassantplace[0]][state.enpassantplace[1]] = "."
        move.enpassant = True
        move.capture = "p" if state.white else "P"
    #keeps track of where the king is
    if move.piecetype.upper() == "K":
        if state.white:
            state.whitekingposition = move.end
        else:
            state.blackkingposition = move.end
    #checks if a pawn has been promoted and promotes it
    if move.promote != None:
        state.board[move.end[0]][move.end[1]] = move.promote if state.white else move.promote.lower()
        move.promote = move.promote if state.white else move.promote.lower()
    #moves the rooks if the king castles
    if (
      move.piecetype.upper() == "K"
      and abs(move.start[1]-move.end[1]) == 2
    ):
        move.castle = True
        if state.white: 
            state.white_castled = True 
        else: 
            state.black_castled = True
        if move.end == (7, 6):
            state.board[7][5] = state.board[7][7]
            state.board[7][7] = "."
        elif move.end == (7, 2):
            state.board[7][3] = state.board[7][0]
            state.board[7][0] = "."
        elif move.end == (0, 6):
            state.board[0][5] = state.board[0][7]
            state.board[0][7] = "."
        elif move.end == (0, 2):
            state.board[0][3] = state.board[0][0]
            state.board[0][0] = "."
    move.old_hash = state.current_hash
    move.old_halfmove_clock = state.halfmove_clock
    move.old_hashlist = dict(state.hashlist)
    state.current_hash = update_hash(state, move)
    state.halfmove_clock += 1
    if move.piecetype.lower() == "p":
        state.halfmove_clock = 0
    state.hashlist[state.current_hash] = state.hashlist.get(state.current_hash, 0) + 1
    if(
        move.piecetype.lower() == "p"
        or move.capture != "."
    ):
        state.hashlist = {}
    #setting up the next move
    state.white = not state.white
    state.movenum = state.movenum + 1


#reverts state to before the move
def undomove(state, move):
    state.movenum = state.movenum - 1
    state.white = not state.white
    state.hashlist = dict(move.old_hashlist)
    state.halfmove_clock = move.old_halfmove_clock
    state.current_hash = move.old_hash
    #moves the rooks back if the king castled
    state.current_hash = move.old_hash
    if (
    move.piecetype.upper() == "K"
    and abs(move.start[1]-move.end[1]) == 2
    ):
        move.castle = True
        if state.white: 
            state.white_castled = False 
        else: 
            state.black_castled = False
        if move.end == (7, 6):
            state.board[7][7] = state.board[7][5]
            state.board[7][5] = "."
        elif move.end == (7, 2):
            state.board[7][0] = state.board[7][3]
            state.board[7][3] = "."
        elif move.end == (0, 6):
            state.board[0][7] = state.board[0][5]
            state.board[0][5] = "."
        elif move.end == (0, 2):
            state.board[0][0] = state.board[0][3]
            state.board[0][3] = "."
    #unpromotes the pawn if it was promoted
    if move.promote != None:
        state.board[move.end[0]][move.end[1]] = move.piecetype    
    #keeps track of where the king is
    if move.piecetype.upper() == "K":
        if state.white:
            state.whitekingposition = move.start
        else:
            state.blackkingposition = move.start
    #returns the captured pawn if the pawn captured enpassant
    if(
      move.enpassant
    ):
        state.board[state.enpassantplace[0]][state.enpassantplace[1]] = move.capture
        move.capture = "."
    #restores old information about available enpassants
    if move.piecetype.upper() == "P" and abs(move.start[0]-move.end[0]) == 2:
        state.enpassantnum = move.old_enpassantnum
        state.enpassantplace = move.old_enpassantplace
    #restores castling rights if the king or rook moved
    state.castling_rights = dict(move.old_castling_rights)
    state.board[move.start[0]][move.start[1]] = state.board[move.end[0]][move.end[1]]
    state.board[move.end[0]][move.end[1]] =  move.capture
        
#prints the move in algebraic notation
def movename(state, move):
    x = ""
    equals = ""
    check = ""
    for row in state.board:
        for piece in row:
            if piece != ".":
                piece = PIECE_SYMBOLS[piece]
            print(piece, end=" ")
        print("")
    print(" ")
    if state.movenum % 2 == 1:
        print("")
        print(f"{str((state.movenum // 2)+1)}: ", end=" ")
    else:
        print("")
        print(f"{str((state.movenum // 2))}: ", end=" ")
    if state.draw:
        return
    if move.white_turn:
        print("White:")
    else:
        print("Black:")
    if move.castle:
         if move.end[1] == 6:
            print("O-O")
            return
         elif move.end[1] == 2:
            print("O-O-O")
            return
    if move.promote != None:
        equals = "=" + move.promote
    if  state.checkmate:
        check = "#"
    elif state.check and not state.checkmate:
         check = "+"
    else:
         check = ""
    if move.capture != ".":
        if move.piecetype.upper() == "P":
            x = chr(ord('a') + move.start[1]) + "x"
        else:
            x = "x"
    piecetype = move.piecetype
    symbol  = PIECE_SYMBOLS[piecetype]
    name = (f"{symbol} {x}{revertcheck(move.end[1], 0, move.end[0], 0)}{equals}{check}")
    print(name)
    return name
