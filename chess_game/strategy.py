import chess
import random
from .mcts import MCTS
from .evaluate_state import sorted_moves
from .mini_max import AlphaBetaSearch
from abc import ABC, abstractmethod


class Strategy(ABC):

    @abstractmethod
    def move(self, board: chess.Board) -> chess.Move:
        """
        Jugada del jugador segun su estrategia
        :param board: tablero
        :return: jugada
        """
        pass


class RandomPlayer(Strategy):
    def move(self, board: chess.Board) -> chess.Move:
        possible: list = list(board.legal_moves)

        return possible[random.randint(0, len(possible) - 1)]


class GreedyPlayer(Strategy):
    def move(self, board: chess.Board) -> chess.Move:
        possible: list = sorted_moves(board, board.turn)

        return possible[0][0]


class HumanPlayer(Strategy):
    def move(self, board: chess.Board) -> chess.Move:
        pass


class MiniMaxPlayer(Strategy):
    def __init__(self, time_limit: float = 2.0) -> None:
        self.search = AlphaBetaSearch(time_limit)

    def move(self, board: chess.Board) -> chess.Move:
        return self.search.search(board)


class MTCSPlayer(Strategy):
    def __init__(self, time_limit: float = 2.0) -> None:
        self.mcts = MCTS(time_limit)

    def move(self, board: chess.Board) -> chess.Move:
        return self.mcts.search(board)


class StockfishStrategy(Strategy):
    def __init__(self) -> None:
        super().__init__()
        from stockfish import Stockfish
        self.stockfish = Stockfish()

    def move(self, board: chess.Board) -> chess.Move:
        self.stockfish.set_fen_position(board.fen())
        return chess.Move.from_uci(self.stockfish.get_best_move())