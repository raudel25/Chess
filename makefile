run:
	python3 main.py

install:
	pip install -r requirements.txt
test:
	python3 -m pytest tests

match:
	python3 scripts/match.py --white minimax --black mcts --games 4 --time 1
