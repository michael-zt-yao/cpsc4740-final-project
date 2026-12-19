# =========== ACTUAL OH HELL IMPLEMENTATION ===========


import itertools as it
import sys
import copy

from deck import Deck,Card

class Game:
    def __init__(self):
        # initialize a deck attribute
        self.deck = None 

    def all_ranks(self):
        return range(2, 14+1) # order cards 2, 3,..., J, Q, K, A, with A being 14

    def all_suits(self):
        return ['S', 'H', 'D', 'C']

    def deck(self):
        # create a new deck, shuffle, and add it to the object and return it
        cards = Deck(self.all_ranks(), self.all_suits(), 1)
        # shuffle the deck object, mutating it in place
        cards.shuffle()

        self.deck = cards
        return cards

    def deal(self, count):
        # must first create a deck
        # this deals the top `count` cards, i.e. returns them as a list and removes them from the deck

        return self.deck.deal(count)

    def play(self, n_players = 3, dealer = 0, bid_policies, play_policies, rounds = [4]):
        """outer loop for the game, loops over play_round()
        
        args:
            - n_players: integer number of players
            - dealer: index of dealer (counting from 0)
            - bid_policies: list of bidding policy functions
            - play_policies: list of playing policy functions
            - rounds: a list of rounds with cards dealt per round, e.g.
                        [6, 7] would play a round with 6 cards dealt per hand, then a round with 7 cards 
                        
        """

        # loop to call play_round()


    def play_round(self, n_players = 3, dealer = 0, bid_policies, play_policies, rounds = [4])