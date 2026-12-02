"""Покупки, сумка и ходы игры."""

from abc import ABC, abstractmethod
from dataclasses import replace
from typing import TypeVar

from game.clicker import AbstractClicker
from game.exceptions import (
    EmptyInventoryError,
    GameOverError,
    InvalidChoiceError,
    NotEnoughMoneyError,
)
from game.models import Food, Medicine
from game.tamagochi import AbstractTamagochi

Item = TypeVar('Item', Food, Medicine)
REST_PRICE = 5
PLAY_PRICE = 5


class AbstractGame(ABC):
    """Интерфейс игры для консольного меню."""

    @abstractmethod
    def __init__(self, tamagochi: AbstractTamagochi, clicker: AbstractClicker,
                 all_food: list[Food], all_medicine: list[Medicine]) -> None:
        """Принять питомца, кликер и товары магазина."""
        self.tamagochi = tamagochi

    @abstractmethod
    def work(self) -> int:
        """Вернуть заработок за ход и пополнить кошелёк."""

    @abstractmethod
    def buy_food(self) -> None:
        """Выбрать и купить еду."""

    @abstractmethod
    def buy_medicine(self) -> None:
        """Выбрать и купить лекарство."""

    @abstractmethod
    def feed_tamagochi(self) -> None:
        """Накормить питомца едой из сумки."""

    @abstractmethod
    def heal_tamagochi(self) -> None:
        """Дать питомцу лекарство из сумки."""

    @abstractmethod
    def rest_tamagochi(self) -> None:
        """Оплатить отдых питомца."""

    @abstractmethod
    def play_with_tamagochi(self) -> None:
        """Оплатить игру с питомцем."""

    @abstractmethod
    def get_status(self) -> dict[str, int]:
        """Вернуть показатели питомца и количество монет."""

    @property
    @abstractmethod
    def food(self) -> list[Food]:
        """Вернуть еду из сумки."""

    @property
    @abstractmethod
    def medicine(self) -> list[Medicine]:
        """Вернуть лекарства из сумки."""


class SimpleGame(AbstractGame):
    """Игра с магазином и отдельной сумкой покупок."""

    def __init__(self, tamagochi: AbstractTamagochi, clicker: AbstractClicker,
                 all_food: list[Food], all_medicine: list[Medicine]) -> None:
        """Принять компоненты и каталог; начать игру с 50 монетами."""
        super().__init__(tamagochi, clicker, all_food, all_medicine)
        self._clicker = clicker
        self._all_food = list(all_food)
        self._all_medicine = [replace(item, uses=0) for item in all_medicine]
        self._food: list[Food] = []
        self._medicine: list[Medicine] = []
        self._coins = 50

    def _check_alive(self) -> None:
        """Запретить действия после смерти через GameOverError."""
        if not self.tamagochi.is_alive():
            raise GameOverError('Питомец погиб. Игра окончена.')

    def _finish_turn(self) -> None:
        """Обновить питомца один раз; при смерти вызвать GameOverError."""
        self.tamagochi.update()
        self._check_alive()

    def _pay(self, price: int) -> None:
        """Списать price монет; при нехватке — NotEnoughMoneyError."""
        if self._coins < price:
            message = f'Нужно {price} монет, есть {self._coins}.'
            raise NotEnoughMoneyError(message)
        self._coins -= price

    @staticmethod
    def _choose(items: list[Item]) -> int:
        """Вернуть индекс выбора; пустая сумка и неверный ввод — ошибки."""
        if not items:
            raise EmptyInventoryError('Здесь пока ничего нет.')
        for number, item in enumerate(items, start=1):
            print(f'{number}. {item.name} — {item.price} монет')
        try:
            index = int(input('Номер предмета: ')) - 1
        except ValueError as error:
            raise InvalidChoiceError('Введите номер из списка.') from error
        if not 0 <= index < len(items):
            raise InvalidChoiceError('Такого номера в списке нет.')
        return index

    @property
    def food(self) -> list[Food]:
        """Вернуть копию списка еды, не открывая доступ к сумке."""
        return self._food.copy()

    @property
    def medicine(self) -> list[Medicine]:
        """Вернуть копии лекарств и их счётчиков доз."""
        return [replace(item) for item in self._medicine]

    def work(self) -> int:
        """Начислить и вернуть доход кликера; при смерти — GameOverError."""
        self._check_alive()
        self._clicker.click()
        income = self._clicker.income_per_click
        self._coins += income
        self._finish_turn()
        return income

    def buy_food(self) -> None:
        """Купить выбранную еду; ошибки выбора, денег и смерти — GameError."""
        self._check_alive()
        food = self._all_food[self._choose(self._all_food)]
        self._pay(food.price)
        self._food.append(food)
        self._finish_turn()

    def buy_medicine(self) -> None:
        """Купить новую упаковку; ошибки выбора, денег и смерти — GameError."""
        self._check_alive()
        medicine = self._all_medicine[self._choose(self._all_medicine)]
        self._pay(medicine.price)
        self._medicine.append(replace(medicine, uses=0))
        self._finish_turn()

    def feed_tamagochi(self) -> None:
        """Израсходовать порцию; пустая сумка, ввод и смерть — GameError."""
        self._check_alive()
        index = self._choose(self._food)
        self.tamagochi.feed(self._food[index])
        self._food.pop(index)
        self._finish_turn()

    def heal_tamagochi(self) -> None:
        """Дать одну дозу; пустая сумка, ввод и смерть — GameError."""
        self._check_alive()
        index = self._choose(self._medicine)
        medicine = self._medicine[index]
        self.tamagochi.heal(medicine)
        if medicine.is_empty():
            self._medicine.pop(index)
        self._finish_turn()

    def rest_tamagochi(self) -> None:
        """Оплатить отдых; нехватка денег и смерть вызывают GameError."""
        self._check_alive()
        self._pay(REST_PRICE)
        self.tamagochi.rest()
        self._finish_turn()

    def play_with_tamagochi(self) -> None:
        """Оплатить игру; нехватка денег и смерть вызывают GameError."""
        self._check_alive()
        self._pay(PLAY_PRICE)
        self.tamagochi.play()
        self._finish_turn()

    def get_status(self) -> dict[str, int]:
        """Вернуть новый словарь показателей питомца с ключом coins."""
        return {**self.tamagochi.status(), 'coins': self._coins}
