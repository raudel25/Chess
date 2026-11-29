import time
import chess
from chess_game.mcts import MCTS, MonteCarloTreeSearch, LOSS
from positions import MATE_IN_TWO, MATE_IN_ONE_WHITE, MATE_IN_ONE_BLACK, HANGING_QUEEN, AVOID_STALEMATE, is_stalemate_after


def best(fen, t=0.5):
    return MCTS(t).search(chess.Board(fen))


def test_mate_in_one():
    for fen, uci in [MATE_IN_ONE_WHITE, MATE_IN_ONE_BLACK]:
        assert best(fen).uci() == uci


def test_hanging_queen():
    assert best(HANGING_QUEEN[0], 1.0).uci() == HANGING_QUEEN[1]


def test_avoid_stalemate():
    assert not is_stalemate_after(AVOID_STALEMATE, best(AVOID_STALEMATE, 1.0))


def test_backpropagation_alternates_sign():
    root = MonteCarloTreeSearch()
    child = MonteCarloTreeSearch(root, chess.Move.from_uci('e2e4'))
    grandchild = MonteCarloTreeSearch(child, chess.Move.from_uci('e7e5'))
    root.children, child.children = [child], [grandchild]
    MCTS.backpropagation(grandchild, 1.)
    assert grandchild.value_sum == 1 and child.value_sum == -1 and root.value_sum == 1


def test_mate_is_proven():
    mcts = MCTS(0.5)
    root = MonteCarloTreeSearch()
    mcts.expand(root, chess.Board(MATE_IN_ONE_WHITE[0]))
    assert root.proven == LOSS
    assert MCTS.best_move(root).move.uci() == MATE_IN_ONE_WHITE[1]


def test_mate_in_two():
    assert best(MATE_IN_TWO[0], 1.0).uci() in MATE_IN_TWO[1]


def test_tree_reuse_and_time_limit():
    mcts = MCTS(0.3)
    board = chess.Board()
    t = time.time()
    board.push(mcts.search(board))
    board.push(list(board.legal_moves)[0])
    assert mcts.reuse_root(board) is not None
    board.push(mcts.search(board))
    assert time.time() - t < 1.5
