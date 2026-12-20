import random
from deck import Card, Deck

# --- bid heuristics ---

def random_bid(game, hand, trump, previous_bids):
    n_cards = len(hand)
    legal_bids = [b for b in range(n_cards + 1)]

    bid = random.choice(legal_bids)

    # legalise the bid
    if game.illegal_bid(bid, previous_bids, len(hand)) and bid == 0:
        bid += 1
    elif game.illegal_bid(bid, previous_bids, len(hand)) and bid != 0:
        bid -= 1

    
    return bid


# monte carlo bid

# logical heuristic bid
def logical_bid(game, hand, trump, previous_bids):

    trump_threshold = 0
    high_card_threshold = 0
    match len(hand):
        case 1:
            trump_threshold = 4

            if len(previous_bids) == 0:
                high_card_threshold = 8
            else:
                high_card_threshold = 15
        case 2:
            trump_threshold = 5
            high_card_threshold = 11
        case 3:
            trump_threshold = 5
            high_card_threshold = 10
        case 4:
            trump_threshold = 6
            high_card_threshold = 10
        case 5:
            trump_threshold = 7
            high_card_threshold = 10
        case 6:
            trump_threshold = 7
            high_card_threshold = 9
        case 7:
            trump_threshold = 8
            high_card_threshold = 9
        case 8:
            trump_threshold = 9
            high_card_threshold = 9
        case 9:
            trump_threshold = 9
            high_card_threshold = 9
        case _:
            trump_threshold = 9
            high_card_threshold = 8

    # count trumps above threshold
    trumps = [c for c in hand if c.same_suit(trump) and c.rank() >= trump_threshold]
    high_cards = [c for c in hand if not c.same_suit(trump) and c.rank() >= high_card_threshold]

    bid = len(trumps) + len(high_cards)

    # legalise the bid
    if game.illegal_bid(bid, previous_bids, len(hand)) and bid == 0:
        bid += 1
    elif game.illegal_bid(bid, previous_bids, len(hand)) and bid != 0:
        bid -= 1

    return bid


# --- play heuristics ---
def random_play(game, hand, trump: Card, bid, tricks_taken, played_cards):
    if len(played_cards) > 0:
        cards_in_suit = [c for c in hand if c.same_suit(played_cards[0])]

        if len(cards_in_suit) > 0:
            return random.choice(cards_in_suit)
        
    return random.choice(hand)

def logical_play(game, hand, trump: Card, bid, tricks_taken, played_cards):

    # are we leading?
    if len(played_cards) == 0:

        # do we want the trick?
        if bid != tricks_taken:
            return max(hand, key=lambda card: card.rank())
        else:
            non_trumps = [c for c in hand if not c.same_suit(trump)]
            # if you have a non-trump
            if len(non_trumps) > 0:
                return min(non_trumps, key=lambda card: card.rank())
            # otherwise just play your lowest card
            else:
                return min(hand, key=lambda card: card.rank())

    # if not leading
    follow_suit = [c for c in hand if c.same_suit(played_cards[0])]

    # have there been any trumps played yet?
    played_trumps = [c for c in played_cards if c.same_suit(trump)]

    # do we have to follow suit?
    if len(follow_suit) > 0:

        # do we want the trick?
        if bid != tricks_taken:

            # can we take the trick?

            best_in_hand = max(follow_suit, key=lambda card: card.rank())

            # and what's the highest card of the leading suit?
            played_suit = [c for c in played_cards if c.same_suit(played_cards[0])]
            max_rank_played = max(played_suit, key=lambda card: card.rank()).rank()

            # if we can take the trick (no trumps played, we have a higher card)
            if best_in_hand.rank() > max_rank_played and len(played_trumps) == 0:
                return best_in_hand #play max card

            else:
                return min(follow_suit, key=lambda card: card.rank()) # dump lowest card

        # if we dont want the trick
        else:
            return min(follow_suit, key=lambda card: card.rank()) # dump lowest card

    #if we dont have to follow suit
    else:

        trumps = [c for c in hand if c.same_suit(trump)] # trumps in hand

        # do we want it?
        if bid != tricks_taken:
            # can we take it?

            # if we have a trump in our hand
            if len(trumps) > 0:
                max_trump = max(trumps, key=lambda card: card.rank())

                # compute highest trump played. if no trumps played, default to 0
                highest_trump_played = max([c.rank() for c in played_trumps], default = 0)

                # if nobody has played a trump yet, or we can beat the highest trump
                if max_trump.rank() > highest_trump_played:
                    return max_trump # play the highest trump
                else:
                    return min(hand, key=lambda card: card.rank()) #dump lowest card

            # no trumps in hand
            else:
                return min(hand, key=lambda card: card.rank()) #dump lowest card

        # if we don't want the trick
        else:
            non_trumps = [c for c in hand if not c.same_suit(trump)]
            # if you have a non-trump
            if len(non_trumps) > 0: 
                return max(non_trumps, key=lambda card: card.rank()) # dump the highest non-trump
            
            # otherwise play the lowest trump
            else:
                return min(trumps, key=lambda card: card.rank())
