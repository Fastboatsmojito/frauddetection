"""Seed script to populate database with sample fraud detection data."""

import asyncio
import random
from datetime import datetime, timedelta
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal, init_db
from app.models import (
    Client, 
    Transaction, 
    TransactionType, 
    FraudAlert, 
    RiskLevel, 
    AlertStatus
)


# Sample data
FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", 
               "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas"]
COUNTRIES = ["United States", "United Kingdom", "Canada", "Germany", "France", "Australia", 
             "Japan", "Brazil", "India", "Singapore", "Netherlands", "Switzerland"]
CITIES = {
    "United States": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"],
    "United Kingdom": ["London", "Manchester", "Birmingham", "Leeds", "Glasgow"],
    "Canada": ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa"],
    "Germany": ["Berlin", "Munich", "Frankfurt", "Hamburg", "Cologne"],
    "France": ["Paris", "Lyon", "Marseille", "Toulouse", "Nice"],
    "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"],
    "Japan": ["Tokyo", "Osaka", "Yokohama", "Nagoya", "Sapporo"],
    "Brazil": ["São Paulo", "Rio de Janeiro", "Brasília", "Salvador", "Fortaleza"],
    "India": ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata"],
    "Singapore": ["Singapore"],
    "Netherlands": ["Amsterdam", "Rotterdam", "The Hague", "Utrecht", "Eindhoven"],
    "Switzerland": ["Zurich", "Geneva", "Basel", "Bern", "Lausanne"],
}
MERCHANTS = [
    ("Amazon", "retail"),
    ("Walmart", "retail"),
    ("Apple Store", "electronics"),
    ("Best Buy", "electronics"),
    ("Shell Gas", "fuel"),
    ("Uber", "transportation"),
    ("Netflix", "entertainment"),
    ("Spotify", "entertainment"),
    ("Hotel Marriott", "travel"),
    ("Delta Airlines", "travel"),
    ("Crypto Exchange", "crypto"),
    ("Online Casino", "gambling"),
    ("Western Union", "money_transfer"),
    ("PayPal Transfer", "money_transfer"),
    ("Restaurant XYZ", "food"),
    ("Starbucks", "food"),
]


async def create_clients(db: AsyncSession, count: int = 50) -> list:
    """Create sample clients."""
    clients = []
    
    for i in range(count):
        country = random.choice(COUNTRIES)
        city = random.choice(CITIES[country])
        
        client = Client(
            client_id=f"CLT-{uuid.uuid4().hex[:8].upper()}",
            first_name=random.choice(FIRST_NAMES),
            last_name=random.choice(LAST_NAMES),
            email=f"user{i+1}@example.com",
            phone=f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
            address=f"{random.randint(100, 9999)} Main Street",
            city=city,
            country=country,
            postal_code=f"{random.randint(10000, 99999)}",
            account_type=random.choice(["individual", "business"]),
            account_status="active",
            risk_score=random.uniform(0, 0.5),
            risk_category=random.choice(["low", "medium"]),
            kyc_verified=random.choice([0, 1]),
            kyc_date=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
            registration_date=datetime.utcnow() - timedelta(days=random.randint(100, 730)),
            last_activity=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
        )
        
        db.add(client)
        clients.append(client)
    
    await db.commit()
    
    # Refresh to get IDs
    for client in clients:
        await db.refresh(client)
    
    print(f"✅ Created {len(clients)} clients")
    return clients


