import random

random.seed(12345)
pieces = [
    "P", "B", "N", "R", "Q", "K",
    "p", "b", "n", "r", "q", "k"
]
ZOBRIST = {
    "black_move": random.getrandbits(64),
    "castling_rights": {
        "WKR": random.getrandbits(64),
        "WQR": random.getrandbits(64),
        "BKR": random.getrandbits(64),
        "BQR": random.getrandbits(64)
    },
    "en_passant_available": {
        0: random.getrandbits(64),
        1: random.getrandbits(64),
        2: random.getrandbits(64),
        3: random.getrandbits(64),
        4: random.getrandbits(64),
        5: random.getrandbits(64),
        6: random.getrandbits(64),
        7: random.getrandbits(64),
    },
}

for piece in pieces:
        grid = [[random.getrandbits(64) for _ in range(8)] for _ in range(8)]
        ZOBRIST[piece] = grid

def generate_position_hash(state, move=None):
    position_hash = 0
    for column in range(len(state.board)):
        for row in range(len(state.board)):
            piece = state.board[row][column]
            if piece != ".":
                position_hash = position_hash ^ ZOBRIST[piece][row][column]
    if move is None:
        for right in ["WKR", "WQR", "BKR", "BQR"]:
            position_hash = position_hash ^ ZOBRIST["castling_rights"][right]
    else:
        if not state.white:
            position_hash = position_hash ^ ZOBRIST["black_move"]
        for right, king in [("WKR", "WK"), 
                      ("WQR", "WK"), 
                      ("BKR", "BK"),
                      ("BQR", "BK")]:
            if state.castling_rights[right] and state.castling_rights[king]:
                position_hash = position_hash ^ ZOBRIST["castling_rights"][right]
        if move.piecetype.lower() == "p":
            if abs(move.end[0] - move.start[0]) == 2:
                position_hash = position_hash ^ ZOBRIST["en_passant_available"][move.start[1]]
    return position_hash

def update_hash(state, move):
    position_hash = state.current_hash
    position_hash ^= ZOBRIST["black_move"]
    position_hash ^= ZOBRIST[move.piecetype][move.start[0]][move.start[1]]
    position_hash ^= ZOBRIST[move.piecetype][move.end[0]][move.end[1]]
    if move.capture != ".":
        if move.enpassant:
            position_hash ^= ZOBRIST[move.capture][move.start[0]][move.end[1]]
        else:
            position_hash ^= ZOBRIST[move.capture][move.end[0]][move.end[1]]
    if move.castle:
        if move.white_turn:
            piece = "R"
        else:
            piece = "r"
        if move.end[1] == 6:
            position_hash ^= ZOBRIST[piece][move.start[0]][7]
            position_hash ^= ZOBRIST[piece][move.start[0]][5]
        else:
            position_hash ^= ZOBRIST[piece][move.start[0]][0]
            position_hash ^= ZOBRIST[piece][move.start[0]][3]
    if move.promote is not None:
        position_hash ^= ZOBRIST[move.piecetype][move.end[0]][move.end[1]]
        position_hash ^= ZOBRIST[move.promote][move.end[0]][move.end[1]]
    for right, king in [("WKR", "WK"), ("WQR", "WK"), ("BKR", "BK"), ("BQR", "BK")]:
        old = move.old_castling_rights[right] and move.old_castling_rights[king]
        new = state.castling_rights[right] and state.castling_rights[king]
        if old != new:
            position_hash ^= ZOBRIST["castling_rights"][right]
    if(
        move.old_enpassantnum == state.movenum-1
        and move.old_enpassantnum != 0
       ):
        position_hash ^= ZOBRIST["en_passant_available"][move.old_enpassantplace[1]]
    if(
        state.enpassantnum == state.movenum-1
        and state.enpassantnum != 0
        ):
        position_hash ^= ZOBRIST["en_passant_available"][state.enpassantplace[1]]
    if(
        state.enpassantnum == state.movenum
        and state.movenum != 0
       ):
        position_hash ^= ZOBRIST["en_passant_available"][state.enpassantplace[1]]
    return position_hash