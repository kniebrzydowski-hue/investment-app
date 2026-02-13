import csv
from collections import defaultdict
from datetime import datetime
from io import StringIO

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from .database import get_db
from .models import Asset, Portfolio, Price, Transaction, TransactionType
from .schemas import (
    AssetCreate,
    AssetOut,
    PortfolioCreate,
    PortfolioOut,
    PositionOut,
    TransactionCreate,
    TransactionOut,
)

app = FastAPI(title="Investment Tracker MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/portfolios", response_model=PortfolioOut)
def create_portfolio(payload: PortfolioCreate, db: Session = Depends(get_db)):
    portfolio = Portfolio(name=payload.name, description=payload.description)
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    return portfolio


@app.get("/portfolios", response_model=list[PortfolioOut])
def list_portfolios(db: Session = Depends(get_db)):
    return db.query(Portfolio).order_by(Portfolio.id).all()


@app.post("/assets", response_model=AssetOut)
def create_asset(payload: AssetCreate, db: Session = Depends(get_db)):
    existing = db.query(Asset).filter(Asset.symbol == payload.symbol.upper()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Asset symbol already exists")

    asset = Asset(symbol=payload.symbol.upper(), name=payload.name)
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@app.get("/assets", response_model=list[AssetOut])
def list_assets(db: Session = Depends(get_db)):
    return db.query(Asset).order_by(Asset.symbol).all()


@app.post("/transactions", response_model=TransactionOut)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    portfolio = db.get(Portfolio, payload.portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    if payload.type in {TransactionType.BUY, TransactionType.SELL, TransactionType.DIVIDEND}:
        if payload.asset_id is None:
            raise HTTPException(status_code=400, detail="asset_id is required for BUY/SELL/DIVIDEND")
        if not db.get(Asset, payload.asset_id):
            raise HTTPException(status_code=404, detail="Asset not found")

    if payload.type in {TransactionType.BUY, TransactionType.SELL} and (
        payload.quantity is None or payload.price is None
    ):
        raise HTTPException(status_code=400, detail="quantity and price are required for BUY/SELL")

    occurred_at = payload.occurred_at or datetime.utcnow()

    transaction = Transaction(
        portfolio_id=payload.portfolio_id,
        asset_id=payload.asset_id,
        type=payload.type,
        quantity=payload.quantity,
        price=payload.price,
        amount=payload.amount,
        fee=payload.fee,
        occurred_at=occurred_at,
        note=payload.note,
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


@app.get("/transactions", response_model=list[TransactionOut])
def list_transactions(
    portfolio_id: int | None = Query(default=None), db: Session = Depends(get_db)
):
    query = db.query(Transaction).order_by(desc(Transaction.occurred_at), desc(Transaction.id))
    if portfolio_id is not None:
        query = query.filter(Transaction.portfolio_id == portfolio_id)
    return query.all()


def _latest_prices(db: Session) -> dict[int, float]:
    prices = db.query(Price).order_by(Price.asset_id, desc(Price.priced_at)).all()
    latest: dict[int, float] = {}
    for item in prices:
        if item.asset_id not in latest:
            latest[item.asset_id] = float(item.value)
    return latest


@app.get("/portfolios/{portfolio_id}/positions", response_model=list[PositionOut])
def get_positions(portfolio_id: int, db: Session = Depends(get_db)):
    portfolio = db.get(Portfolio, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    txs = (
        db.query(Transaction)
        .options(joinedload(Transaction.asset))
        .filter(Transaction.portfolio_id == portfolio_id)
        .order_by(Transaction.occurred_at, Transaction.id)
        .all()
    )

    lots = defaultdict(lambda: {"qty": 0.0, "cost": 0.0, "asset": None})

    for tx in txs:
        if tx.asset is None:
            continue
        row = lots[tx.asset_id]
        row["asset"] = tx.asset

        if tx.type == TransactionType.BUY:
            qty = tx.quantity or 0
            cost = qty * (tx.price or 0) + (tx.fee or 0)
            row["qty"] += qty
            row["cost"] += cost
        elif tx.type == TransactionType.SELL:
            qty = tx.quantity or 0
            if row["qty"] <= 0:
                continue
            avg_cost = row["cost"] / row["qty"] if row["qty"] else 0
            reduction = avg_cost * qty
            row["qty"] -= qty
            row["cost"] -= reduction
            if row["qty"] < 0:
                row["qty"] = 0
                row["cost"] = 0

    latest_prices = _latest_prices(db)

    results = []
    for asset_id, row in lots.items():
        qty = row["qty"]
        if qty <= 0:
            continue
        avg_cost = row["cost"] / qty if qty else 0
        last_price = latest_prices.get(asset_id)
        market_value = qty * last_price if last_price is not None else None
        invested = qty * avg_cost
        pnl = market_value - invested if market_value is not None else None
        results.append(
            PositionOut(
                asset_id=asset_id,
                symbol=row["asset"].symbol,
                name=row["asset"].name,
                quantity=round(qty, 6),
                avg_cost=round(avg_cost, 6),
                last_price=round(last_price, 6) if last_price is not None else None,
                market_value=round(market_value, 2) if market_value is not None else None,
                unrealized_pnl=round(pnl, 2) if pnl is not None else None,
            )
        )

    return sorted(results, key=lambda x: x.symbol)


@app.get("/portfolios/{portfolio_id}/export.csv")
def export_portfolio_csv(portfolio_id: int, db: Session = Depends(get_db)):
    portfolio = db.get(Portfolio, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    txs = (
        db.query(Transaction)
        .options(joinedload(Transaction.asset))
        .filter(Transaction.portfolio_id == portfolio_id)
        .order_by(Transaction.occurred_at, Transaction.id)
        .all()
    )

    stream = StringIO()
    writer = csv.writer(stream)
    writer.writerow(
        ["id", "portfolio", "asset_symbol", "type", "quantity", "price", "amount", "fee", "occurred_at", "note"]
    )

    for tx in txs:
        writer.writerow(
            [
                tx.id,
                portfolio.name,
                tx.asset.symbol if tx.asset else "",
                tx.type.value,
                tx.quantity or "",
                tx.price or "",
                tx.amount or "",
                tx.fee,
                tx.occurred_at.isoformat(),
                tx.note or "",
            ]
        )

    stream.seek(0)
    filename = f"portfolio_{portfolio_id}_transactions.csv"
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(iter([stream.read()]), media_type="text/csv", headers=headers)
