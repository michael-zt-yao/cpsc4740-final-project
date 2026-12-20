# needs a list of cards for hand
class Player:
    def __init__(self, bidding, playing):
        self.hand = None
        self.bid_policy = bidding
        self.play_policy = playing

    def bid(self, game, trump, illegal):
        return self.bid_policy(game, self.hand, trump, illegal)   

    def play(self, game, trump, bid, played_cards):
        return self.play_policy(game, self.hand, trump, bid, played_cards)   

    