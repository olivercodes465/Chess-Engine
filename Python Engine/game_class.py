class GameState:
  def __init__(self):
      self.board = [
          ["r", "n", "b", "q", "k", "b", "n", "r"],
          ["p", "p", "p", "p", "p", "p", "p", "p"],
          [".", ".", ".", ".", ".", ".", ".", "."],
          [".", ".", ".", ".", ".", ".", ".", "."],
          [".", ".", ".", ".", ".", ".", ".", "."],
          [".", ".", ".", ".", ".", ".", ".", "."],
          ["P", "P", "P", "P", "P", "P", "P", "P"],
          ["R", "N", "B", "Q", "K", "B", "N", "R"]
      ]
      self.white = True
      self.movenum = 0
      self.enpassantnum = 0
      self.enpassantplace = None
      self.whitekingposition = (7, 4)
      self.blackkingposition = (0, 4)
      self.check = False
      self.checkmate = False
      self.stalemate = False
      self.draw = False
      self.drawtype = None
      self.end = False
      self.computer_move = None
      self.castling_rights = {
          "WK": True,
          "WQR": True,
          "WKR": True,
          "BK": True,
          "BQR": True,
          "BKR": True
      }
      self.white_castled = False
      self.black_castled = False
      self.current_hash = 0
      self.hashlist = {}
      self.halfmove_clock = 0

class GameMove:
  def __init__(self, start, end, capture, piecetype, white_turn):
     self.start = start
     self.end = end
     self.capture = capture
     self.piecetype = piecetype
     self.white_turn = white_turn
     self.promote = None
     self.enpassant = False
     self.castle = False
     self.castling_right_removed = None
     self.old_enpassantnum = 0
     self.old_enpassantplace = None
     self.check = False
     self.old_castling_rights = None
     self.old_hash = 0
     self.old_hashlist = {}
     self.old_halfmove_clock = 0
