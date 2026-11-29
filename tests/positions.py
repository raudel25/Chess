import chess

MATE_IN_ONE_WHITE = ('r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4', 'h5f7')
MATE_IN_ONE_BLACK = ('rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2', 'd8h4')
# sacrificio de dama: 1. De8+ Txe8 2. Txe8#  (unica solucion)
MATE_IN_TWO = ('r5k1/5ppp/8/8/8/8/4QPPP/4R1K1 w - - 0 1', ('e2e8',))
HANGING_QUEEN = ('rnb1kbnr/pppp1ppp/8/4p1q1/4P3/3P4/PPP2PPP/RNBQKBNR w KQkq - 0 3', 'c1g5')
# blancas ganadas: Df7 ahoga y Df8# da mate; el motor no debe ahogar
AVOID_STALEMATE = '7k/8/6K1/5Q2/8/8/8/8 w - - 0 1'


def is_stalemate_after(fen: str, move: chess.Move) -> bool:
    b = chess.Board(fen)
    b.push(move)
    return b.is_stalemate()
