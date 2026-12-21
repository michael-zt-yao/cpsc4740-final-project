"""
====================================
TESTING A BIDDING AGENT FOR OH HELL
====================================

GROUP MEMBERS: Callum Legendre, Michael Yao

----------------
HOW TO RUN THIS
----------------
We use base Python 3. The makefile creates an executable called TestOhHell.

EXAMPLE CALLS:
- (default:) run for 30 seconds: `./TestOhHell
- run for 10 seconds: ` ./TestOhHell --time 10 `
- play Oh Hell as a human: ` ./TestOhHell --human `
    - this human option plays num_games against the agents
    - in the code, num__games = 10, but you can change it!

----------------
GAME DESCRIPTION
----------------
The game we are creating an agent for is 'Oh Hell' which is a trick taking card game.
There are two phases, a bidding phase and then after each player has bid, a playing phase. 
At the end of the game, the player with the most points is the winner, with one point being rewarded for taking a trick, 
    and 10 points being rewarded for taking the same number of tricks as you bid. 
The game is played over multiple rounds, with each round having a different number of cards in each players hand. 


------------------
RESEARCH QUESTION
------------------
Given a fixed playing policy, how well can a flat ucb bidding agent do against a baseline heuristic-based agent?

------------------
APPROACH
------------------

We evaluate our agents by playing 30 seconds of simulated games by default. 
These games have three players: 
1. Flat UCB bidder & logical heuristic player
2. Logical bidder & player
3. Random bidder & player

For bidding agents, we have implemented:
- a flat UCB Monte Carlo bidder (given 10 milliseconds to make a move, by default)
- a rule-based heuristic bidder
- a random bidder

For playing agents, we have implemented:
- a rule-based heuristic player
- a random player

You can also play as a human, bidding and playing cards through the terminal.

------------------
RESULTS
------------------

Here is an example printout of running this script for 30s. 
Under our default settings, there are 81 points total to be earned in a game. 

UCB bidding + logical playing / Logical bidding + playing / Random bidding + playing
NUMBER OF GAMES PLAYED:  594
AVG SCORES:  [33.978, 25.717, 15.867]
CONFIDENCE BAND FOR SCORE:  [(33.108, 34.848), (24.846, 26.587), (15.207, 16.527)]
WIN RATES:  [0.683, 0.287, 0.055]
CONFIDENCE BAND FOR WIN RATE:  [(0.646, 0.720), (0.251, 0.324), (0.037, 0.073)]

For a better comparison, Michael (a novice human) tried playing these agents for ten games. 
(Michael played shorter games with 29 total possible points.)

You, human / UCB bidding + logical playing / Logical bidding + playing / Random bidding + playing
NUMBER OF GAMES PLAYED:  10
AVG SCORES:  [14.2, 16.7, 12.2, 5.9]
CONFIDENCE BAND FOR SCORE:  [(9.23, 19.16), (12.28, 21.11), (8.84, 15.55), (3.00, 8.79)]
WIN RATES:  [0.4, 0.6, 0.1, 0.0]
CONFIDENCE BAND FOR WIN RATE:  [(0.079, 0.720), (0.279, 0.920), (-0.095, 0.296), (0.0, 0.0)]

"""

import sys
import time
import math
import itertools as it
import statistics as stats

from policies import random_bid, random_play, logical_bid, logical_play, flat_ucb_bid, human_bid, human_play # add other polciies here
from ohhell import Game
from player import Player

# --------------------------
# PARSE ARGUMENTS
# --------------------------

