from typing import Annotated, Any, Literal
from uuid import UUID, uuid4

import httpx
import psycopg
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError, model_validator

Sku = Annotated[str, Field(min_length=1, max_length=64)]
Quantity = Annotated[int, Field(ge=1, le=1000)]
PaymentMethod = Literal["approved", "declined"]


class Line(BaseModel):
    sku: Sku
    quantity: Quantity


class OrderInput(BaseModel):
    lines: Annotated[list[Line], Field(min_length=1, max_length=50)]
    payment_method: PaymentMethod = "approved"

    @model_validator(mode="after")
    def unique_skus(self) -> "OrderInput":
        if len({line.sku for line in self.lines}) != len(self.lines):
            raise ValueError("Duplicate SKUs are not allowed")
        return self


class ReservationInput(BaseModel):
    order_id: UUID
    lines: Annotated[list[Line], Field(min_length=1, max_length=50)]

    @model_validator(mode="after")
    def unique_skus(self) -> "ReservationInput":
        if len({line.sku for line in self.lines}) != len(self.lines):
            raise ValueError("Duplicate SKUs are not allowed")
        return self


class ReservationResult(BaseModel):
    order_id: UUID
    state: Literal["reserved", "committed", "released"]
    total_cents: Annotated[int, Field(ge=0)]


class PaymentInput(BaseModel):
    order_id: UUID
    amount_cents: Annotated[int, Field(ge=0)]
    currency: Literal["USD"] = "USD"
    method: PaymentMethod


class PaymentResult(BaseModel):
    order_id: UUID
    state: Literal["approved", "declined"]


class OrderResult(BaseModel):
    order_id: UUID
    state: Literal["completed", "insufficient_inventory", "payment_declined", "pending"]
    total_cents: int | None = None


class AppError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        self.status, self.code, self.message = status, code, message


def configure_app(app: FastAPI) -> None:
    @app.exception_handler(psycopg.Error)
    async def database_error(request: Request, exc: psycopg.Error) -> JSONResponse:
        return await app_error(request, AppError(503, "DATABASE_UNAVAILABLE", "Database is unavailable."))

    @app.middleware("http")
    async def request_id(request: Request, call_next: Any) -> Any:
        try:
            identifier = str(UUID(request.headers.get("X-Request-ID", "")))
        except ValueError:
            identifier = str(uuid4())
        request.state.request_id = identifier
        response = await call_next(request)
        response.headers["X-Request-ID"] = identifier
        return response

    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            {"error": {"code": exc.code, "message": exc.message,
                       "request_id": request.state.request_id}},
            status_code=exc.status,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return await app_error(request, AppError(422, "VALIDATION_ERROR", "Invalid request."))


def call_service(
    client: httpx.Client, method: str, path: str, request_id: str,
    payload: dict[str, Any] | None = None,
    extra_headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    try:
        response = client.request(method, path, json=payload,
                                  headers={"X-Request-ID": request_id, **(extra_headers or {})})
    except httpx.RequestError as exc:
        raise AppError(503, "SERVICE_UNAVAILABLE", "A required service is unavailable.") from exc
    if response.is_error:
        try:
            code = response.json()["error"]["code"]
        except (ValueError, KeyError, TypeError):
            code = ""
        if response.status_code in (404, 409) and code in {
            "INSUFFICIENT_INVENTORY", "IDEMPOTENCY_CONFLICT", "NOT_FOUND", "STATE_CONFLICT"
        }:
            raise AppError(response.status_code, code, "The requested operation cannot be completed.")
        raise AppError(503, "SERVICE_UNAVAILABLE", "A required service is unavailable.")
    try:
        return response.json()
    except ValueError as exc:
        raise AppError(503, "SERVICE_UNAVAILABLE", "A required service is unavailable.") from exc


def service_ready(client: httpx.Client) -> bool:
    try:
        return client.get("/health/ready").is_success
    except httpx.RequestError:
        return False


def validate_response(model, data):
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        raise AppError(503, "SERVICE_UNAVAILABLE", "A required service is unavailable.") from exc
