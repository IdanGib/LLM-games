"""Run from the project root: python3 -m unittest discover tests"""
import contextlib
import io
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "chess" / "scripts"))
import chess_game as cg  # noqa: E402


def perft(pos, depth):
    moves = pos.legal()
    return len(moves) if depth == 1 else sum(perft(pos.push(m), depth - 1) for m in moves)


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cg.main(list(args))
    return code, out.getvalue()


class Rules(unittest.TestCase):
    # Published move counts: they cover castling, en passant, pins and promotion.
    PERFT = [
        (cg.START, 3, 8902),
        ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", 2, 2039),
        ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", 4, 43238),
        ("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", 3, 9467),
        ("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", 3, 62379),
    ]

    def test_perft(self):
        for fen, depth, expected in self.PERFT:
            with self.subTest(fen=fen):
                self.assertEqual(perft(cg.Position(fen), depth), expected)

    def test_endings(self):
        self.assertIn("CHECKMATE - Black wins", run("show", "--moves", "f3 e5 g4 Qh4")[1])
        self.assertIn("stalemate", run("show", "--moves",
                      "e3 a5 Qh5 Ra6 Qxa5 h5 h4 Rah6 Qxc7 f6 Qxd7+ Kf7 Qxb7 Qd3 Qxb8 Qh7 Qxc8 Kg6 Qe6")[1])
        self.assertIn("three times", run("show", "--moves", "Nf3 Nf6 Ng1 Ng8 Nf3 Nf6 Ng1 Ng8")[1])


class Commands(unittest.TestCase):
    def test_input_styles(self):
        for text in ("Nf3", "nf3", "g1f3", "Ngf3", "Nf3!"):
            with self.subTest(text=text):
                self.assertIn("Moves: Nf3", run("play", "--move", text)[1])
        castle = "e4 e5 Nf3 Nc6 Bc4 Bc5"
        for text in ("O-O", "0-0", "o-o", "e1g1"):
            with self.subTest(text=text):
                self.assertIn("O-O", run("play", "--moves", castle, "--move", text)[1])
        self.assertIn("Moves: e4 e5 Nf3", run("show", "--moves", "1. e4 e5 2. Nf3")[1])

    def test_illegal_move_is_refused(self):
        code, out = run("play", "--moves", "e4 e5", "--move", "Ke3")
        self.assertEqual(code, 1)
        self.assertIn("ILLEGAL", out)
        self.assertIn("Legal moves:", out)

    def test_promotion_needs_a_piece(self):
        moves = "a4 b5 axb5 a6 bxa6 Nc6 a7 Rb8"
        self.assertIn("promotion", run("play", "--moves", moves, "--move", "axb8")[1])
        self.assertIn("axb8=Q", run("play", "--moves", moves, "--move", "axb8=Q")[1])

    def test_hint_finds_mate(self):
        self.assertEqual(run("hint", "--moves", "f3 e5 g4", "--level", "medium")[1].strip(), "Qh4#")


if __name__ == "__main__":
    unittest.main()
