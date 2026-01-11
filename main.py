from src import engine
from src.models import EndOfTurnAction, UserAction


def main():
    engine.generate_random_seed()
    deck = engine.Deck()
    players = engine.initialize_players(deck)
    game = engine.GameState(deck=deck, players=players)
    game.asker = game.players[game.n_turns]

    while True:
        print(game.status)

        if game.deck.n_cards_in_pile == 0 and not game.any_incomplete_sets():
            break

        action = turn(game)

        if action == EndOfTurnAction.game_complete:
            break

        if not action == EndOfTurnAction.fished_different_card:
            continue
            
        game.update_asker()
        
    game_summary = game.summarize()
    print(game_summary)


def turn(game: engine.GameState) -> EndOfTurnAction:
    print(f'{game.asker.name} á leik')

    rank_asked = engine.prompt_asker()
    askees = [player for player in game.players if player != game.asker]
    actions = []

    for askee in askees:
        action = engine.prompt_askee(askee)

        if action == UserAction.go_fish:
            continue

        engine.deliver(askee=askee, game=game)
        actions.append(action)

    return engine.determine_end_of_turn_action(
        game=game, actions=actions, rank_asked=rank_asked
    )


if __name__ == '__main__':
    main()