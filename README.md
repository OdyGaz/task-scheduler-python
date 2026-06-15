# 📋 Task Scheduler with Windows Toast Reminders

Ένας σύγχρονος, ασύγχρονος χρονοπρογραμματιστής εργασιών (Task Scheduler) με εγγενείς (native) ειδοποιήσεις συστήματος στα Windows 10/11 και διαδραστικό Web UI.

Το project έχει αναπτυχθεί με βάση τις αρχές της **Καθαρής Αρχιτεκτονικής (Clean/Layered Architecture)** και των αρχών **SOLID** στην Python.

---

## 🛠️ Τεχνολογικό Stack

*   **Backend Framework:** [FastAPI](https://fastapi.tiangolo.com/) (Πλήρως ασύγχρονο API)
*   **Database & ORM:** [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (Async engine με SQLite & WAL Mode)
*   **Validation:** [Pydantic v2](https://docs.pydantic.dev/) (Αυστηρός έλεγχος τύπων και δεδομένων)
*   **Task Scheduling:** [APScheduler](https://apscheduler.readthedocs.io/) (Background worker για περιοδικό έλεγχο)
*   **Windows Notifications:** [win11toast](https://github.com/Yairm210/win11toast) (Εγγενή popup banners των Windows με ήχο)
*   **Frontend UI:** [Streamlit](https://streamlit.io/) (Διαδραστικό dashboard)
*   **Dependency Management:** [Poetry](https://python-poetry.org/) (Διαχείριση πακέτων και εικονικών περιβαλλόντων)

---

## 📐 Αρχιτεκτονική & Δομή Φακέλων

Η εφαρμογή ακολουθεί τη standard δομή `src/` layout για καθαρά imports και διαχωρισμό ευθυνών (Separation of Concerns):

*   `src/domain/`: Περιλαμβάνει τα Pydantic Schemas για το validation των δεδομένων.
*   `src/infrastructure/`: Διαχειρίζεται τη βάση δεδομένων (Models, Database connection) και το Repository Pattern για CRUD λειτουργίες.
*   `src/services/`: Περιέχει την επιχειρηματική λογική (Business Logic) της εφαρμογής (π.χ. έλεγχος έγκυρων ημερομηνιών).
*   `src/scheduler.py`: Ο background worker που εκτελεί τις υπενθυμίσεις.
*   `src/ui/`: Το frontend της εφαρμογής (Streamlit) σχεδιασμένο με custom χρωματική παλέτα.

---

## 🚀 Οδηγίες Εγκατάστασης & Χρήσης

### Προαπαιτούμενα
*   Python 3.11 ή νεότερη
*   Poetry (εγκατεστημένο στον υπολογιστή σας)

### 1. Κλωνοποίηση και Εγκατάσταση
Ανοίξτε το τερματικό σας και εκτελέστε:

```bash
# Εγκατάσταση των εξαρτήσεων μέσω Poetry
poetry install

# Ενεργοποίηση του εικονικού περιβάλλοντος
poetry shell