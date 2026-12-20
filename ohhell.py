# =========== ACTUAL OH HELL IMPLEMENTATION ===========


import itertools as it
import sys
import copy
import random

from deck import Deck,Card

class Game:
    def __init__(self, players: list):
        # initialize a deck attribute
        self.deck = self.create_deck()
        self.players = players
        self.n_players = len(players)
        self.dealer = random.randint(0, self.n_players - 1)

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

    def illegal_bid(self, bid, previous_bids, num_cards):
        """returns a boolean for whether the proposed bid is illegal. remember only the last player is forbidden
        from bidding num_cards - sum of bids so far !!
        
        - previous_bids is a dictionary of {player: bid}"""

        # check if this player is the last
        if len(previous_bids) == self.n_players - 1:
            is_illegal = (bid == 
                          num_cards - sum(list(previous_bids.values()))
                          )
            return is_illegal
        else:
            return False

    def reset_game(self):
        self.deck = self.create_deck()
        self.dealer = random.randint(0, self.n_players - 1)

    def play(self, rounds = [4]):
        """outer loop for the game, loops over play_round()
        
        args:
            - n_players: integer number of players
            - dealer: index of dealer (counting from 0)
            - bid_policies: list of bidding policy functions
            - play_policies: list of playing policy functions
            - rounds: a list of rounds with cards dealt per round, e.g.
                        [6, 7] would play a round with 6 cards dealt per hand, then a round with 7 cards 
                        
        """

        self.reset_game()

        results = []

        # loop to call play_round()
        for num_cards in rounds:
            bids, trump = self.get_bids(num_cards)
            result = self.play_phase(num_cards, bids, trump)
            results.append(result)
            # after the round is done
            self.dealer = (1 + self.dealer) % self.n_players

        scores = []
        for i in range(self.n_players):
            score = 0    
            for result in results:
                score += result[i]
            scores.append(score)

        return scores

    def get_bids(self, num_cards):
        """deal hands to each player and ask them for bids
        
        returns:
        - bids: dict {players in order of bid: bid}
        - trump
        """

        # for each player
        for player in self.players:
            # deal them num_cards
            player.hand = self.deal(num_cards)
        
        # get trump suit (deal one card and look at suit)
        trump = self.deal(1)[0]

        # after everyone has been dealt cards, reset deck
        self.deck = self.create_deck()

        # order the players going around the table, to the left of the dealer
        bidding_order = []
        for i in range(self.n_players):
            player_idx = (i + 1 + self.dealer) % self.n_players
            bidding_order.append(self.players[player_idx])

        # get each player's bid
        bids = {}
        for player in bidding_order:
            bids[player] = player.bid(self, trump, bids)

        return (bids, trump)

    def play_phase(self, num_cards, bids, trump):

        bidding_order = list(bids.keys())

        # dictionary that records how many tricks each player takes that round
        player_tricks = dict.fromkeys(self.players, 0) 

        # for the first trick, players play in the same order as they bid
        playing_order = bidding_order

        for i in range(num_cards): # i.e. for each trick
            played_cards = []
            for player in playing_order:
                # tell each player how many tricks they took
                tricks_taken = player_tricks[player]
                # everyone play a card 
                played_cards.append(player.play(self, trump, bids[player], tricks_taken, played_cards))

            # decide winner
            winning_card = self.trick_winner(played_cards, trump)
            winner = playing_order[winning_card] # this is the player object of the winner
            player_tricks[winner] += 1

            # winner leads for next trick
            winner_idx = self.players.index(winner) # this is the index of the winner in [player1, p2, p3]
            playing_indices = [(k + winner_idx) % self.n_players for k in range(self.n_players)] 
            playing_order = [self.players[player_idx] for player_idx in playing_indices]
            
        # score based on tricks taken and bids

        player_scores = [0] * self.n_players
        
        # score the number of tricks
        # that is, make a list [p1 score, p2 score, p3 score] 
        # and compute scores based on whether you took as many tricks as you bid
        for i, player in enumerate(self.players):
            score = (player_tricks[player] + 10 if player_tricks[player] == bids[player]
                     else player_tricks[player])
            player_scores[i] = score

        return player_scores

    def trick_winner(self, played_cards: list, trump: Card):
        # highest  trump
        trumps = [c for c in played_cards if c.same_suit(trump)]

        if len(trumps) > 0:
            return played_cards.index(max(trumps, key = lambda c: c.rank()))
        
        # highest card of suit led
        led_suit = [c for c in played_cards if c.same_suit(played_cards[0])]
        return played_cards.index(max(led_suit, key = lambda c: c.rank()))

        
