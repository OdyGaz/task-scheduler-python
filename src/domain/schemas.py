from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


# ==========================================
# SCHEMAS ΓΙΑ ΤΑ REMINDERS
# ==========================================

class ReminderBase(BaseModel):
    """Βασικά πεδία ενός Reminder"""
    reminder_time: datetime = Field(..., description="Η ημερομηνία και ώρα της υπενθύμισης")


class ReminderCreate(ReminderBase):
    """Σχήμα για τη δημιουργία ενός Reminder"""
    task_id: int = Field(..., description="Το ID της εργασίας στην οποία ανήκει")


class ReminderResponse(ReminderBase):
    """Σχήμα για την επιστροφή δεδομένων Reminder από το API"""
    id: int
    task_id: int
    is_sent: bool
    sent_at: Optional[datetime] = None
    created_at: datetime

    # Ρύθμιση Pydantic v2 για αυτόματη μετατροπή από SQLAlchemy ORM models
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# SCHEMAS ΓΙΑ ΤΑ TASKS
# ==========================================

class TaskBase(BaseModel):
    """Βασικά πεδία ενός Task"""
    title: str = Field(
        ..., 
        min_length=1, 
        max_length=100, 
        description="Ο τίτλος της εργασίας (δεν μπορεί να είναι κενός)"
    )
    description: Optional[str] = Field(
        None, 
        max_length=500, 
        description="Μια προαιρετική περιγραφή για την εργασία"
    )
    due_date: datetime = Field(
        ..., 
        description="Η ημερομηνία και ώρα που πρέπει να παραδοθεί η εργασία"
    )
    status: str = Field(
        "pending", 
        max_length=20, 
        description="Η κατάσταση της εργασίας ('pending' ή 'completed')"
    )


class TaskCreate(TaskBase):
    """
    Σχήμα για τη δημιουργία ενός Task.
    Επιτρέπει στον χρήστη να ορίσει προαιρετικά και μια λίστα από ημερομηνίες/ώρες
    στις οποίες θέλει να λάβει υπενθυμίσεις.
    """
    reminder_times: List[datetime] = Field(
        default_factory=list, 
        description="Λίστα με ημερομηνίες και ώρες για τις υπενθυμίσεις"
    )


class TaskUpdate(BaseModel):
    """
    Σχήμα για την ενημέρωση (update) ενός Task.
    Όλα τα πεδία είναι προαιρετικά, καθώς ο χρήστης μπορεί να αλλάξει μόνο ένα από αυτά.
    """
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    due_date: Optional[datetime] = None
    status: Optional[str] = Field(None, max_length=20)


class TaskResponse(TaskBase):
    """Σχήμα για την επιστροφή δεδομένων Task από το API (περιλαμβάνει και τα reminders του)"""
    id: int
    created_at: datetime
    reminders: List[ReminderResponse] = []

    model_config = ConfigDict(from_attributes=True)