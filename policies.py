import math
import random
import time

from ohhell import Game
from deck import Card, Deck
from player import Player

# --- bid heuristics ---

def random_bid(game, player, trump, previous_bids):
    hand = player.hand
    legal_bids = [b for b in range(len(hand) + 1) if not game.illegal_bid(b, previous_bids, len(hand))]

    return random.choice(legal_bids)


# monte carlo bid
def flat_ucb_bid(game, own_player, trump, previous_bids, time_limit = 0.001):

    start = time.monotonic()
    deadline = start + time_limit

    hand = own_player.hand

    num_cards = len(hand)

    # for each possible bid, start with [0 total reward, 0 visits]
    legal_bids = [bid for bid in range(num_cards + 1) 
                  if not game.illegal_bid(bid, previous_bids, num_cards)]
    bid_stats = {bid: [0, 0] for bid in legal_bids} # [0 total reward, 0 visits]

    total_visits = 0


    # the actual game is passed in so we can check what bids are illegal
    # but we'll do our simulated playouts on a new instance of the Game class
    # so that the bidding agent doesn't have access to its opponent's actual strategies
    # and instead simulates against two rules-based opponents

    n_players = game.n_players
    # figure out which player is calling this function
    own_idx = game.players.index(own_player)

    # to initialize the game we'll just put in logical players
    # note that the player at own_idx corresponds to this monte carlo player
    # but its bidding policy is just a placeholder because we'll manually input the UCB bids
    sim_players = [Player(logical_bid, logical_play) for _ in range(game.n_players)]

    other_players = [p for p in sim_players if sim_players.index(p) != own_idx]

    sim_game = Game(sim_players)
    sim_game.dealer = game.dealer

    while time.monotonic() < deadline:
        # pick a bid to try
        ucb_scores = {bid: ucb(stat, total_visits) for bid, stat in bid_stats.items()}
        bid = max(ucb_scores.items(), key = lambda x: x[1])[0]

        # play out
        own_result = playout(bid, sim_game, sim_players, other_players, own_player, game, hand, trump, previous_bids)

        # backprop
        bid_stats[bid][0] += own_result # total reward
        bid_stats[bid][1] += 1 # visit count

        total_visits += 1

    # return max average score
    bid_av_score = {bid: stat[0] / stat[1] for bid, stat in bid_stats.items() if stat[1] > 0}
    best_bid = max(bid_av_score.items(), key = lambda x: x[1])[0]
    return best_bid
    
def ucb(stat, total_visits):
    """ucb scores for a list stat = [reward, visits] where both entries can be zero"""
    if stat[1] == 0 or total_visits == 0:
        return math.inf
    else:
        # scale rewards by dividing by 10, so that they're closer to the (0,1) range
        return stat[0] / (stat[1] * 10) + math.sqrt(2 * math.log(total_visits) / stat[1])

def playout(bid, sim_game, sim_players, other_players, own_player, game, hand, trump, previous_bids):

        num_cards = len(hand)
        own_idx = game.players.index(own_player)
        sim_own_player = sim_players[own_idx]

        # we see the previous bids, own hand, and ucb recommended bid

        # deal everyone else cards
        # take a full deck, remove our own hand and trump
        sim_game.deck = sim_game.create_deck()
        sim_game.deck.remove(hand + [trump])        
        # deal yourself your own hand
        sim_players[own_idx].hand = hand.copy()
        
        # and deal that out to each player
        for p in other_players:
            # deal them num_cards
            p.hand = sim_game.deal(num_cards)

        bids = {sim_players[game.players.index(player)]: previous_bid for player, previous_bid in previous_bids.items()}
        bids[sim_own_player] = bid

        # call logical players to bid if they are yet to bid
        if len(bids) < sim_game.n_players:
            # figure out bidding order

            bidding_order = []
            for i in range(sim_game.n_players):
                player_idx = (i + 1 + sim_game.dealer) % sim_game.n_players
                bidding_order.append(sim_game.players[player_idx])

            # then figure out next player
            # where you are in the bidding order
            own_bid_idx = bidding_order.index(sim_own_player) 
            # only ask people after you to bid
            bidding_order = bidding_order[(own_bid_idx + 1):]

            for p in bidding_order:
                bids[p] = p.bid(sim_game, trump, bids)

        # now we can call sim_game.play_phase(num_cards, bids, trump)
        # because we have all the bids, we know the trump,
        # and every player has been assigned a hand and the game has had a dealer set
        sim_result = sim_game.play_phase(num_cards, bids, trump)

        own_result = sim_result[own_idx]

        return own_result

# logical heuristic bid
def logical_bid(game, own_player, trump, previous_bids):

    hand = own_player.hand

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
            if best_in_hand.rank() > max_rank_played and (played_cards[0].same_suit(trump) or len(played_trumps) == 0):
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
