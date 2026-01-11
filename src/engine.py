import random

import requests

from src import config
from src.models import (
    Card, EndOfTurnAction, Hand, Player, Rank, Suits, UserAction
)


class Deck:
    def __init__(self):
        pile = list()

        for number in range(1, 14):
            for suit in Suits:
                card = Card(suit=suit, rank=number)
                pile.append(card)

        random.shuffle(pile)
        self.pile = pile

    @property
    def n_cards_in_pile(self):
        return len(self.pile)

    def pick(self) -> Card | None:
        return self.pile.pop() if len(self.pile) > 0 else None


class GameState:
    def __init__(self, deck: Deck, players: list[Player]):
        self.deck = deck
        self.players = players
        self.n_turns = 0

    @property
    def status(self) -> str:
        lines = []

        for player in self.players:
            lines.append(player.name)
            lines.append(str(player.hand))
            lines.append("")
            
        if self.deck.n_cards_in_pile < 10:
            lines.append(f'{len(self.deck.pile)} spil eftir í bunkanum')
            lines.append("")

        return "\n".join(lines)

    def any_incomplete_sets(self) -> bool:
        return any(
            [player.hand.are_incomplete_sets() for player in self.players]
        )

    def give(self, card: Card) -> None:
        self.asker.hand.receive(card)

    def go_fish(self) -> Rank | None:
        card = self.deck.pick()

        if card is None:
            print('Bunkinn er tómur, gat ekki dregið spil')
            
        else:
            print(f'{self.asker.name} veiðir {str(card)}\n======================')
            self.asker.hand.receive(card)

            return card.rank

    def summarize(self) -> str:
        results = []

        for player in self.players:
            results.append((player.name, len(player.hand.cards) // 4))

        results.sort(key=lambda x: x[1], reverse=True)

        lines = ["Spili lokið. Úrslitin eru eftirfarandi:"]

        for i, (name, n_sets) in enumerate(results, start=1):
            lines.append(f"{i}. {name}: {n_sets} slagir")

        return "\n".join(lines)

    def update_asker(self) -> None:
        self.n_turns += 1
        asker_index = self.n_turns % len(self.players)
        self.asker = self.players[asker_index]


def deliver(askee: Player, game: GameState) -> None:
    """_summary_

    Have a for loop rather than a while loop to allow
    for max three attempts, mostly to handle the edge 
    case where a user accidentally presses 'g' when
    their hand is empty.

    Args:
        askee (Player): _description_
        game (GameState): _description_
    """

    for attempt in range(3):
        rank_to_deliver_raw = input(
            'Hvaða spil: (númer, t.d. 7 fyrir sjöu/r): '
        )
        try:
            rank_to_deliver = int(rank_to_deliver_raw)
        except ValueError:
            print(f'Skil ekki {rank_to_deliver_raw}')
            continue
            
        print(f'Þú valdir {rank_to_deliver}')
        cards = _get_cards(rank=rank_to_deliver, askee=askee)

        if not cards:
            print(f'Fann ekki {rank_to_deliver} á hendi hjá {askee.name}')
            if attempt < 2:
                print('Reyndu aftur')
                continue
            else:
                print('Þrjár misteknar tilraunir. Hætti við.')

        for card in cards:
            askee.hand.cards.remove(card)
            game.give(card)

        break


def determine_end_of_turn_action(game: GameState, actions: list[Rank | None], rank_asked: Rank) -> EndOfTurnAction:
    if not all([action is UserAction.go_fish for action in actions]):
        return EndOfTurnAction.received

    rank_fished = game.go_fish()

    if rank_fished is None:
        return EndOfTurnAction.fished_different_card  # Same downstream behavior
    elif rank_fished == rank_asked:
        print('Þar var heppnin með þér, þú dróst spilið sem þú spurðir um!')

        return EndOfTurnAction.fished_same_card
    else:
        return EndOfTurnAction.fished_different_card


def generate_random_seed():
    return random.randint(0, 2**32 - 1)
    response = requests.get(
        config.RANDOM_SEED_URL,
        params=config.RANDOM_SEED_PARAMS,
        timeout=5,
    )
    response.raise_for_status()
    seed = int(response.text.strip())
    random.seed(seed)


def initialize_players(deck: Deck) -> list[Player]:
    players = []
    
    for i in range(config.N_PLAYERS):
        player = _initialize_player(index=i, deck=deck)
        players.append(player)

    return players


def prompt_askee(askee: Player) -> UserAction:
    while True:
        action_raw = input(
            f'{askee.name}, viltu gefa spil eða að andstæðingurinn veiði? (g/v): '
        )

        try:
            return UserAction(action_raw)
        except ValueError:
            print(f"""Skil ekki {action_raw}, vinsamlegast stimplið annaðhvort g eda v. Reyndu aftur""")


def prompt_asker() -> Rank:
    while True:
        asker_input_str = input('Hvað spyrðu um? (sláðu inn tölu 1-13): ')

        try:
            asker_input = int(asker_input_str)

            if asker_input > 13 or asker_input < 1:
                print(f"""Talan skal vera á bilinu [1, 13], þú slóst inn {asker_input}. Reyndu aftur""")
                continue
            
            return asker_input

        except ValueError:
            print(f'Skil ekki {asker_input_str}, vinsamlegast reynið aftur')



def _get_cards(rank: int, askee: Player) -> list[Card]:
    return [card for card in askee.hand.cards if rank == card.rank]


def _initialize_player(index: int, deck: Deck):
    player_name = input(f"Sláðu inn nafn leikmanns #{index+1}: ").strip()
    cards = [deck.pick() for _ in range(config.N_CARDS_AT_START_OF_GAME)]
    hand = Hand(cards)

    return Player(name=player_name, hand=hand)
