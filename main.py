"""Консольная игра «Тамагочи»."""

from game.clicker import SimpleRandomClicker
from game.exceptions import GameError, GameOverError
from game.game import AbstractGame, SimpleGame
from game.models import Food, Medicine
from game.tamagochi import SimpleTamagochi


def show_status(game: AbstractGame) -> None:
    """Показать показатели и сумку переданной игры."""
    status = game.get_status()
    print(
        f'\nГолод: {status["hunger"]}, здоровье: {status["hp"]}, '
        f'энергия: {status["energy"]}, усталость: {status["fatigue"]}, '
        f'монеты: {status["coins"]}'
    )
    print('Еда:', ', '.join(item.name for item in game.food) or 'нет')
    medicines = [
        f'{item.name} ({item.number_of_uses - item.uses} доз)'
        for item in game.medicine
    ]
    print('Лекарства:', ', '.join(medicines) or 'нет')
    if game.tamagochi.is_sick():
        print('Питомец болеет. Отдых восстанавливает меньше сил.')


def run_game(game: AbstractGame) -> None:
    """Запустить меню игры; ошибки действий показать без сбоя программы."""
    while game.tamagochi.is_alive():
        show_status(game)
        print(
            '\n1. Работать\n2. Купить еду\n3. Купить лекарство'
            '\n4. Покормить\n5. Вылечить\n6. Играть (5 монет)'
            '\n7. Отдыхать (5 монет)\n0. Выйти'
        )
        try:
            match input('Выберите действие: ').strip():
                case '1':
                    print(f'Заработано {game.work()} монет.')
                case '2':
                    game.buy_food()
                    print('Еда в сумке.')
                case '3':
                    game.buy_medicine()
                    print('Лекарство в сумке.')
                case '4':
                    game.feed_tamagochi()
                    print('Питомец поел.')
                case '5':
                    game.heal_tamagochi()
                    print('Питомец принял лекарство.')
                case '6':
                    game.play_with_tamagochi()
                    print('Вы поиграли с питомцем.')
                case '7':
                    game.rest_tamagochi()
                    print('Питомец отдохнул.')
                case '0':
                    return
                case _:
                    print('Введите число от 0 до 7.')
        except GameOverError as error:
            show_status(game)
            print(error)
            return
        except GameError as error:
            print(error)


def main() -> None:
    """Создать компоненты и запустить игру; спокойно обработать выход."""
    all_food = [
        Food(name='Бургер', satiety=20, price=40),
        Food(name='Салат', satiety=10, price=20),
        Food(name='Яблоко', satiety=10, price=15),
    ]
    all_medicine = [
        Medicine(name='Ибупрофен', price=30, heal_hp=20, number_of_uses=2),
    ]
    game = SimpleGame(
        SimpleTamagochi(), SimpleRandomClicker(10, 20),
        all_food, all_medicine,
    )
    print('Тамагочи-кликер. Ваш питомец — Пиксель.')
    try:
        run_game(game)
    except (EOFError, KeyboardInterrupt):
        print('\nДо встречи!')


if __name__ == '__main__':
    main()
