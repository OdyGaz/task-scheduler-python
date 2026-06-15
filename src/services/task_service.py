from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.repository import TaskRepository
from src.infrastructure.models import Task
from src.domain.schemas import TaskCreate, TaskUpdate


class TaskService:
    """
    Υπηρεσία που διαχειρίζεται την επιχειρηματική λογική για τα Tasks και τα Reminders.
    Λειτουργεί ως ενδιάμεσος μεταξύ των API Controllers και των Repositories.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.task_repo = TaskRepository(session)

    async def create_task(self, task_in: TaskCreate) -> Task:
        """
        Ελέγχει τους επιχειρηματικούς κανόνες και δημιουργεί ένα Task.
        Αν κάποιος κανόνας παραβιαστεί, εγείρει ένα ValueError.
        """
        now = datetime.now()

        # Κανόνας 1: Το due_date πρέπει να είναι στο μέλλον
        if task_in.due_date < now:
            raise ValueError("Η ημερομηνία παράδοσης (due date) δεν μπορεί να είναι στο παρελθόν.")

        # Κανόνας 2 & 3: Έλεγχος εγκυρότητας των υπενθυμίσεων
        for r_time in task_in.reminder_times:
            if r_time < now:
                raise ValueError("Η ημερομηνία της υπενθύμισης δεν μπορεί να είναι στο παρελθόν.")
            if r_time > task_in.due_date:
                raise ValueError(
                    f"Η υπενθύμιση ({r_time.strftime('%Y-%m-%d %H:%M')}) "
                    f"δεν μπορεί να είναι μετά την ημερομηνία παράδοσης "
                    f"({task_in.due_date.strftime('%Y-%m-%d %H:%M')})."
                )

        # Αν όλοι οι έλεγχοι περάσουν, καλούμε το repository για αποθήκευση
        return await self.task_repo.create(task_in)

    async def get_all_tasks(self, status: Optional[str] = None) -> List[Task]:
        """
        Επιστρέφει όλες τις εργασίες.
        """
        return await self.task_repo.get_all(status)

    async def get_task_by_id(self, task_id: int) -> Task:
        """
        Επιστρέφει μια εργασία βάσει του ID της, ή εγείρει ValueError αν δεν βρεθεί.
        """
        db_task = await self.task_repo.get_by_id(task_id)
        if not db_task:
            raise ValueError(f"Η εργασία με ID {task_id} δεν βρέθηκε.")
        return db_task

    async def update_task(self, task_id: int, task_in: TaskUpdate) -> Task:
        """
        Ελέγχει τους κανόνες και ενημερώνει μια υπάρχουσα εργασία.
        """
        # Έλεγχος αν η εργασία υπάρχει
        db_task = await self.task_repo.get_by_id(task_id)
        if not db_task:
            raise ValueError(f"Η εργασία με ID {task_id} δεν βρέθηκε.")

        now = datetime.now()

        # Αν ο χρήστης ενημερώνει την ημερομηνία παράδοσης, ελέγχουμε αν είναι έγκυρη
        if task_in.due_date and task_in.due_date < now:
            raise ValueError("Η νέα ημερομηνία παράδοσης δεν μπορεί να είναι στο παρελθόν.")

        return await self.task_repo.update(task_id, task_in)

    async def delete_task(self, task_id: int) -> bool:
        """
        Διαγράφει μια εργασία. Εγείρει ValueError αν η εργασία δεν υπάρχει.
        """
        db_task = await self.task_repo.get_by_id(task_id)
        if not db_task:
            raise ValueError(f"Η εργασία με ID {task_id} δεν βρέθηκε.")
        return await self.task_repo.delete(task_id)