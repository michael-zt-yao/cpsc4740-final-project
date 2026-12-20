import random
from deck import Card, Deck

# bid function (game, hand, trump, illegal_bid)
    # if bid illegal then go to next best bid

def random_bid(game, hand, trump, illegal_bid: int):
    n_cards = len(hand)
    legal_bids = list(range(n_cards)).remove(illegal_bid)
    return random.choice(legal_bids)


# monte carlo bid
# logical heuristic bid

# play policy function (game, hand, trump, bid, played cards, )
    # logical

def random_play(game, hand, trump: Card, bid, played_cards):
    if len(played_cards) > 0:
        cards_in_suit = [c for c in hand if c.same_suit(played_cards[0])]

        if len(cards_in_suit) > 0:
            return random.choice(cards_in_suit)
        
    return random.choice(hand)

