from typing import AsyncGenerator
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

from src.config import settings

# 1. Δημιουργία του Async Engine (Μηχανή Σύνδεσης)
# Το echo=False εμποδίζει την εκτύπωση όλων των SQL ερωτημάτων στο τερματικό.
# Αν θέλετε να κάνετε debugging, μπορείτε να το αλλάξετε σε True.
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True
)

# 2. Ρύθμιση της SQLite για αποφυγή κλειδωμάτων (WAL Mode)
# Επειδή η SQLite από προεπιλογή κλειδώνει εύκολα όταν γίνονται ταυτόχρονες εγγραφές
# (π.χ. από τον scheduler και το API), ενεργοποιούμε το Write-Ahead Logging (WAL).
@event.listens_for(engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()

# 3. Δημιουργία του Session Factory (Εργοστάσιο Συνεδριών)
# Παράγει AsyncSession αντικείμενα για την εκτέλεση ερωτημάτων.
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Αποτρέπει το αυτόματο άδειασμα των αντικειμένων μετά το commit
)

# 4. Βασική Κλάση (Base Class) για τα Μοντέλα
# Όλα τα μοντέλα της βάσης (π.χ. Task) θα κληρονομούν από αυτή την κλάση.
class Base(DeclarativeBase):
    pass

# 5. Dependency για το FastAPI
# Αυτή η συνάρτηση δημιουργεί ένα session, το προσφέρει στο API μας και το
# κλείνει αυτόματα μόλις ολοκληρωθεί το HTTP αίτημα (request).
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Παρέχει ένα ασύγχρονο session βάσης δεδομένων (Database Session).
    Χρησιμοποιείται ως Dependency Injection στο FastAPI.
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()