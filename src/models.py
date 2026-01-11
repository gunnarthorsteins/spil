
from collections import defaultdict
from dataclasses import dataclass
from enum import Enum, auto
from typing import Annotated

from src import config


Rank = Annotated[int, "1-13"]


class EndOfTurnAction(Enum):
    fished_different_card = auto()
    fished_same_card = auto()
    game_complete = auto()
    received = auto()


class Suits(Enum):
    # unicode
    hearts = '\u2661'
    spades = '\u2664'
    diamonds = '\u2662'  
    clubs = '\u2667'


class UserAction(Enum):
    deliver = 'g'  # gefa
    go_fish = 'v'  # veida


@dataclass
class Card:
    suit: Suits
    rank: Rank

    def __str__(self):
        rank_str = config.CARD_MAPPING.get(self.rank, str(self.rank))

        return f'{rank_str}{self.suit.value}'


class Hand:
    def __init__(self, cards: list[Card]):
        self.cards = cards

    def remove(self, card: Card):
        self.cards.remove(card)

    def receive(self, card: Card):
        self.cards.append(card)

    def are_incomplete_sets(self):
        counts = defaultdict(int)

        for card in self.cards:
            counts[card.rank] += 1

        return any(count < 4 for count in counts.values())

    def __str__(self):
        grouped: dict[int, list[str]] = defaultdict(list)

        for card in self.cards:
            grouped[card.rank].append(card.suit.value)

        lines = []
        complete_ranks: list[int] = []

        for rank in sorted(grouped):
            suits = grouped[rank]

            if len(suits) == 4:
                complete_ranks.append(rank)
                continue

            rank_str = config.CARD_MAPPING.get(rank, str(rank))
            lines.append(f"{rank_str}{''.join(suits)}")

        if complete_ranks:
            complete_str = ", ".join(
                config.CARD_MAPPING.get(rank, str(rank))
                for rank in complete_ranks
            )
            lines.append(f"slagir: {complete_str}")

        return "\n".join(lines)


@dataclass
class Player:
    name: str
    hand: Hand