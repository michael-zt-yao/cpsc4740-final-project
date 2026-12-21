import math
import random
import time

from ohhell import Game
from deck import Card, Deck
from player import Player

"""
----------------------
BIDDING POLICIES
----------------------
"""

def random_bid(game, player, trump, previous_bids):
    """makes a random bid
    
    args:
    - game: Game object for current game
    - player: Player object for player bidding
    - trump: Card object representing trump card
    - previous_bids: a dict (keyed by actual players in game) of bids made so far
    
    returns:
    - integer, random legal bid
    """

    hand = player.hand
    legal_bids = [b for b in range(len(hand) + 1) if not game.illegal_bid(b, previous_bids, len(hand))]

    return random.choice(legal_bids)

# logical heuristic bid
def logical_bid(game, own_player, trump, previous_bids):
    """rules-based heuristic bidder
    
    args:
    - game: Game object for current game
    - player: Player object for player bidding
    - trump: Card object representing trump card
    - previous_bids: a dict (keyed by actual players in game) of bids made so far
    
    returns:
    - integer bid
    """
    
    hand = own_player.hand

    trump_threshold = 0
    high_card_threshold = 0

    # the idea is to count the number of cards with rank greater than a certain threshold
    # raise the threshold for bigger hands, as it's more likely opponents also have high cards

    match len(hand):
        case 1: # only one trick in the round
            trump_threshold = 4

            if len(previous_bids) == 0:
                high_card_threshold = 8
            else: # if you're not leading, your non-trump cards probably won't score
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

    # if the bid is illegal, try another bid
    if game.illegal_bid(bid, previous_bids, len(hand)) and bid == 0:
        # if you bid zero, you have to bid one higher
        bid += 1
    elif game.illegal_bid(bid, previous_bids, len(hand)) and bid != 0:
        # otherwise, it's always easier to take one fewer trick than one more
        bid -= 1

    return bid


# monte carlo bid
def flat_ucb_bid(game, own_player, trump, previous_bids, time_limit = 0.01):
    """Monte Carlo (Flat UCB) bidding agent
    
    args:
    - game: Game object for current game
    - own_player: Player object for player bidding
    - trump: Card object representing trump card
    - previous_bids: a dict (keyed by actual players in game) of bids made so far
    - time_limit (optional): how long the Monte Carlo agent has to return a bid
    
    returns:
    - integer bid
    """

    start = time.monotonic()
    deadline = start + time_limit

    hand = own_player.hand
    num_cards = len(hand)

    # for each possible bid, start with [0 total reward, 0 visits]
    legal_bids = [bid for bid in range(num_cards + 1) 
                  if not game.illegal_bid(bid, previous_bids, num_cards)]
    bid_stats = {bid: [0, 0] for bid in legal_bids} # [0 total reward, 0 visits]

    total_visits = 0

    # ---------------------------
    # INITIALIZE SIMULATED GAMES
    # ---------------------------

    # the actual game is passed in so we can check what bids are illegal
    # but we'll do our simulated playouts on a new instance of the Game class
    # so that the bidding agent doesn't have access to its opponent's actual strategies
    # and instead simulates against rules-based opponents

    n_players = game.n_players
    # figure out which player this function is
    own_idx = game.players.index(own_player)

    # to initialize the game we'll just put in logical players
    # note that the player at own_idx corresponds to this monte carlo player
    # but its bidding policy is just a placeholder because we'll manually input the UCB bids
    sim_players = [Player(logical_bid, logical_play) for _ in range(game.n_players)]

    other_players = [p for p in sim_players if sim_players.index(p) != own_idx]

    sim_game = Game(sim_players)
    sim_game.dealer = game.dealer


    # ---------------------------------
    # MAIN MONTE CARLO SIMULATION LOOP
    # ---------------------------------

    while time.monotonic() < deadline:
        # pick a bid to try using UCB
        ucb_scores = {bid: ucb(stat, total_visits) for bid, stat in bid_stats.items()}
        bid = max(ucb_scores.items(), key = lambda x: x[1])[0]

        # deal hands randomly to the other players
        # simulate a rollout
        own_result = playout(bid, sim_game, sim_players, other_players, own_player, game, hand, trump, previous_bids)

        # backprop
        bid_stats[bid][0] += own_result # total reward
        bid_stats[bid][1] += 1 # visit count

        total_visits += 1

    # return max average score (out of bids that have been tried)
    bid_av_score = {bid: stat[0] / stat[1] for bid, stat in bid_stats.items() if stat[1] > 0}
    best_bid = max(bid_av_score.items(), key = lambda x: x[1])[0]
    return best_bid
    
