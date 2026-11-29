import math
import time
import chess
from .mini_max import AlphaBetaSearch

WIN, LOSS = 1, -1


class MonteCarloTreeSearch:
    """
    Nodo del arbol. Los valores estan en la perspectiva del jugador que movio hacia el nodo
    """

    def __init__(self, parent=None, move: chess.Move = None, prior: float = 1., value: float = 0.):
        self.parent: MonteCarloTreeSearch = parent
        self.move: chess.Move = move
        self.children: list = []
        self.prior: float = prior
        self.init_value: float = value
        self.visits: int = 0
        self.value_sum: float = 0.
        # valor minimax del subarbol (implicit minimax backups)
        self.minimax: float = value
        self.expanded: bool = False
        # valor exacto si la partida termina en el nodo
        self.terminal = None
        # WIN / LOSS si el resultado esta demostrado (mate)
        self.proven = None

    def q(self, alpha: float) -> float:
        """
        Mezcla del promedio de las simulaciones y el valor minimax
        """
        if self.proven is not None:
            return float(self.proven)
        if not self.visits:
            return self.minimax
        return (1 - alpha) * self.value_sum / self.visits + alpha * self.minimax

    def child_by_move(self, move: chess.Move):
        for ch in self.children:
            if ch.move == move:
                return ch
        return None


class MCTS:
    C_PUCT = 1.0
    # peso del valor minimax frente al promedio
    MINIMAX_WEIGHT = 0.25
    # escala de centipeones a [-1, 1]
    VALUE_SCALE = 400
    # temperatura de los priors
    PRIOR_TEMPERATURE = 0.2

    def __init__(self, time_limit: float = 2.0):
        self.time_limit = time_limit
        self.root: MonteCarloTreeSearch = None
        self.root_stack: list = []
        self.evaluator = AlphaBetaSearch()
        self.evaluator.deadline = float('inf')

    def reuse_root(self, board: chess.Board):
        """
        Reutilizar el subarbol correspondiente a las jugadas hechas desde la ultima busqueda
        """
        stack = board.move_stack
        n = len(self.root_stack)
        if self.root is None or len(stack) < n or stack[:n] != self.root_stack:
            return None
        node = self.root
        for move in stack[n:]:
            node = node.child_by_move(move)
            if node is None or not node.expanded:
                return None
        node.parent = None
        return node

    def search(self, board: chess.Board) -> chess.Move:
        board = board.copy()
        root = self.reuse_root(board) or MonteCarloTreeSearch()
        if not root.expanded:
            self.expand(root, board)

        deadline = time.time() + self.time_limit
        while time.time() < deadline and root.proven is None:
            self.iteration(root, board)

        best = self.best_move(root)
        self.root = best
        best.parent = None
        self.root_stack = board.move_stack + [best.move]
        return best.move

    @staticmethod
    def best_move(root: MonteCarloTreeSearch) -> MonteCarloTreeSearch:
        for ch in root.children:
            if ch.proven == WIN:
                return ch
        candidates = [ch for ch in root.children if ch.proven != LOSS] or root.children
        return max(candidates, key=lambda ch: (ch.visits, ch.q(MCTS.MINIMAX_WEIGHT)))

    def select_child(self, node: MonteCarloTreeSearch) -> MonteCarloTreeSearch:
        sqrt_n = math.sqrt(node.visits + 1)
        best, best_score = None, -math.inf
        for ch in node.children:
            if ch.proven == LOSS:
                continue
            score = ch.q(self.MINIMAX_WEIGHT) + self.C_PUCT * ch.prior * sqrt_n / (1 + ch.visits)
            if score > best_score:
                best, best_score = ch, score
        return best

    def iteration(self, root: MonteCarloTreeSearch, board: chess.Board):
        node = root
        pushed = 0

        # seleccion
        while node.expanded and node.children and node.proven is None:
            node = self.select_child(node)
            board.push(node.move)
            pushed += 1

        # expansion y evaluacion
        if node.proven is not None:
            value = float(node.proven)
        elif node.terminal is not None:
            value = node.terminal
        else:
            value = self.expand(node, board)

        for _ in range(pushed):
            board.pop()

        # retropropagacion
        self.backpropagation(node, value)

    def expand(self, node: MonteCarloTreeSearch, board: chess.Board) -> float:
        """
        Crear todos los hijos evaluandolos con quiescence search
        :return: valor del nodo para el jugador que movio hacia el
        """
        node.expanded = True
        values = []
        for move in board.legal_moves:
            board.push(move)
            child = MonteCarloTreeSearch(node, move)
            if not any(board.generate_legal_moves()):
                if board.is_check():
                    child.proven = WIN
                    child.terminal = 1.
                else:
                    child.terminal = 0.
            elif board.is_insufficient_material() or board.halfmove_clock >= 100 or board.is_repetition(2):
                child.terminal = 0.
            if child.terminal is not None:
                child.init_value = child.terminal
            else:
                score = -self.evaluator.quiescence(board, -10 ** 9, 10 ** 9)
                child.init_value = math.tanh(score / self.VALUE_SCALE)
            child.minimax = child.init_value
            board.pop()
            node.children.append(child)
            values.append(child.init_value)

        if not node.children:
            return 0.

        # priors: softmax de las evaluaciones
        top = max(values)
        weights = [math.exp((v - top) / self.PRIOR_TEMPERATURE) for v in values]
        total = sum(weights)
        for ch, w in zip(node.children, weights):
            ch.prior = w / total

        if any(ch.proven == WIN for ch in node.children):
            node.proven = LOSS
        node.minimax = -top
        return -top

    @staticmethod
    def backpropagation(node: MonteCarloTreeSearch, value: float):
        while node is not None:
            node.visits += 1
            node.value_sum += value
            value = -value

            parent = node.parent
            if parent is not None:
                parent.minimax = -max(ch.q(1.) for ch in parent.children)
                # propagar resultados demostrados
                if parent.proven is None:
                    if node.proven == WIN:
                        parent.proven = LOSS
                    elif node.proven == LOSS and all(ch.proven == LOSS for ch in parent.children):
                        parent.proven = WIN
            node = parent