async def create_transactions(db: AsyncSession, clients: list, count: int = 500) -> list:
    """Create sample transactions."""
    transactions = []
    
    for i in range(count):
        client = random.choice(clients)
        country = client.country or random.choice(COUNTRIES)
        city = random.choice(CITIES.get(country, ["Unknown"]))
        merchant, category = random.choice(MERCHANTS)
        
        # Generate transaction with some suspicious patterns
        is_suspicious = random.random() < 0.15  # 15% chance of suspicious
        
        if is_suspicious:
            # Create suspicious transaction patterns
            amount = random.choice([
                random.uniform(10000, 50000),  # High amount
                random.uniform(9900, 10100),  # Just under limit
            ])
            # Possibly different country
            if random.random() < 0.5:
                country = random.choice([c for c in COUNTRIES if c != client.country])
                city = random.choice(CITIES.get(country, ["Unknown"]))
        else:
            amount = random.uniform(10, 5000)
        
        tx_date = datetime.utcnow() - timedelta(
            days=random.randint(0, 90),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        
        transaction = Transaction(
            transaction_id=f"TX-{tx_date.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8].upper()}",
            type=random.choice(list(TransactionType)),
            amount=round(amount, 2),
            currency=random.choice(["USD", "EUR", "GBP", "USD", "USD"]),  # Weighted to USD
            client_id=client.id,
            sender_account=f"****{random.randint(1000, 9999)}",
            receiver_account=f"****{random.randint(1000, 9999)}",
            ip_address=f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
            device_id=f"DEV-{uuid.uuid4().hex[:12].upper()}",
            location_country=country,
            location_city=city,
            merchant_name=merchant,
            merchant_category=category,
            description=f"Transaction at {merchant}",
            risk_score=random.uniform(0.5, 1.0) if is_suspicious else random.uniform(0, 0.4),
            is_flagged=1 if is_suspicious and random.random() < 0.7 else 0,
            transaction_date=tx_date,
        )
        
        db.add(transaction)
        transactions.append(transaction)
    
    await db.commit()
    
    for tx in transactions:
        await db.refresh(tx)
    
    print(f"✅ Created {len(transactions)} transactions")
    return transactions


async def create_fraud_alerts(db: AsyncSession, transactions: list) -> list:
    """Create fraud alerts for flagged transactions."""
    alerts = []
    
    flagged = [tx for tx in transactions if tx.is_flagged]
    
    for tx in flagged:
        risk_level = RiskLevel.CRITICAL if tx.risk_score >= 0.8 else \
                     RiskLevel.HIGH if tx.risk_score >= 0.6 else \
                     RiskLevel.MEDIUM
        
        status = random.choice([
            AlertStatus.PENDING, 
            AlertStatus.PENDING,
            AlertStatus.INVESTIGATING,
            AlertStatus.CONFIRMED_FRAUD,
            AlertStatus.FALSE_POSITIVE,
            AlertStatus.RESOLVED,
        ])
        
        detected_at = tx.transaction_date + timedelta(minutes=random.randint(1, 30))
        
        alert = FraudAlert(
            alert_id=f"ALT-{detected_at.strftime('%Y%m%d%H%M%S')}-{tx.id}",
            transaction_id=tx.id,
            risk_level=risk_level,
            risk_score=tx.risk_score,
            status=status,
            detection_method=random.choice(["Rule-based Analysis", "ML Model", "Behavioral Analysis"]),
            detection_rules='[{"rule": "high_amount", "triggered": true}, {"rule": "unusual_location", "triggered": true}]',
            assigned_analyst=f"analyst-{random.randint(1, 5):03d}" if status != AlertStatus.PENDING else None,
            detected_at=detected_at,
            resolved_at=detected_at + timedelta(hours=random.randint(1, 48)) if status in [AlertStatus.CONFIRMED_FRAUD, AlertStatus.FALSE_POSITIVE, AlertStatus.RESOLVED] else None,
        )
        
        db.add(alert)
        alerts.append(alert)
    
    await db.commit()
    
    print(f"✅ Created {len(alerts)} fraud alerts")
    return alerts


async def update_client_stats(db: AsyncSession, clients: list, transactions: list):
    """Update client statistics based on transactions."""
    from sqlalchemy import select, func
    from app.models import Transaction
    
    for client in clients:
        result = await db.execute(
            select(
                func.count(Transaction.id),
                func.sum(Transaction.amount),
                func.sum(Transaction.is_flagged),
            ).where(Transaction.client_id == client.id)
        )
        stats = result.fetchone()
        
        client.total_transactions = stats[0] or 0
        client.total_amount = float(stats[1] or 0)
        client.flagged_transactions = stats[2] or 0
        
        # Update risk based on flagged transactions
        if client.flagged_transactions > 3:
            client.risk_category = "high"
            client.risk_score = min(0.9, client.risk_score + 0.3)
        elif client.flagged_transactions > 1:
            client.risk_category = "medium"
            client.risk_score = min(0.7, client.risk_score + 0.2)
    
    await db.commit()
    print("✅ Updated client statistics")


async def main():
    """Main seed function."""
    print("🌱 Seeding database with sample data...")
    
    await init_db()
    
    async with AsyncSessionLocal() as db:
        # Create sample data
        clients = await create_clients(db, count=50)
        transactions = await create_transactions(db, clients, count=500)
        alerts = await create_fraud_alerts(db, transactions)
        await update_client_stats(db, clients, transactions)
    
    print("\n✨ Database seeded successfully!")
    print(f"   - {len(clients)} clients")
    print(f"   - {len(transactions)} transactions")
    print(f"   - {len(alerts)} fraud alerts")


if __name__ == "__main__":
    asyncio.run(main())

