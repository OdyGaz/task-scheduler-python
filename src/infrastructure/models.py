from datetime import datetime
from typing import List, Optional
from sqlalchemy import ForeignKey, String, DateTime, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database import Base


class Task(Base):
    """
    Μοντέλο για τον πίνακα 'tasks' στη βάση δεδομένων.
    Αναπαριστά μια εργασία που έχει ορίσει ο χρήστης.
    """
    __tablename__ = "tasks"

    # Πρωτεύον κλειδί με αυτόματη αύξηση
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # Τίτλος της εργασίας (μέγιστο 100 χαρακτήρες)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Περιγραφή της εργασίας (προαιρετική, μέγιστο 500 χαρακτήρες)
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # Ημερομηνία και ώρα που πρέπει να ολοκληρωθεί (deadline)
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    # Κατάσταση της εργασίας (π.χ. 'pending' ή 'completed')
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    
    # Ημερομηνία δημιουργίας της εγγραφής (παίρνει αυτόματα την ώρα του συστήματος)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    # Σχέση One-to-Many με τον πίνακα Reminders.
    # Το lazy="selectin" είναι απαραίτητο στην ασύγχρονη SQLAlchemy για να φορτώνει 
    # τις σχέσεις σωστά χωρίς σφάλματα "Missing Greenlet".
    # Το cascade="all, delete-orphan" διαγράφει τα reminders αν διαγραφεί το Task.
    reminders: Mapped[List["Reminder"]] = relationship(
        "Reminder",
        back_populates="task",
        cascade="all, delete-orphan",
        lazy="selectin"
    )


class Reminder(Base):
    """
    Μοντέλο για τον πίνακα 'reminders' στη βάση δεδομένων.
    Αναπαριστά μια προγραμματισμένη ειδοποίηση/υπενθύμιση για μια εργασία.
    """
    __tablename__ = "reminders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # Ξένο κλειδί (Foreign Key) που συνδέει το reminder με ένα task
    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    # Ημερομηνία και ώρα που πρέπει να σταλεί η υπενθύμιση
    reminder_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    # Κατάσταση αποστολής (False = εκκρεμεί, True = στάλθηκε)
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Ημερομηνία/ώρα που όντως στάλθηκε η υπενθύμιση (προαιρετικό)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    # Αντίστροφη σχέση (Many-to-One) προς το Task
    task: Mapped["Task"] = relationship("Task", back_populates="reminders")