def ucb(stat, total_visits):
    """ucb scores for a list 
    
    arguments:
    - stat : [reward, visits] for a particular bid, where both rewards and visits can be zero
    - total_vists: int of how many simulations have been run in total. can be zero
    
    returns:
    - the UCB score of a particular bid
    """
    if stat[1] == 0 or total_visits == 0:
        return math.inf
    else:
        # scale rewards by dividing by 10, so that they're closer to the (0,1) range
        return stat[0] / (stat[1] * 10) + math.sqrt(2 * math.log(total_visits) / stat[1])

def playout(bid, sim_game, sim_players, other_players, own_player, game, hand, trump, previous_bids):
    """randomly deal hands to other players and simulate a rollout
    
    args:
    - bid: the bid we're simulating a rollout for
    - sim_game: the Game object we're using for simulated rollots
    - sim_players: a list of Player objects (the rule-based players we're simulating play against)
    - other_players: a list, like sim_players, but excluding this current monte carlo player
    - own_player: the Player object we're simulating rollouts for
    - game: the actual Game object we want to make a bid for
    - trump: the Card object for the trump card
    - previous_bids: a dict (keyed by actual players in game) of bids made so far

    returns:
    - score at the end of the rollout
    """

    num_cards = len(hand)
    own_idx = game.players.index(own_player)
    sim_own_player = sim_players[own_idx]


    # --------------------
    # RANDOMLY DEAL HANDS
    # --------------------
    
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

    # ----------------------------------
    # SIMULATE BIDDING FOR OTHER PLAYERS
    # ----------------------------------

    # bids is a dict of {sim_player: bid}. we want to have a bid for every player in sim_players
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

    # -----------
    # PLAY PHASE
    # -----------

    # now we can call sim_game.play_phase(num_cards, bids, trump)
    # because we have all the bids, we know the trump,
    # and every player has been assigned a hand and the game has had a dealer set
    sim_result = sim_game.play_phase(num_cards, bids, trump)

    own_result = sim_result[own_idx]

    return own_result

def human_bid(game, own_player, trump, previous_bids):
    """to let a human play Oh Hell. prints out the game state and asks for input in the terminal
    
    args:
    - game: Game object for current game
    - own_player: Player object for player bidding
    - trump: Card object representing trump card
    - previous_bids: a dict (keyed by actual players in game) of bids made so far
    
    returns:
    - integer bid
    """

    print("There are " + str(game.n_players) + " players. They have bid " + str(list(previous_bids.values())))
    print("The trump card is " + str(trump) + " .")
    print("Your hand is: " + str(own_player.hand))

    bid = int(input("Please enter your bid: "))

    return bid

"""
----------------------
PLAYING POLICIES
----------------------
"""

def random_play(game, hand, trump: Card, bid, tricks_taken, played_cards):
    """randomly plays a card
    
    args:
    - game: Game object for current game
    - hand: list of Card objects
    - trump: Card object representing trump card
    - bid: what this player bid (int)
    - tricks_taken: how many tricks have been taken so far
    - played_cards: list of Card objects for every card played so far
    
    returns:
    - Card object to play
    """

    if len(played_cards) > 0: # if not leading
        # if you can follow suit, pick a random card from that suit
        cards_in_suit = [c for c in hand if c.same_suit(played_cards[0])]
        if len(cards_in_suit) > 0:
            return random.choice(cards_in_suit)

    # otherwise return any random card
    return random.choice(hand)

def logical_play(game, hand, trump: Card, bid, tricks_taken, played_cards):
    """rule-based heuristic for the playing phase
    
    args:
    - game: Game object for current game
    - hand: list of Card objects
    - trump: Card object representing trump card
    - bid: what this player bid (int)
    - tricks_taken: how many tricks have been taken so far
    - played_cards: list of Card objects for every card played so far
    
    returns:
    - Card object to play
    """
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


def human_play(game, hand, trump: Card, bid, tricks_taken, played_cards):
    """to let a human play Oh Hell. prints out the game state and asks for input in the terminal
    
    args:
    - game: Game object for current game
    - hand: list of Card objects
    - trump: Card object representing trump card
    - bid: what this player bid (int)
    - tricks_taken: how many tricks have been taken so far
    - played_cards: list of Card objects for every card played so far
    
    returns:
    - Card object to play
    """

    print("There are " + str(game.n_players) + " players. They have played " + str(played_cards))
    print("The trump card is " + str(trump) + " .")
    print("Your hand is: " + str(hand))
    print("You bid " + str(bid) + " tricks and you have taken " + str(tricks_taken))

    bid = input("Please enter the card you want to play, e.g. 13C and 14C would be the King and Ace of Clubs respectively: ")

    card = [c for c in hand if str(c) == bid][0]

    return card