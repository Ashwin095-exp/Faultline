from uuid import UUID

import psycopg
from psycopg.types.json import Jsonb

from common import AppError, ReservationInput, ReservationResult


class ReservationRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def reserve(self, request: ReservationInput) -> ReservationResult:
        lines = sorted((line.model_dump() for line in request.lines), key=lambda line: line["sku"])
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            inserted = connection.execute(
                "INSERT INTO inventory.reservations (order_id, lines, state, total_cents) "
                "VALUES (%s, %s, 'reserved', 0) ON CONFLICT DO NOTHING RETURNING order_id",
                (request.order_id, Jsonb(lines)),
            ).fetchone()
            row = connection.execute(
                "SELECT lines, state, total_cents FROM inventory.reservations "
                "WHERE order_id = %s FOR UPDATE", (request.order_id,),
            ).fetchone()
            if row[0] != lines:
                raise AppError(409, "IDEMPOTENCY_CONFLICT", "Reservation payload differs.")
            if not inserted:
                return ReservationResult(order_id=request.order_id, state=row[1], total_cents=row[2])
            total = 0
            for line in lines:
                item = connection.execute(
                    "SELECT available, unit_price_cents FROM inventory.items WHERE sku = %s FOR UPDATE",
                    (line["sku"],),
                ).fetchone()
                if not item or item[0] < line["quantity"]:
                    raise AppError(409, "INSUFFICIENT_INVENTORY", "Insufficient inventory.")
                total += item[1] * line["quantity"]
                connection.execute(
                    "UPDATE inventory.items SET available = available - %s WHERE sku = %s",
                    (line["quantity"], line["sku"]),
                )
            connection.execute(
                "UPDATE inventory.reservations SET total_cents = %s WHERE order_id = %s",
                (total, request.order_id),
            )
            return ReservationResult(order_id=request.order_id, state="reserved", total_cents=total)

    def transition(self, order_id: UUID, state: str) -> ReservationResult:
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            row = connection.execute(
                "SELECT lines, state, total_cents FROM inventory.reservations "
                "WHERE order_id = %s FOR UPDATE", (order_id,),
            ).fetchone()
            if not row:
                raise AppError(404, "NOT_FOUND", "Reservation not found.")
            if row[1] != state:
                if row[1] != "reserved":
                    raise AppError(409, "STATE_CONFLICT", "Reservation has already ended.")
                if state == "released":
                    for line in row[0]:
                        connection.execute(
                            "UPDATE inventory.items SET available = available + %s WHERE sku = %s",
                            (line["quantity"], line["sku"]),
                        )
                connection.execute(
                    "UPDATE inventory.reservations SET state = %s WHERE order_id = %s",
                    (state, order_id),
                )
            return ReservationResult(order_id=order_id, state=state, total_cents=row[2])
