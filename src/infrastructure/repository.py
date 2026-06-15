from datetime import datetime
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models import Task, Reminder
from src.domain.schemas import TaskCreate, TaskUpdate


class TaskRepository:
    """
    Διαχειρίζεται όλες τις λειτουργίες CRUD για τον πίνακα 'tasks' στη βάση δεδομένων.
    """
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, task_in: TaskCreate) -> Task:
        """
        Δημιουργεί μια νέα εργασία και τις σχετικές υπενθυμίσεις της.
        """
        # 1. Δημιουργία του αντικειμένου Task
        db_task = Task(
            title=task_in.title,
            description=task_in.description,
            due_date=task_in.due_date,
            status=task_in.status
        )
        self.session.add(db_task)
        
        # Χρησιμοποιούμε flush() για να "αναγκάσουμε" τη SQLite να παράξει 
        # το αυτόματο ID του Task, χωρίς όμως να κάνουμε ακόμα commit στη βάση.
        await self.session.flush()

        # 2. Αν ο χρήστης όρισε ώρες υπενθύμισης, τις δημιουργούμε συνδέοντάς τις με το Task ID
        if task_in.reminder_times:
            for r_time in task_in.reminder_times:
                db_reminder = Reminder(
                    task_id=db_task.id,
                    reminder_time=r_time
                )
                self.session.add(db_reminder)

        # 3. Οριστικοποίηση των αλλαγών στη βάση δεδομένων
        await self.session.commit()
        await self.session.refresh(db_task)
        return db_task

    async def get_by_id(self, task_id: int) -> Optional[Task]:
        """
        Αναζητά μια εργασία με βάση το ID της.
        """
        stmt = select(Task).where(Task.id == task_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, status: Optional[str] = None) -> List[Task]:
        """
        Επιστρέφει όλες τις εργασίες ταξινομημένες κατά ημερομηνία παράδοσης (due date).
        Προαιρετικά, μπορεί να φιλτράρει με βάση την κατάσταση (status).
        """
        stmt = select(Task).order_by(Task.due_date.asc())
        if status:
            stmt = stmt.where(Task.status == status)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def update(self, task_id: int, task_in: TaskUpdate) -> Optional[Task]:
        """
        Ενημερώνει τα στοιχεία μιας εργασίας.
        """
        db_task = await self.get_by_id(task_id)
        if not db_task:
            return None

        # model_dump(exclude_unset=True) επιστρέφει μόνο τα πεδία που έστειλε ο χρήστης
        update_data = task_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_task, key, value)

        await self.session.commit()
        await self.session.refresh(db_task)
        return db_task

    async def delete(self, task_id: int) -> bool:
        """
        Διαγράφει μια εργασία.
        """
        db_task = await self.get_by_id(task_id)
        if not db_task:
            return False
        
        await self.session.delete(db_task)
        await self.session.commit()
        return True


class ReminderRepository:
    """
    Διαχειρίζεται όλες τις λειτουργίες για τον πίνακα 'reminders' στη βάση δεδομένων.
    """
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_pending_reminders(self, current_time: datetime) -> List[Reminder]:
        """
        Αναζητά και επιστρέφει όλες τις υπενθυμίσεις που εκκρεμούν (is_sent=False)
        και η ώρα τους είναι μικρότερη ή ίση με την τρέχουσα ώρα.
        
        Χρησιμοποιούμε selectinload(Reminder.task) για να φορτώσουμε προληπτικά
        τα στοιχεία του Task, ώστε ο scheduler να μπορεί να εμφανίσει τον τίτλο της εργασίας.
        """
        stmt = (
            select(Reminder)
            .where(Reminder.is_sent == False, Reminder.reminder_time <= current_time)
            .options(selectinload(Reminder.task))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def mark_as_sent(self, reminder_id: int) -> None:
        """
        Μαρκάρει μια υπενθύμιση ως επιτυχώς απεσταλμένη.
        """
        stmt = select(Reminder).where(Reminder.id == reminder_id)
        result = await self.session.execute(stmt)
        db_reminder = result.scalar_one_or_none()
        if db_reminder:
            db_reminder.is_sent = True
            db_reminder.sent_at = datetime.now()
            await self.session.commit()