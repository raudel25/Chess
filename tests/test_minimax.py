import time
import chess
from chess_game.mini_max import AlphaBetaSearch
from positions import MATE_IN_TWO, MATE_IN_ONE_WHITE, MATE_IN_ONE_BLACK, HANGING_QUEEN, AVOID_STALEMATE, is_stalemate_after


def best(fen, t=0.5):
    return AlphaBetaSearch(t).search(chess.Board(fen))


def test_mate_in_one():
    for fen, uci in [MATE_IN_ONE_WHITE, MATE_IN_ONE_BLACK]:
        assert best(fen).uci() == uci


def test_back_rank_mate():
    fen = '6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1'
    move = best(fen, 1.0)
    b = chess.Board(fen)
    b.push(move)
    assert move.uci() == 'd1d8' and b.is_checkmate()


def test_mate_in_two():
    assert best(MATE_IN_TWO[0], 1.0).uci() in MATE_IN_TWO[1]


def test_hanging_queen():
    assert best(HANGING_QUEEN[0]).uci() == HANGING_QUEEN[1]


def test_avoid_stalemate():
    assert not is_stalemate_after(AVOID_STALEMATE, best(AVOID_STALEMATE))


def test_time_limit():
    t = time.time()
    best(chess.STARTING_FEN, 0.5)
    assert time.time() - t < 1.5
