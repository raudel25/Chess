import time
import chess
from .evaluate_state import evaluate_static, MATE_SCORE, INF

PIECE_VALUES = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 10}

EXACT, LOWER, UPPER = 0, 1, 2

DELTA_MARGIN = 200


class SearchTimeout(Exception):
    pass


def capture_score(board: chess.Board, move: chess.Move) -> int:
    """
    Puntuacion MVV-LVA de una captura
    :param board: tablero
    :param move: jugada
    :return: puntuacion
    """
    victim = board.piece_type_at(move.to_square)
    if victim is None:
        victim = chess.PAWN  # captura al paso
    attacker = board.piece_type_at(move.from_square)
    return 10 * PIECE_VALUES[victim] - PIECE_VALUES[attacker]


class AlphaBetaSearch:

    def __init__(self, time_limit: float = 2.0):
        self.time_limit = time_limit
        self.tt: dict = {}
        self.killers: dict = {}
        self.nodes = 0
        self.deadline = 0.

    def search(self, board: chess.Board) -> chess.Move:
        """
        Busqueda con iterative deepening hasta agotar el tiempo
        :param board: tablero
        :return: mejor jugada
        """
        board = board.copy()
        self.deadline = time.time() + self.time_limit
        self.killers = {}
        if len(self.tt) > 1000000:
            self.tt = {}

        moves = list(board.legal_moves)
        best_move = moves[0]
        depth = 1
        while depth < 64:
            try:
                score, move = self.root(board, depth, best_move)
            except SearchTimeout:
                break
            best_move = move
            if abs(score) > MATE_SCORE - 100 or time.time() > self.deadline:
                break
            depth += 1

        return best_move

    def root(self, board: chess.Board, depth: int, first: chess.Move) -> tuple:
        alpha, beta = -INF, INF
        best_move = first
        for move in self.ordered_moves(board, first, 0):
            board.push(move)
            score = -self.negamax(board, depth - 1, -beta, -alpha, 1)
            board.pop()
            if score > alpha:
                alpha, best_move = score, move
        return alpha, best_move

    def negamax(self, board: chess.Board, depth: int, alpha: int, beta: int, ply: int) -> int:
        self.nodes += 1
        if self.nodes % 2048 == 0 and time.time() > self.deadline:
            raise SearchTimeout()

        if board.is_insufficient_material() or board.halfmove_clock >= 100 or board.is_repetition(2):
            return 0

        key = board._transposition_key()
        entry = self.tt.get(key)
        tt_move = None
        if entry is not None:
            e_depth, e_score, e_flag, tt_move = entry
            if e_depth >= depth:
                if e_flag == EXACT:
                    return e_score
                if e_flag == LOWER and e_score >= beta:
                    return e_score
                if e_flag == UPPER and e_score <= alpha:
                    return e_score

        if depth <= 0:
            if not any(board.generate_legal_moves()):
                return -MATE_SCORE + ply if board.is_check() else 0
            return self.quiescence(board, alpha, beta)

        alpha_orig = alpha
        best_score = -INF
        best_move = None
        has_moves = False
        for move in self.ordered_moves(board, tt_move, ply):
            has_moves = True
            board.push(move)
            score = -self.negamax(board, depth - 1, -beta, -alpha, ply + 1)
            board.pop()
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, score)
            if alpha >= beta:
                if not board.is_capture(move):
                    self.killers.setdefault(ply, [])
                    if move not in self.killers[ply]:
                        self.killers[ply] = [move] + self.killers[ply][:1]
                break

        if not has_moves:
            return -MATE_SCORE + ply if board.is_check() else 0

        flag = UPPER if best_score <= alpha_orig else LOWER if best_score >= beta else EXACT
        self.tt[key] = (depth, best_score, flag, best_move)
        return best_score

    def quiescence(self, board: chess.Board, alpha: int, beta: int) -> int:
        self.nodes += 1
        if self.nodes % 2048 == 0 and time.time() > self.deadline:
            raise SearchTimeout()

        stand_pat = evaluate_static(board)
        if stand_pat >= beta:
            return stand_pat
        alpha = max(alpha, stand_pat)

        captures = [m for m in board.generate_legal_captures()]
        captures.sort(key=lambda m: capture_score(board, m), reverse=True)
        for move in captures:
            # delta pruning: la captura no alcanza alpha ni con margen
            victim = board.piece_type_at(move.to_square) or chess.PAWN
            if not move.promotion and stand_pat + 100 * PIECE_VALUES[victim] + DELTA_MARGIN < alpha:
                continue
            board.push(move)
            score = -self.quiescence(board, -beta, -alpha)
            board.pop()
            if score >= beta:
                return score
            alpha = max(alpha, score)
        return alpha

    def ordered_moves(self, board: chess.Board, tt_move, ply: int) -> list:
        killers = self.killers.get(ply, [])

        def key(move: chess.Move) -> int:
            if move == tt_move:
                return 100000
            if board.is_capture(move):
                return 10000 + capture_score(board, move)
            if move.promotion:
                return 9000
            if move in killers:
                return 8000
            return 0

        return sorted(board.legal_moves, key=key, reverse=True)
