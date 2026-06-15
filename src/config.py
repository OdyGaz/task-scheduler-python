from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Ρυθμίσεις της εφαρμογής με χρήση Pydantic v2.
    
    Οι τιμές μπορούν να οριστούν ως προεπιλογές (defaults) ή να διαβαστούν
    αυτόματα από το περιβάλλον (Environment Variables) ή από ένα αρχείο .env.
    """
    # Γενικές ρυθμίσεις της εφαρμογής
    APP_NAME: str = "Task Scheduler with Reminders"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # Σύνδεση με τη βάση δεδομένων.
    # Χρησιμοποιούμε το πρόθεμα sqlite+aiosqlite για ασύγχρονη επικοινωνία.
    # Το αρχείο της βάσης θα δημιουργηθεί τοπικά με το όνομα 'tasks.db'.
    DATABASE_URL: str = "sqlite+aiosqlite:///./tasks.db"

    # Ρυθμίσεις για τη φόρτωση των μεταβλητών
    model_config = SettingsConfigDict(
        env_file=".env",            # Αναζήτηση αρχείου .env στη ρίζα του project
        env_file_encoding="utf-8",  # Κωδικοποίηση χαρακτήρων
        extra="ignore"              # Παράβλεψη επιπλέον μεταβλητών που δεν ορίζονται εδώ
    )


# Δημιουργία ενός μοναδικού instance (singleton) των ρυθμίσεων για χρήση σε όλη την εφαρμογή
settings = Settings()