#returns the column number for the inputted file
def checkfile(tobechecked):
    return ord(tobechecked[0:1])-97

#returns the row number for the inputted rank
def checkrank(tobechecked):
    return 8-int(tobechecked[1:2])

#reverts the checkrank/checkfile functions to a rank/file
def revertcheck(column, df, row, dr):
    return chr(ord('a') + column + df) + str(8 - (row + dr))

#checks the inputted file and rank are valid
def validformat(tobechecked):
    if (
        len(tobechecked) == 2
        and tobechecked[0].isalpha()
        and tobechecked[1].isnumeric()
        and ord(tobechecked[0:1]) > 96
        and ord(tobechecked[0:1]) < 105
        and int(tobechecked[1:2]) >= 0
        and int(tobechecked[1:2]) < 9
    ):
        return True
    else:
        return False

#checks player can only move their own pieces
def theirpiece(state, tobechecked):
    if tobechecked == ".":
        return False
    elif state.white and tobechecked.isupper():
        return True
    elif not state.white and tobechecked.islower():
        return True
    else:
        return False
        
#checks what piece is moving so it can remove its castling rights
def castlepiece(tobechecked):
    if tobechecked == (7, 4):
        return "WK"
    elif tobechecked == (7, 0):
        return "WQR"
    elif tobechecked == (7, 7):
        return "WKR"
    elif tobechecked == (0, 4):
        return "BK"
    elif tobechecked == (0, 0):
        return "BQR"
    elif tobechecked == (0, 7):
        return "BKR"
    else:
        return None