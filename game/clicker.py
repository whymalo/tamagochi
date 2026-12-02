"""Заработок монет за работу."""

from abc import ABC, abstractmethod
from random import randint


class AbstractClicker(ABC):
    """Интерфейс кликера."""

    @abstractmethod
    def __init__(self) -> None:
        """Подготовить кликер к работе."""

    @property
    @abstractmethod
    def income_per_click(self) -> int:
        """Вернуть заработок за последний клик."""

    @abstractmethod
    def click(self) -> None:
        """Рассчитать заработок за один клик."""


class SimpleRandomClicker(AbstractClicker):
    """Кликер со случайным заработком в заданных пределах."""

    def __init__(self, min_income: int = 10, max_income: int = 20) -> None:
        """Задать границы дохода; неверный диапазон вызывает ValueError."""
        if not 0 < min_income <= max_income:
            raise ValueError('Доход должен быть положительным.')
        self._min_income = min_income
        self._max_income = max_income
        self._income_per_click = 0

    @property
    def income_per_click(self) -> int:
        """Вернуть количество монет за последний клик."""
        return self._income_per_click

    def click(self) -> None:
        """Выбрать доход в пределах min_income и max_income включительно."""
        self._income_per_click = randint(self._min_income, self._max_income)
