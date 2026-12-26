from dataclasses import dataclass
from typing import Protocol

import psycopg


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    available: int


class InventoryRepository(Protocol):
    def find(self, sku: str) -> InventoryItem | None: ...

    def ready(self) -> bool: ...


class PostgresInventoryRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def find(self, sku: str) -> InventoryItem | None:
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            row = connection.execute(
                "SELECT sku, name, available FROM inventory.items WHERE sku = %s",
                (sku,),
            ).fetchone()
        return InventoryItem(*row) if row else None

    def ready(self) -> bool:
        try:
            with psycopg.connect(self.database_url, connect_timeout=3) as connection:
                connection.execute("SELECT sku FROM inventory.items LIMIT 1")
            return True
        except psycopg.Error:
            return False
