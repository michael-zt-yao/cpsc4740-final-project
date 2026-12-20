import sys
import time
import math
import itertools as it


from policies import random_bid, random_play # add other polciies here
from ohhell import Game
from player import Player

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--time":
            time_limit = int(sys.argv[2])
    else:
        raise RuntimeError("USAGE: ./TestOhHell --time 10") # for 10s 

    players = [Player(random_bid, random_play) for _ in range(3)]

    game = Game(players)


    total_games = 0

    start = time.monotonic()
    deadline = start + time_limit

    while time.monotonic() < deadline:
        


    # match_values = list(it.chain(range(1, 4), range(-3, 0)))

    # results = {value: 0 for value in match_values}
    # start_time = time.time()
    # while total_games == 0 or time.time() - start_time < run_time:
    #     batch_results = evaluate_policies(game, submission, benchmark, games)
    #     total_games += games
    #     for v in batch_results[3]:
    #         results[v] += batch_results[3][v]

    sum_squares = sum(results[v] * v * v for v in match_values)
    sum_values = sum(results[v] * v for v in match_values)
    mean = sum_values / total_games
    variance = sum_squares / total_games - math.pow(sum_values / total_games, 2)
    stddev = math.sqrt(variance)
    
    print("NET:", mean)
    print("CONF:", mean - 2 * (stddev / math.sqrt(total_games)))
    print(f"{batch_results[1]}-{batch_results[2]} {results} ({batch_results[4]} hands/game)")
'''
# fix this for our stuff


