# needs a list of cards for hand
class Player:
    def __init__(self, bidding, playing):
        """takes in a bidding and a playing policy. makes a Player object with a hand attribute"""
        self.hand = None # list of cards!
        self.bid_policy = bidding
        self.play_policy = playing

    def bid(self, game, trump, previous_bids):
        # ask how many players there are
        # looks at bids so far and decides whether it's the last 
        return self.bid_policy(game, self, trump, previous_bids)   

    def play(self, game, trump, bid, tricks_taken: int, played_cards):
        # choose a card to play
        played_card = self.play_policy(game, self.hand, trump, bid, tricks_taken, played_cards)   
        # play that card, i.e. remove it from the hand
        self.hand.remove(played_card)
        return played_card

    