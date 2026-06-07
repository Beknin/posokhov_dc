import os

from fastapi import FastAPI
from pydantic import BaseModel, Field


app = FastAPI(title="Discount Service")


class DiscountRequest(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)
    promocode: str | None = None


class DiscountResponse(BaseModel):
    discount_percent: float
    reason: str


DISCOUNT_RULES: dict[str, float] = {
    "SUPERCHEAP": 10.0,
    "RASPRODAJA2026": 20.0,
    "BLACKFRIDAY": 30.0,
}

BULK_DISCOUNT_THRESHOLD: int = int(
    os.getenv("BULK_DISCOUNT_THRESHOLD", "100"),
)
BULK_DISCOUNT_PERCENT: float = float(
    os.getenv("BULK_DISCOUNT_PERCENT", "5.0"),
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "discount-service"}


@app.post("/discounts/calculate", response_model=DiscountResponse)
def calculate_discount(request: DiscountRequest) -> DiscountResponse:
    if request.promocode:
        discount = DISCOUNT_RULES.get(request.promocode.upper())

        if discount is not None:
            return DiscountResponse(
                discount_percent=discount,
                reason=f"Promocode '{request.promocode}' applied",
            )
        else:
            return DiscountResponse(
                discount_percent=0.0,
                reason=f"Promocode '{request.promocode}' is invalid",
            )

    if request.quantity >= BULK_DISCOUNT_THRESHOLD:
        return DiscountResponse(
            discount_percent=BULK_DISCOUNT_PERCENT,
            reason=f"Bulk discount for {request.quantity} items",
        )

    return DiscountResponse(
        discount_percent=0.0,
        reason="No discount applied",
    )