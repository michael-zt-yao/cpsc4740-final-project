import random
from deck import Card, Deck

# --- bid heuristics ---

def random_bid(game, hand, trump, illegal_bid: int):
    n_cards = len(hand)
    legal_bids = [b for b in range(n_cards + 1)]
    legal_bids.remove(illegal_bid)
    return random.choice(legal_bids)


# monte carlo bid

# logical heuristic bid
def logical_bid(game, hand, trump, illegal_bid):

    # count number of trumps
        # 1 trump above certain value = 1 bid
        # value changes depending on number of cards in the trick
            # (5 of trump suit is worth more on a hand of 1 card than it is on hand of 7)

    # count number of high cards
        # 1 card above certain value = 1 bid



# --- play heuristics ---
def random_play(game, hand, trump: Card, bid, played_cards):
    if len(played_cards) > 0:
        cards_in_suit = [c for c in hand if c.same_suit(played_cards[0])]

        if len(cards_in_suit) > 0:
            return random.choice(cards_in_suit)
        
    return random.choice(hand)

def logical_play(game, hand, trump: Card, bid, played_cards):

    # if tricks taken != tricks bid
        # try and take tricks

    # else
        # try not to take tricks

