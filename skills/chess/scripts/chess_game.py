#!/usr/bin/env python3
"""Chess referee for the /chess skill. Python 3.8+, no dependencies.

The script keeps no state: every call gets the whole game as a move list, so
the chat itself is the save file.

  chess_game.py show  --moves "e4 e5 Nf3" [--view black] [--style pieces]
  chess_game.py play  --moves "e4 e5" --move Nf3
  chess_game.py hint  --moves "e4 e5" [--level easy|medium|hard]
"""
import argparse
import random
import re
import sys

FILES = "abcdefgh"
START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
KNIGHT = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
LINE = [(1, 0), (-1, 0), (0, 1), (0, -1)]
SLIDES = {"b": DIAG, "r": LINE, "q": DIAG + LINE}
VALUE = {"p": 100, "n": 320, "b": 330, "r": 500, "q": 900, "k": 0}
PIECES = dict(zip("KQRBNPkqrbnp", "♔♕♖♗♘♙♚♛♜♝♞♟"))
# Losing these corner squares (rook moved or captured) ends that castling right.
CORNERS = {(7, 0): "K", (0, 0): "Q", (7, 7): "k", (0, 7): "q"}


def name(sq):
    return FILES[sq[0]] + str(sq[1] + 1)


def square(text):
    return FILES.index(text[0]), int(text[1]) - 1


