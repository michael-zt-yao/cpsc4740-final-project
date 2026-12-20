import sys
import time
import math
import itertools as it
import statistics as stats

from policies import random_bid, random_play, logical_bid, logical_play, flat_ucb_bid # add other polciies here
from ohhell import Game
from player import Player

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--time":
            time_limit = int(sys.argv[2])
    else:
        raise RuntimeError("USAGE: ./TestOhHell --time 10") # for 10s 


    n_players = 3
    players = [Player(flat_ucb_bid, logical_play), Player(flat_ucb_bid, logical_play), Player(flat_ucb_bid, logical_play)]

    game = Game(players)


    start = time.monotonic()
    deadline = start + time_limit


    scores = [] # a list of lists, where each list is [total p1 score for one game, p2 score, p3 score]

    # traditionally Oh Hell is played with [10, 9, ... , 2, 1, 2, ..., 9, 10] cards dealt each round
    rounds = [7, 6, 5, 6, 7] # a shortened version

    n = 0 # total number of games

    while time.monotonic() < deadline:

        # PLAY GAMES

        game_score = game.play(rounds = rounds)
        scores.append(game_score)
        n += 1

    # ---------- CALCULATE RESULTS ----------

    # SCORE

    scores_per_player = [[]] * n_players
    for i in range(n_players):
        scores_per_player[i] = [game_score[i] for game_score in scores]

    mean_scores = [sum(scores_per_player[i]) / n for i in range(n_players)]
    var_scores = [stats.variance(scores_per_player[i], mean_scores[i]) for i in range(n_players)]
    stdev_scores = [stats.stdev(scores_per_player[i], mean_scores[i]) for i in range(n_players)]

    conf_int_scores = [(mean_scores[i] - 1.96 * stdev_scores[i] / math.sqrt(n), mean_scores[i] + 1.96 * stdev_scores[i] / math.sqrt(n)) 
                       for i in range(n_players)] 

    # WIN RATE

    # ties for first are allowed! in that case both players get a 1 

    wins = [] # wins is a list of lists, where each list looks like [1, 0, 0] (representing, for example, a p1 win)
    for game_score in scores:
        max_score = max(game_score)
        win = [1 if s == max_score else 0 for s in game_score]
        wins.append(win)

    wins_per_player = [[]] * n_players
    for i in range(n_players):
        wins_per_player[i] = [game_winner[i] for game_winner in wins]

    winrate = [sum(wins_per_player[i]) / n for i in range(n_players)]
    var_winrate = [stats.variance(wins_per_player[i], winrate[i]) for i in range(n_players)]
    stdev_winrate = [stats.stdev(wins_per_player[i], winrate[i]) for i in range(n_players)]

    conf_int_winrate = [(winrate[i] - 1.96 * stdev_winrate[i] / math.sqrt(n), winrate[i] + 1.96 * stdev_winrate[i] / math.sqrt(n)) 
                       for i in range(n_players)] 


    # ---------- PRINT RESULTS ----------

    # TO DO: NEED TO KEEP TRACK OF WHO IS WHO? I.E. WHICH PLAYER PLAYS WHICH POLICY?

    print("NUMBER OF GAMES PLAYED: ", n)

    print("AVG SCORES: ", mean_scores)

    print("CONFIDENCE BAND FOR SCORE: ", conf_int_scores) 


    print("WIN RATES: ", winrate)

    print("CONFIDENCE BAND FOR WIN RATE: ", conf_int_winrate) 



