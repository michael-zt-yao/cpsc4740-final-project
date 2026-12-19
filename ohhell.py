# =========== ACTUAL OH HELL IMPLEMENTATION ===========


import itertools as it
import sys
import copy

from deck import Deck,Card

class Game:
    def __init__(self, players: list, scores: list = []):
        # initialize a deck attribute
        self.deck = self.create_deck()
        self.players = players
        self.dealer = 0
        self.scores = scores

    def all_ranks(self):
        return range(2, 14+1) # order cards 2, 3,..., J, Q, K, A, with A being 14

    def all_suits(self):
        return ['S', 'H', 'D', 'C']

    def create_deck(self):
        # create a new deck, shuffle, and add it to the object and return it
        cards = Deck(self.all_ranks(), self.all_suits(), 1)
        # shuffle the deck object, mutating it in place
        cards.shuffle()

        return cards

    def deal(self, count):
        # must first create a deck
        # this deals the top `count` cards, i.e. returns them as a list and removes them from the deck

        return self.deck.deal(count)

    def legal_bids(self, num_cards, bids_so_far):
        # bids so far is a list
        # you can't bid num_cards - sum(bids_so_far)

    def play(self, dealer = 0, bid_policies, play_policies, rounds = [4]):
        """outer loop for the game, loops over play_round()
        
        args:
            - n_players: integer number of players
            - dealer: index of dealer (counting from 0)
            - bid_policies: list of bidding policy functions
            - play_policies: list of playing policy functions
            - rounds: a list of rounds with cards dealt per round, e.g.
                        [6, 7] would play a round with 6 cards dealt per hand, then a round with 7 cards 
                        
        """

        results = []

        # loop to call play_round()
        for num_cards in rounds:
            results.append(self.play_round(num_cards))
            # after the round is done
            self.dealer += 1


    def play_round(self, num_cards):

        # for each player
            # deal them num_cards
        
        # get trump suit (deal one card and look at suit)

        # after everyone has been dealt cards, reset deck

        # get each player's bid

        # for i in range(num_cards): # i.e. for each trick
            # for players going from left of dealer? (i hate modular arithmetic)

                # everyone play a card (return that card + remove from hand)

            # decide winner 
            
        # score based on tricks taken and bids


        # return scores (list parralel to player order)
