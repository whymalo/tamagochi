"""Состояние питомца и уход за ним."""

from abc import ABC, abstractmethod
from random import random

from game.exceptions import EmptyMedicineError, GameOverError
from game.models import Food, Medicine

MAX_STAT = 100
SICK_CHANCE = 0.08


class AbstractTamagochi(ABC):
    """Интерфейс питомца."""

    @abstractmethod
    def feed(self, food: Food) -> None:
        """Накормить питомца переданной едой."""

    @abstractmethod
    def play(self) -> None:
        """Поиграть с питомцем."""

    @abstractmethod
    def rest(self) -> None:
        """Дать питомцу отдохнуть."""

    @abstractmethod
    def heal(self, medicine: Medicine) -> None:
        """Применить одну дозу переданного лекарства."""

    @abstractmethod
    def status(self) -> dict[str, int]:
        """Вернуть показатели питомца."""

    @abstractmethod
    def is_alive(self) -> bool:
        """Вернуть True, пока питомец жив."""

    @abstractmethod
    def is_sick(self) -> bool:
        """Вернуть True, если питомец болен."""

    @abstractmethod
    def update(self) -> None:
        """Обновить состояние за один ход."""


class SimpleTamagochi(AbstractTamagochi):
    """Питомец с голодом, здоровьем, энергией и усталостью."""

    def __init__(self, name: str = 'Пиксель') -> None:
        """Создать здорового питомца с переданным именем."""
        self.name = name.strip() or 'Пиксель'
        self._hunger = 20
        self._hp = MAX_STAT
        self._energy = 80
        self._fatigue = 0
        self._sick = False

    def _check_alive(self) -> None:
        """Вызвать GameOverError, если питомец погиб."""
        if not self.is_alive():
            raise GameOverError('Питомец погиб. Игра окончена.')

    def feed(self, food: Food) -> None:
        """Уменьшить голод на food.satiety; мёртвому — GameOverError."""
        self._check_alive()
        self._hunger = max(0, self._hunger - food.satiety)
        self._energy = min(MAX_STAT, self._energy + 5)

    def play(self) -> None:
        """Добавить здоровье за игру, потратив силы; мёртвому — ошибку."""
        self._check_alive()
        self._hp = min(MAX_STAT, self._hp + 5)
        self._energy = max(0, self._energy - 10)
        self._fatigue = min(MAX_STAT, self._fatigue + 10)
        self._hunger = min(MAX_STAT, self._hunger + 5)

    def rest(self) -> None:
        """Восстановить силы; при болезни вдвое слабее; мёртвому — ошибку."""
        self._check_alive()
        recovery = 15 if self._sick else 30
        self._energy = min(MAX_STAT, self._energy + recovery)
        self._fatigue = max(0, self._fatigue - recovery)

    def heal(self, medicine: Medicine) -> None:
        """Потратить дозу; вызвать EmptyMedicineError или GameOverError."""
        self._check_alive()
        if medicine.is_empty():
            raise EmptyMedicineError('Это лекарство закончилось.')
        medicine.uses += 1
        self._hp = min(MAX_STAT, self._hp + medicine.heal_hp)
        self._sick = False

    def status(self) -> dict[str, int]:
        """Вернуть копию показателей: hunger, hp, energy и fatigue."""
        return {
            'hunger': self._hunger,
            'hp': self._hp,
            'energy': self._energy,
            'fatigue': self._fatigue,
        }

    def is_alive(self) -> bool:
        """Вернуть True, пока здоровье не опустилось ниже нуля."""
        return self._hp >= 0

    def is_sick(self) -> bool:
        """Вернуть признак болезни."""
        return self._sick

    def update(self) -> None:
        """Учесть один ход: голод, усталость и болезнь; мёртвых не менять."""
        if not self.is_alive():
            return
        self._hunger = min(MAX_STAT, self._hunger + 4)
        self._energy = max(0, self._energy - 3)
        self._fatigue = min(MAX_STAT, self._fatigue + 3)
        if not self._sick and random() < SICK_CHANCE:
            self._sick = True
        if self._sick:
            self._hp -= 5
            self._fatigue = min(MAX_STAT, self._fatigue + 5)
        if self._hunger >= 80:
            self._hp -= 10
        if self._energy == 0 or self._fatigue >= 80:
            self._hp -= 5
