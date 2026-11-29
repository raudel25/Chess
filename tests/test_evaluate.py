import chess
from chess_game.evaluate_state import evaluate_game, MATE_SCORE

FOOLS_MATE = 'rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3'


def test_mate_both_colors():
    b = chess.Board(FOOLS_MATE)
    assert evaluate_game(b, chess.BLACK) == MATE_SCORE
    assert evaluate_game(b, chess.WHITE) == -MATE_SCORE


def test_stalemate_is_zero():
    assert evaluate_game(chess.Board('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1'), chess.WHITE) == 0


def test_symmetry():
    for fen in [chess.STARTING_FEN, 'r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4',
                'rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2']:
        b = chess.Board(fen)
        assert evaluate_game(b, chess.WHITE) == evaluate_game(b.mirror(), chess.BLACK)