class Position:
    """Squares are (file, rank) from (0, 0) = a1. Moves are (from, to, promo)."""

    def __init__(self, fen=START):
        rows, turn, castling, ep, half, full = fen.split()
        self.board = {}
        for r, row in enumerate(rows.split("/")):
            f = 0
            for ch in row:
                if ch.isdigit():
                    f += int(ch)
                else:
                    self.board[(f, 7 - r)] = ch
                    f += 1
        self.white = turn == "w"
        self.castling = "" if castling == "-" else castling
        self.ep = None if ep == "-" else square(ep)
        self.half, self.full = int(half), int(full)

    def copy(self):
        new = Position.__new__(Position)
        new.__dict__.update(self.__dict__)
        new.board = dict(self.board)
        return new

    def fen(self):
        rows = []
        for r in range(7, -1, -1):
            row = "".join(self.board.get((f, r), "1") for f in range(8))
            rows.append(re.sub("1+", lambda m: str(len(m.group())), row))
        return " ".join(["/".join(rows), "w" if self.white else "b", self.castling or "-",
                         name(self.ep) if self.ep else "-", str(self.half), str(self.full)])

    def mine(self, sq, white):
        piece = self.board.get(sq)
        return piece is not None and piece.isupper() == white

    def attacked(self, sq, by_white):
        f, r = sq
        own = (lambda p: p.upper()) if by_white else (lambda p: p)
        back = -1 if by_white else 1
        if any(self.board.get((f + d, r + back)) == own("p") for d in (1, -1)):
            return True
        if any(self.board.get((f + a, r + b)) == own("n") for a, b in KNIGHT):
            return True
        if any(self.board.get((f + a, r + b)) == own("k") for a, b in DIAG + LINE):
            return True
        for kinds, steps in (("bq", DIAG), ("rq", LINE)):
            targets = {own(k) for k in kinds}
            for a, b in steps:
                x, y = f + a, r + b
                while 0 <= x < 8 and 0 <= y < 8:
                    piece = self.board.get((x, y))
                    if piece:
                        if piece in targets:
                            return True
                        break
                    x, y = x + a, y + b
        return False

    def in_check(self, white=None):
        white = self.white if white is None else white
        king = "K" if white else "k"
        return self.attacked(next(s for s, p in self.board.items() if p == king), not white)

    def pseudo(self):
        up = 1 if self.white else -1
        for sq, piece in list(self.board.items()):
            if piece.isupper() != self.white:
                continue
            (f, r), kind = sq, piece.lower()
            if kind == "p":
                targets = []
                if (f, r + up) not in self.board:
                    targets.append((f, r + up))
                    if r == (1 if self.white else 6) and (f, r + 2 * up) not in self.board:
                        targets.append((f, r + 2 * up))
                for d in (1, -1):
                    to = (f + d, r + up)
                    if self.mine(to, not self.white) or (to == self.ep and to not in self.board):
                        targets.append(to)
                for to in targets:
                    for promo in ("qrbn" if to[1] in (0, 7) else [None]):
                        yield sq, to, promo
            elif kind in SLIDES:
                for a, b in SLIDES[kind]:
                    x, y = f + a, r + b
                    while 0 <= x < 8 and 0 <= y < 8 and not self.mine((x, y), self.white):
                        yield sq, (x, y), None
                        if (x, y) in self.board:
                            break
                        x, y = x + a, y + b
            else:
                for a, b in (KNIGHT if kind == "n" else DIAG + LINE):
                    to = (f + a, r + b)
                    if 0 <= to[0] < 8 and 0 <= to[1] < 8 and not self.mine(to, self.white):
                        yield sq, to, None
                if kind == "k":
                    yield from self.castles(sq)

    def castles(self, king):
        r = king[1]
        for right, path, empty in (("K", (5, 6), (5, 6)), ("Q", (3, 2), (3, 2, 1))):
            right = right if self.white else right.lower()
            if (right in self.castling and not any((f, r) in self.board for f in empty)
                    and not self.in_check()
                    and not any(self.attacked((f, r), not self.white) for f in path)):
                yield king, (path[1], r), None

    def push(self, move):
        """Return the position after the move. Does not check that it is legal."""
        frm, to, promo = move
        new = self.copy()
        piece = new.board.pop(frm)
        capture = to in new.board
        new.board[to] = piece
        new.ep = None
        if piece in "Pp":
            if to == self.ep:
                del new.board[(to[0], frm[1])]
            if abs(to[1] - frm[1]) == 2:
                new.ep = (frm[0], (frm[1] + to[1]) // 2)
            if promo:
                new.board[to] = promo.upper() if self.white else promo
        elif piece in "Kk":
            if abs(to[0] - frm[0]) == 2:
                rook, dest = ((7, 5) if to[0] == 6 else (0, 3))
                new.board[(dest, to[1])] = new.board.pop((rook, to[1]))
            new.castling = re.sub("[KQ]" if self.white else "[kq]", "", new.castling)
        for corner in (frm, to):
            if corner in CORNERS:
                new.castling = new.castling.replace(CORNERS[corner], "")
        new.half = 0 if capture or piece in "Pp" else self.half + 1
        new.full = self.full + (not self.white)
        new.white = not self.white
        return new

    def legal(self):
        return [m for m in self.pseudo() if not self.push(m).in_check(self.white)]

    def san(self, move, legal=None):
        legal = self.legal() if legal is None else legal
        frm, to, promo = move
        piece = self.board[frm]
        capture = to in self.board or (piece in "Pp" and frm[0] != to[0])
        if piece in "Kk" and abs(to[0] - frm[0]) == 2:
            text = "O-O" if to[0] == 6 else "O-O-O"
        elif piece in "Pp":
            text = (FILES[frm[0]] + "x" if capture else "") + name(to)
            text += "=" + promo.upper() if promo else ""
        else:
            rivals = [m[0] for m in legal
                      if m[1] == to and m[0] != frm and self.board[m[0]] == piece]
            extra = ""
            if rivals:
                if all(r[0] != frm[0] for r in rivals):
                    extra = FILES[frm[0]]
                elif all(r[1] != frm[1] for r in rivals):
                    extra = str(frm[1] + 1)
                else:
                    extra = name(frm)
            text = piece.upper() + extra + ("x" if capture else "") + name(to)
        after = self.push(move)
        if after.in_check():
            text += "+" if after.legal() else "#"
        return text

    def key(self):
        """What must repeat for a threefold repetition."""
        ep = self.ep and any(m[1] == self.ep and self.board[m[0]] in "Pp" for m in self.legal())
        return self.fen().rsplit(" ", 3)[0] + (name(self.ep) if ep else "")

    def draw(self, legal=None):
        """Bare-minimum material: nobody can ever give mate."""
        rest = [(p.lower(), sum(s) % 2) for s, p in self.board.items() if p not in "Kk"]
        return len(rest) <= 1 and all(k in "nb" for k, _ in rest) or (
            all(k == "b" for k, _ in rest) and len({c for _, c in rest}) == 1)


class BadMove(Exception):
    pass


def plain(text):
    return re.sub(r"[+#x=!?\-\s]", "", text)


def find_move(pos, text):
    """Accept SAN (Nf3, exd5, e8=Q, O-O) or coordinates (g1f3, e7e8q)."""
    text = text.strip()
    legal = pos.legal()
    if re.fullmatch(r"[0oO](-?[0oO]){1,2}[+#]?", text):
        wanted = plain(text).upper().replace("0", "O")
        hits = [m for m in legal if plain(pos.san(m, legal)) == wanted]
    else:
        wanted = plain(text)
        table = [(m, plain(pos.san(m, legal)), name(m[0]) + name(m[1]) + (m[2] or ""))
                 for m in legal]
        hits = [m for m, san, _ in table if san == wanted]
        hits = hits or [m for m, _, uci in table if uci == wanted.lower()]
        # A fully written move such as Ngf3 or R1e2 where the extra letter was not needed.
        long = re.fullmatch(r"([KQRBN])([a-h]?[1-8]?)([a-h][1-8])", wanted)
        if not hits and long:
            hits = [m for m in legal if pos.board[m[0]].upper() == long[1]
                    and name(m[1]) == long[3] and all(c in name(m[0]) for c in long[2])]
        # Sloppy lower-case piece letters: nf3 for Nf3.
        hits = hits or [m for m, san, _ in table if san.lower() == wanted.lower()]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        raise BadMove("'%s' is ambiguous. It could be: %s"
                      % (text, ", ".join(name(m[0]) + name(m[1]) for m in hits)))
    if any(plain(pos.san(m, legal)).lower().startswith(wanted.lower()) and m[2] for m in legal
           if wanted):
        raise BadMove("'%s' is a promotion. Add the new piece, such as %s=Q" % (text, text))
    why = " (you are in check)" if pos.in_check() else ""
    raise BadMove("'%s' is not a legal move here%s" % (text, why))


def replay(moves):
    pos = Position()
    sans, seen = [], {pos.key(): 1}
    for i, text in enumerate(moves, 1):
        try:
            move = find_move(pos, text)
        except BadMove as err:
            raise BadMove("move list is wrong at move %d: %s" % (i, err))
        sans.append(pos.san(move))
        pos = pos.push(move)
        seen[pos.key()] = seen.get(pos.key(), 0) + 1
    return pos, sans, seen


def result(pos, seen):
    if not pos.legal():
        if pos.in_check():
            return "CHECKMATE - %s wins" % ("Black" if pos.white else "White")
        return "DRAW - stalemate"
    if pos.draw():
        return "DRAW - not enough pieces to win"
    if seen.get(pos.key(), 0) >= 3:
        return "DRAW - same position three times"
    if pos.half >= 100:
        return "DRAW - 50 moves without a capture or pawn move"
    return None


def evaluate(pos):
    """Material plus a little for the centre, from the side to move."""
    score = 0
    for (f, r), piece in pos.board.items():
        kind = piece.lower()
        gain = VALUE[kind]
        centre = 3.5 - max(abs(f - 3.5), abs(r - 3.5))
        if kind in "nb":
            gain += 10 * centre
        elif kind == "p":
            gain += 6 * (r if piece.isupper() else 7 - r) + (8 * centre if 2 <= f <= 5 else 0)
        elif kind == "k":
            gain -= 12 * centre if len(pos.board) > 12 else -8 * centre
        score += gain if piece.isupper() else -gain
    return score if pos.white else -score


def ordered(pos, captures_only=False):
    def rank(m):
        victim = pos.board.get(m[1])
        gain = 10 * VALUE[victim.lower()] - VALUE[pos.board[m[0]].lower()] if victim else 0
        return gain + (9000 if m[2] == "q" else 0)
    moves = [m for m in pos.pseudo() if not captures_only or m[1] in pos.board or m[2]]
    return sorted(moves, key=rank, reverse=True)


def search(pos, depth, alpha, beta, ply=0):
    if depth <= 0:
        # Finish the captures first, so a trade is not judged half way through.
        stand = evaluate(pos)
        if stand >= beta or depth < -4:
            return stand
        alpha = max(alpha, stand)
    best = stand if depth <= 0 else -10 ** 6
    moved = False
    for move in ordered(pos, captures_only=depth <= 0):
        after = pos.push(move)
        if after.in_check(pos.white):
            continue
        moved = True
        best = max(best, -search(after, depth - 1, -beta, -alpha, ply + 1))
        alpha = max(alpha, best)
        if alpha >= beta:
            break
    if depth > 0 and not moved:
        return -(10 ** 5) + ply if pos.in_check() else 0
    return best


# level: (search depth, how far below the best move a candidate may be, how many to offer)
LEVELS = {"easy": (1, 250, 6), "medium": (2, 60, 3), "hard": (3, 15, 2)}


def candidates(pos, level):
    depth, margin, count = LEVELS[level]
    scored = []
    best = -10 ** 6
    for move in ordered(pos):
        after = pos.push(move)
        if after.in_check(pos.white):
            continue
        # The window is widened by the margin so near-best moves keep exact scores.
        score = -search(after, depth - 1, -10 ** 6, -(best - margin - 1), 1)
        best = max(best, score)
        scored.append((score, move))
    scored.sort(key=lambda s: s[0], reverse=True)
    if scored[0][0] > 90000:  # never miss a forced mate that was seen
        return scored[:1]
    good = [s for s in scored if s[0] >= best - margin]
    return random.sample(good, min(count, len(good)))


def draw_board(pos, view, style):
    ranks = range(7, -1, -1) if view == "white" else range(8)
    files = range(8) if view == "white" else range(7, -1, -1)
    edge = "    " + " ".join(FILES[f] for f in files)
    lines = [edge]
    for r in ranks:
        cells = [pos.board.get((f, r), ".") for f in files]
        if style == "pieces":
            cells = [PIECES.get(c, "·") for c in cells]
        lines.append("%d | %s | %d" % (r + 1, " ".join(cells), r + 1))
    return "\n".join(lines + [edge])


def report(pos, sans, seen, args):
    print(draw_board(pos, args.view, args.style))
    if sans:
        print("\nLast move: " + sans[-1])
    ending = result(pos, seen)
    if ending:
        print("Result: " + ending)
    else:
        print("To move: %s%s" % ("White" if pos.white else "Black",
                                 " (in check)" if pos.in_check() else ""))
    print("Moves: " + " ".join(sans))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Chess referee for the /chess skill")
    parser.add_argument("command", choices=["show", "play", "hint"])
    parser.add_argument("--moves", default="", help="all moves so far, separated by spaces")
    parser.add_argument("--move", help="the new move, for play")
    parser.add_argument("--level", choices=sorted(LEVELS), default="medium")
    parser.add_argument("--view", choices=["white", "black"], default="white")
    parser.add_argument("--style", choices=["letters", "pieces"], default="letters")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Allow a pasted game with move numbers: "1. e4 e5 2. Nf3".
    moves = re.sub(r"\d+\.+", " ", args.moves).split()
    try:
        pos, sans, seen = replay(moves)
        ending = result(pos, seen)
        if args.command != "show" and ending:
            raise BadMove("the game is over: " + ending)
        if args.command == "play":
            if not args.move:
                raise BadMove("play needs --move")
            pos, sans, seen = replay(moves + [args.move])
        elif args.command == "hint":
            for _, move in candidates(pos, args.level):
                print(pos.san(move))
            return 0
    except BadMove as err:
        text = str(err)
        if args.command == "play" and text.startswith("move list is wrong at move %d:" % (len(moves) + 1)):
            text = text.split(": ", 1)[1]
            legal = pos.legal()
            text += "\nLegal moves: " + " ".join(sorted(pos.san(m, legal) for m in legal))
        print("ILLEGAL: " + text)
        return 1
    report(pos, sans, seen, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
