from datetime import datetime, timedelta

from app.database import SessionLocal
from app.models import Asset, Portfolio, Price, Transaction, TransactionType


def run() -> None:
    db = SessionLocal()
    try:
        if db.query(Portfolio).count() > 0:
            print("Seed data already exists. Skipping.")
            return

        portfolio = Portfolio(name="Core Portfolio", description="Long-term holdings")
        db.add(portfolio)

        aapl = Asset(symbol="AAPL", name="Apple Inc.")
        vti = Asset(symbol="VTI", name="Vanguard Total Stock Market ETF")
        db.add_all([aapl, vti])
        db.flush()

        transactions = [
            Transaction(
                portfolio_id=portfolio.id,
                asset_id=aapl.id,
                type=TransactionType.BUY,
                quantity=10,
                price=180,
                fee=1,
                occurred_at=datetime.utcnow() - timedelta(days=30),
            ),
            Transaction(
                portfolio_id=portfolio.id,
                asset_id=vti.id,
                type=TransactionType.BUY,
                quantity=5,
                price=250,
                fee=1,
                occurred_at=datetime.utcnow() - timedelta(days=20),
            ),
            Transaction(
                portfolio_id=portfolio.id,
                asset_id=aapl.id,
                type=TransactionType.DIVIDEND,
                amount=12.5,
                occurred_at=datetime.utcnow() - timedelta(days=10),
            ),
            Transaction(
                portfolio_id=portfolio.id,
                type=TransactionType.FEE,
                amount=2,
                occurred_at=datetime.utcnow() - timedelta(days=5),
            ),
        ]
        db.add_all(transactions)

        db.add_all(
            [
                Price(asset_id=aapl.id, value=192.15),
                Price(asset_id=vti.id, value=265.40),
            ]
        )

        db.commit()
        print("Seed completed.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
