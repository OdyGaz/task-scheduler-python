import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from src.infrastructure.database import async_session_maker
from src.infrastructure.repository import ReminderRepository

# Ρύθμιση του logging για να βλέπουμε τη δραστηριότητα του scheduler στο τερματικό
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("scheduler")

# Δημιουργία του AsyncIOScheduler ο οποίος συνεργάζεται άψογα με το async loop της FastAPI
scheduler = AsyncIOScheduler()


async def check_reminders_job() -> None:
    """
    Περιοδική εργασία (job) που ελέγχει τη βάση για υπενθυμίσεις που πρέπει να σταλούν.
    """
    logger.info("Έλεγχος βάσης δεδομένων για εκκρεμείς υπενθυμίσεις...")
    
    # Επειδή ο scheduler τρέχει εκτός του FastAPI HTTP κύκλου, 
    # δημιουργούμε και κλείνουμε χειροκίνητα το δικό μας session με χρήση context manager.
    async with async_session_maker() as session:
        reminder_repo = ReminderRepository(session)
        now = datetime.now()
        
        # Λήψη όλων των υπενθυμίσεων που εκκρεμούν και πρέπει να σταλούν
        pending_reminders = await reminder_repo.get_pending_reminders(now)
        
        if not pending_reminders:
            logger.info("Δεν βρέθηκαν εκκρεμείς υπενθυμίσεις αυτή τη στιγμή.")
            return

        for reminder in pending_reminders:
            # -------------------------------------------------------------
            # ΝΕΟΣ ΚΩΔΙΚΑΣ ΕΜΦΑΝΙΣΗΣ ΕΙΔΟΠΟΙΗΣΗΣ ΣΤΑ WINDOWS
            # -------------------------------------------------------------
            from win11toast import toast
            
            task_title = reminder.task.title
            task_desc = reminder.task.description or "Χωρίς περιγραφή"
            due_str = reminder.task.due_date.strftime("%d/%m/%Y %H:%M")
            
            # Εμφανίζει την εγγενή (native) ειδοποίηση των Windows με ήχο
            toast(
                title=f"🔔 Υπενθύμιση: {task_title}",
                body=f"{task_desc}\n📅 Προθεσμία: {due_str}",
                duration="short" # "short" (5 δευτ.) ή "long" (25 δευτ.)
            )
            # -------------------------------------------------------------
            
            # 2. Ενημέρωση της βάσης ότι η υπενθύμιση στάλθηκε
            await reminder_repo.mark_as_sent(reminder.id)
            logger.info(f"Η υπενθύμιση με ID {reminder.id} για το Task {reminder.task_id} στάλθηκε.")
            


def start_scheduler() -> None:
    """
    Εκκινεί τον Scheduler και προγραμματίζει τις εργασίες.
    """
    # Προσθήκη του job για εκτέλεση κάθε 10 δευτερόλεπτα
    scheduler.add_job(
        check_reminders_job,
        "interval",
        seconds=10,
        id="check_reminders_job_id",
        replace_existing=True
    )
    scheduler.start()
    logger.info("Ο Scheduler εκκινήθηκε επιτυχώς και τρέχει στο παρασκήνιο.")


def stop_scheduler() -> None:
    """
    Τερματίζει με ασφάλεια τον Scheduler.
    """
    scheduler.shutdown()
    logger.info("Ο Scheduler τερματίστηκε.")