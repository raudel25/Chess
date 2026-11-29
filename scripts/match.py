import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import chess
import chess_game.strategy as strategy

ENGINES = {
    'random': lambda t: strategy.RandomPlayer(),
    'greedy': lambda t: strategy.GreedyPlayer(),
    'minimax': lambda t: strategy.MiniMaxPlayer(t),
    'mcts': lambda t: strategy.MTCSPlayer(t),
    'stockfish': lambda t: strategy.StockfishStrategy(),
}


def play_game(white, black, max_moves: int, times: dict) -> chess.Board:
    board = chess.Board()
    players = {chess.WHITE: white, chess.BLACK: black}
    while not board.is_game_over(claim_draw=True) and len(board.move_stack) < max_moves:
        name, engine = players[board.turn]
        t = time.time()
        board.push(engine.move(board))
        times.setdefault(name, []).append(time.time() - t)
    return board


def main():
    parser = argparse.ArgumentParser(description='Partidas IA vs IA sin interfaz')
    parser.add_argument('--white', default='minimax', choices=ENGINES)
    parser.add_argument('--black', default='mcts', choices=ENGINES)
    parser.add_argument('--games', type=int, default=4)
    parser.add_argument('--time', type=float, default=1.0)
    parser.add_argument('--max-moves', type=int, default=200)
    args = parser.parse_args()

    a, b = args.white, args.black
    score = {a: 0, b: 0, 'draw': 0}
    times: dict = {}
    for g in range(args.games):
        w, bl = (a, b) if g % 2 == 0 else (b, a)
        board = play_game((w, ENGINES[w](args.time)), (bl, ENGINES[bl](args.time)), args.max_moves, times)
        outcome = board.outcome(claim_draw=True)
        if outcome and outcome.winner is not None:
            winner = w if outcome.winner == chess.WHITE else bl
            score[winner] += 1
        else:
            winner = 'draw'
            score['draw'] += 1
        print(f'Partida {g + 1}: {w} (B) vs {bl} (N) -> {winner} en {len(board.move_stack)} plies')

    print(f'\nResultado: {a} {score[a]} - {score[b]} {b}, tablas {score["draw"]}')
    for name, ts in times.items():
        print(f'Tiempo medio por jugada {name}: {sum(ts) / len(ts):.2f}s')


if __name__ == '__main__':
    main()