if __name__ == "__main__":

    human = False 
    if len(sys.argv) > 1:
        
        # time argument: pass in time in sections
        # EXAMPLE CALL:  ./TestOhHell --time 10 
        if sys.argv[1] == "--time":
            time_limit = int(sys.argv[2])

        # human argument: play Oh Hell in the terminal
        # EXAMPLE CALL:  ./TestOhHell --human
        elif sys.argv[1] == "--human":
            human = True
            num_games = 10 

    else:
        time_limit = 30
        # raise RuntimeError("USAGE: ./TestOhHell --time 10") # for 10s we can change this too if we want

    print("GROUP MEMBERS: Callum Legendre and Michael Yao \n")
    print("The game we are creating an agent for is 'Oh Hell' which is a trick taking card game. \n" \
    "There are two phases, a bidding phase and then after each player has bid, a playing phase. \n" \
    "At the end of the game, the player with the most points is the winner, with one point being rewarded for taking a trick, and 10 points being rewarded for taking the same number of tricks as you bid. \n" \
    "The game is played over multiple rounds, with each round having a different number of cards in each players hand. \n")

    print("Our research question is: Given a fixed playing policy, how well can a Flat UCB bidding agent do against a baseline heuristic-based agent?\n")

    print("Our code simulates a game of Oh Hell with 3 different players. \n" \
    "The first player uses our flat UCB algorithm for bidding and our logical playing heuristic for the playing phase; \n" \
    "the second player uses the logical bidding heuristic, and the logical playing heuristc; \n" \
    "and the third player uses a random bidding and playing heuristic. \n" \
    "Our UCB policy uses Flat UCB and simulates as much play as it can in 0.01 of a second, and when the time is up it calculates the expected value of each bid, and then takes the argmax of them. \n" \
    "Our logical bidding and playing policies simulate how a human player would make decisions, and the random policies picks an action uniformly at random. \n")
    

    print("This test script runs 30 seconds of simulated games by default. To run for more or less time, provide the arguments of '--time [seconds]' when running the test script. Here are our results after 30 seconds of simulated play:")
    print("\n \n")

    # --------------------------
    # INITIALIZE GAME
    # --------------------------

    players = [Player(flat_ucb_bid, logical_play), Player(logical_bid, logical_play), Player(random_bid, random_play)]
    if human:
        players = [Player(human_bid, human_play), Player(flat_ucb_bid, logical_play), Player(logical_bid, logical_play), Player(random_bid, random_play)]
    n_players = len(players)

    game = Game(players)

    # traditionally Oh Hell is played with [10, 9, ... , 2, 1, 1, 2, ..., 9, 10] cards dealt each round
    rounds = [7, 6, 5, 6, 7] # a shortened version
    if human:
        rounds = [3, 5] # an even shorter version for human play


    # --------------------------
    # PLAY OH HELL
    # --------------------------

    n = 0 # total number of games
    scores = [] # a list of lists, where each list is [total p1 score for one game, p2 score, p3 score]

    if human:
        while n < num_games:
            print(" \n Beginning round " + str(n + 1) + " / " + str(num_games) + " \n") 
            game_score = game.play(rounds = rounds, human = True)
            scores.append(game_score)
            n += 1

    else: # play for the time limit
        start = time.monotonic()
        deadline = start + time_limit

        while time.monotonic() < deadline:
            game_score = game.play(rounds = rounds)
            scores.append(game_score)
            n += 1


    # --------------------------
    # CALCULATE RESULTS
    # --------------------------

    # -------- SCORE --------

    scores_per_player = [[]] * n_players
    for i in range(n_players):
        scores_per_player[i] = [game_score[i] for game_score in scores]

    mean_scores = [sum(scores_per_player[i]) / n for i in range(n_players)]
    var_scores = [stats.variance(scores_per_player[i], mean_scores[i]) for i in range(n_players)]
    stdev_scores = [stats.stdev(scores_per_player[i], mean_scores[i]) for i in range(n_players)]

    conf_int_scores = [(mean_scores[i] - 1.96 * stdev_scores[i] / math.sqrt(n), mean_scores[i] + 1.96 * stdev_scores[i] / math.sqrt(n)) 
                       for i in range(n_players)] 

    # -------- WIN RATE --------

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


    # --------------------------
    # PRINT RESULTS
    # --------------------------

    print("\n \n")

    if human:
        print("You, human / UCB bidding + logical playing / Logical bidding + playing / Random bidding + playing")
    else:
        print("UCB bidding + logical playing / Logical bidding + playing / Random bidding + playing")

    print("NUMBER OF GAMES PLAYED: ", n)

    print("AVG SCORES: ", mean_scores)

    print("CONFIDENCE BAND FOR SCORE: ", conf_int_scores) 

    print("WIN RATES: ", winrate)

    print("CONFIDENCE BAND FOR WIN RATE: ", conf_int_winrate) 



