"""
Registry: an in-memory collection of model objects (PROG211 Task 3).

Objects are kept in a dictionary keyed by id for O(1) look-ups, and returned
as lists for display. Supports add, update, remove, get, search and display.
"""
from __future__ import annotations

from typing import Callable, Generic, Iterable, Iterator, TypeVar

from ..models import Entity

T = TypeVar("T", bound=Entity)


class Registry(Generic[T]):
    def __init__(self, items: Iterable[T] = ()) -> None:
        self._items: dict[int, T] = {}
        self.replace_all(items)

    # --- CRUD on the in-memory store -----------------------------------------
    def replace_all(self, items: Iterable[T]) -> None:
        self._items = {item.id: item for item in items if item.id is not None}

    def add(self, item: T) -> None:
        if item.id is None:
            raise ValueError("Save the object to the database before adding it to the registry.")
        self._items[item.id] = item

    def update(self, item: T) -> None:
        if item.id not in self._items:
            raise KeyError(f"No {type(item).__name__} with id {item.id}.")
        self._items[item.id] = item

    def remove(self, item_id: int) -> T | None:
        return self._items.pop(item_id, None)

    def get(self, item_id: int) -> T | None:
        return self._items.get(item_id)

    # --- queries -------------------------------------------------------------
    def all(self) -> list[T]:
        return list(self._items.values())

    def filter(self, predicate: Callable[[T], bool]) -> list[T]:
        return [item for item in self._items.values() if predicate(item)]

    def search(self, text: str) -> list[T]:
        """Case-insensitive match against each object's summary()."""
        text = text.strip().lower()
        if not text:
            return self.all()
        return self.filter(lambda item: text in item.summary().lower())

    def display(self) -> list[str]:
        """One line per object, using polymorphic summary()."""
        return [item.summary() for item in self._items.values()]

    # --- Python protocol methods --------------------------------------------
    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[T]:
        return iter(self._items.values())

    def __contains__(self, item_id: object) -> bool:
        return item_id in self._items
