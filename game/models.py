"""Еда и лекарства."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Food:
    """Еда: название, насыщение и цена в монетах."""

    name: str
    satiety: int
    price: int

    def __post_init__(self) -> None:
        """Проверить поля; при неверных значениях вызвать ValueError."""
        if not self.name.strip() or self.satiety <= 0 or self.price < 0:
            raise ValueError('У еды должны быть название и верные параметры.')


@dataclass
class Medicine:
    """Лекарство: цена, восстановление здоровья и число доз."""

    name: str
    price: int
    heal_hp: int
    number_of_uses: int
    uses: int = 0

    def __post_init__(self) -> None:
        """Проверить поля; при неверных значениях вызвать ValueError."""
        if (not self.name.strip() or self.price < 0 or self.heal_hp <= 0
                or self.number_of_uses <= 0
                or not 0 <= self.uses <= self.number_of_uses):
            raise ValueError('У лекарства неверные параметры.')

    def is_empty(self) -> bool:
        """Вернуть True, если использованы все дозы."""
        return self.uses >= self.number_of_uses
