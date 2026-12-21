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
        time_limit = 30
        # raise RuntimeError("USAGE: ./TestOhHell --time 10") # for 10s we can change this too if we want


    print("The game we are creating an agent for is 'Oh Hell' which is a trick taking card game. \n" \
    "There are two phases, a bidding phase and then after each player has bid, a playing phase. \n" \
    "At the end of the game, the player with the most points is the winner, with one point being rewarded for taking a trick, and 10 points being rewarded for taking the same number of tricks as you bid. \n" \
    "The game is played over multiple rounds, with each round having a different number of cards in each players hand. \n")

    print("Our reseach question is: Given a fixed playing policy, how well can a flat ucb bidding agent do against a baseline heuristic-based agent?\n")

    # change this according to how we are actually doing it
    print("Our code simulates a game of Oh Hell with 4 different players. \n" \
    "The first two players use our flat UCB algorythm for bidding and our logical playing heurstic for the playing phase; \n" \
    "the third player uses the logical bidding heuristic, and the logical playing heursitc; \n" \
    "and the fourth player uses a random bidding and playing heuristic. \n" \
    "Our UCB policy uses flat UCB and simulates as much play as it can in 0.001 of a second, and when the time is up it calculates the expected value of each bid, and then takes the argmax of them. \n" \
    "Our logical bidding and playing policies simulate how a human player would make decisions, and the random policies picks an action uniformly at random. \n")
    

    print("This test script runs 30 seconds of sinulated games by default. To run for more or less time, provide the arguments of '--time [seconds]' when running the test script. Here are our results after 30 seconds of simulated play:")


    n_players = 3
    players = [Player(flat_ucb_bid, logical_play), Player(flat_ucb_bid, logical_play), Player(logical_bid, logical_play), Player(random_bid, random_play)]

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



