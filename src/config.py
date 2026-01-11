import re

N_CARDS_AT_START_OF_GAME = 5
RANDOM_SEED_PARAMS = {
    "num": 1,
    "min": 0,
    "max": 2**32 - 1,
    "col": 1,
    "base": 10,
    "format": "plain",
    "rnd": "new",
}
RANDOM_SEED_URL = "https://www.random.org/integers/"
INPUT_CARD_PATTERN = re.compile(r"^([a-zA-Z])(\d{1,2})$")
CARD_MAPPING = {
    1: 'A',
    11: 'J',
    12: 'Q',
    13: 'K'
}
N_PLAYERS = 2