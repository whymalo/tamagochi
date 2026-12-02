"""Ошибки игровых действий."""


class GameError(Exception):
    """Действие нельзя выполнить."""


class NotEnoughMoneyError(GameError):
    """Для покупки не хватает монет."""


class EmptyInventoryError(GameError):
    """В сумке нет нужных предметов."""


class InvalidChoiceError(GameError):
    """Введён неверный номер предмета."""


class EmptyMedicineError(GameError):
    """Лекарство закончилось."""


class GameOverError(GameError):
    """Питомец погиб, игра окончена."""
