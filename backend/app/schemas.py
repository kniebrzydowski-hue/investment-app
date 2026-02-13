from datetime import datetime

from pydantic import BaseModel, Field

from .models import TransactionType


class PortfolioCreate(BaseModel):
    name: str
    description: str | None = None


class PortfolioOut(PortfolioCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AssetCreate(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=20)
    name: str


class AssetOut(AssetCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TransactionCreate(BaseModel):
    portfolio_id: int
    asset_id: int | None = None
    type: TransactionType
    quantity: float | None = None
    price: float | None = None
    amount: float | None = None
    fee: float = 0
    occurred_at: datetime | None = None
    note: str | None = None


class TransactionOut(TransactionCreate):
    id: int
    occurred_at: datetime

    class Config:
        from_attributes = True


class PositionOut(BaseModel):
    asset_id: int
    symbol: str
    name: str
    quantity: float
    avg_cost: float
    last_price: float | None
    market_value: float | None
    unrealized_pnl: float | None
