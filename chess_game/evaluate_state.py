import chess
import random

MATE_SCORE = 100000
INF = 10 ** 9


def sorted_moves(board: chess.Board, white: bool, is_maximizing: bool = True) -> list:
    """
    Ordenar la lista de movimientos
    :param board: tablero
    :param white: color del jugador
    :param is_maximizing: orden creciente o decreciente
    :return: lista de posiciones ordenadas
    """
    possible = []

    for move in board.legal_moves:
        board.push(move)
        possible.append((move, evaluate_game(board, white, noise=True)))
        board.pop()

    possible.sort(key=lambda x: x[1], reverse=is_maximizing)

    return possible


def evaluate_game(board: chess.Board, white: bool, noise: bool = False) -> int:
    """
    Evaluar el estado del juego
    :param board: tablero
    :param white: color del jugador
    :param noise: agregar ruido aleatorio
    :return: valor del juego
    """
    if board.is_checkmate():
        return -MATE_SCORE if board.turn == white else MATE_SCORE
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score: int = random.randint(0, 1) if noise else 0
    score += material_position(board, white)
    return score


def evaluate_static(board: chess.Board) -> int:
    """
    Evaluacion estatica desde la perspectiva del jugador que mueve
    :param board: tablero
    :return: valor del juego
    """
    return material_position(board, board.turn)


def material_position(board: chess.Board, white: bool) -> int:
    """
    Material y valor posicional
    :param board: tablero
    :param white: color del jugador
    :return: valor
    """
    score: int = 0
    mine, theirs = board.occupied_co[white], board.occupied_co[not white]
    my_tables, their_tables = PIECE_SQUARE[white], PIECE_SQUARE[not white]

    for piece, mask in ((chess.PAWN, board.pawns), (chess.KNIGHT, board.knights), (chess.BISHOP, board.bishops),
                        (chess.ROOK, board.rooks), (chess.QUEEN, board.queens), (chess.KING, board.kings)):
        table = my_tables[piece]
        for square in chess.scan_forward(mask & mine):
            score += table[square]
        table = their_tables[piece]
        for square in chess.scan_forward(mask & theirs):
            score -= table[square]

    return score


position_pawns = [0, 0, 0, 0, 0, 0, 0, 0,
                  50, 50, 50, 50, 50, 50, 50, 50,
                  10, 10, 20, 45, 35, 20, 10, 10,
                  5, 5, 10, 42, 42, 10, 5, 5,
                  0, 0, 0, 40, 40, 0, 0, 0,
                  5, -5, -10, 0, 0, -10, -5, 5,
                  5, 10, 10, -50, -50, 10, 10, 5,
                  0, 0, 0, 0, 0, 0, 0, 0]

position_knights = [-50, -40, -30, -30, -30, -30, -40, -50,
                    -40, -20, 0, 0, 0, 0, -20, -40,
                    -30, 0, 10, 15, 15, 10, 0, -30,
                    -30, 5, 15, 20, 20, 15, 5, -30,
                    -30, 0, 15, 20, 20, 15, 0, -30,
                    -30, 5, 10, 15, 15, 10, 5, -30,
                    -40, -20, 0, 5, 5, 0, -20, -40,
                    -50, -40, -30, -30, -30, -30, -40, -50, ]

position_bishops = [-20, -10, -10, -10, -10, -10, -10, -20,
                    -10, 0, 0, 0, 0, 0, 0, -10,
                    -10, 0, 5, 10, 10, 5, 0, -10,
                    -10, 5, 5, 10, 10, 5, 5, -10,
                    -10, 0, 10, 10, 10, 10, 0, -10,
                    -10, 10, 10, 10, 10, 10, 10, -10,
                    -10, 5, 0, 0, 0, 0, 5, -10,
                    -20, -10, -10, -10, -10, -10, -10, -20, ]

position_rocks = [0, 0, 0, 0, 0, 0, 0, 0,
                  5, 10, 10, 10, 10, 10, 10, 5,
                  -5, 0, 0, 0, 0, 0, 0, -5,
                  -5, 0, 0, 0, 0, 0, 0, -5,
                  -5, 0, 0, 0, 0, 0, 0, -5,
                  -5, 0, 0, 0, 0, 0, 0, -5,
                  -5, 0, 0, 0, 0, 0, 0, -5,
                  0, 0, 0, 5, 5, 0, 0, 0]

position_queens = [-20, -10, -10, -5, -5, -10, -10, -20,
                   -10, 0, 0, 0, 0, 0, 0, -10,
                   -10, 0, 5, 5, 5, 5, 0, -10,
                   -5, 0, 5, 5, 5, 5, 0, -5,
                   0, 0, 5, 5, 5, 5, 0, -5,
                   -10, 5, 5, 5, 5, 5, 0, -10,
                   -10, 0, 5, 0, 0, 0, 0, -10,
                   -20, -10, -10, -5, -5, -10, -10, -20]

position_kings = [-30, -40, -40, -50, -50, -40, -40, -30,
                  -30, -40, -40, -50, -50, -40, -40, -30,
                  -30, -40, -40, -50, -50, -40, -40, -30,
                  -30, -40, -40, -50, -50, -40, -40, -30,
                  -20, -30, -30, -40, -40, -30, -30, -20,
                  -10, -20, -20, -20, -20, -20, -20, -10,
                  20, 20, 0, 0, 0, 0, 20, 20,
                  20, 30, 10, 0, 0, 10, 30, 20]


PIECE_VALUES = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330, chess.ROOK: 500, chess.QUEEN: 900,
                chess.KING: 20000}


def build_piece_square(position: list, value: int, white: bool) -> list:
    """
    Tabla material + posicion indexada por casilla (a1 = 0). Las tablas estan escritas desde la fila 8
    :param position: tabla posicional
    :param value: valor material de la pieza
    :param white: color del jugador
    :return: tabla por casilla
    """
    return [value + (position[square ^ 56] if white else position[square]) for square in chess.SQUARES]


PIECE_SQUARE = {color: {piece: build_piece_square(position, PIECE_VALUES[piece], color)
                        for piece, position in ((chess.PAWN, position_pawns), (chess.KNIGHT, position_knights),
                                                (chess.BISHOP, position_bishops), (chess.ROOK, position_rocks),
                                                (chess.QUEEN, position_queens), (chess.KING, position_kings))}
                for color in chess.COLORS}
