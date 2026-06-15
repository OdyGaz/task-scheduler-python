from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database import engine, Base, get_db_session
from src.scheduler import start_scheduler, stop_scheduler
from src.services.task_service import TaskService
from src.domain.schemas import TaskCreate, TaskUpdate, TaskResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Διαχειρίζεται τον κύκλο ζωής (Lifespan) της FastAPI εφαρμογής.
    Αντικαθιστά τα παλαιότερα on_event("startup") και on_event("shutdown").
    """
    # ---- ΦΑΣΗ STARTUP ----
    # 1. Δημιουργία των πινάκων στη SQLite βάση δεδομένων (αν δεν υπάρχουν)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 2. Εκκίνηση του background scheduler για τις υπενθυμίσεις
    start_scheduler()
    
    yield  # Εδώ η εφαρμογή ξεκινάει να δέχεται requests
    
    # ---- ΦΑΣΗ SHUTDOWN ----
    # 3. Τερματισμός του scheduler κατά το κλείσιμο του server
    stop_scheduler()


# Αρχικοποίηση της FastAPI με τον ορισμό του Lifespan
app = FastAPI(
    title="Task Scheduler API",
    description="Ένα ασύγχρονο API για διαχείριση εργασιών και υπενθυμίσεων",
    version="0.1.0",
    lifespan=lifespan
)


# =====================================================================
# ENDPOINTS (ROUTES)
# =====================================================================

@app.post(
    "/tasks", 
    response_model=TaskResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Δημιουργία νέας εργασίας"
)
async def create_task(
    task_in: TaskCreate, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    Δημιουργεί μια εργασία και τις σχετικές υπενθυμίσεις της.
    """
    service = TaskService(db)
    try:
        return await service.create_task(task_in)
    except ValueError as e:
        # Μετατροπή του σφάλματος επιχειρηματικής λογικής σε HTTP 400 Bad Request
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@app.get(
    "/tasks", 
    response_model=List[TaskResponse],
    summary="Προβολή όλων των εργασιών"
)
async def read_tasks(
    status_filter: Optional[str] = None, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    Επιστρέφει όλες τις εργασίες με προαιρετικό φιλτράρισμα βάσει κατάστασης (status).
    """
    service = TaskService(db)
    return await service.get_all_tasks(status=status_filter)


@app.get(
    "/tasks/{task_id}", 
    response_model=TaskResponse,
    summary="Προβολή εργασίας βάσει ID"
)
async def read_task(
    task_id: int, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    Αναζητά και επιστρέφει μια συγκεκριμένη εργασία βάσει του ID της.
    """
    service = TaskService(db)
    try:
        return await service.get_task_by_id(task_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@app.put(
    "/tasks/{task_id}", 
    response_model=TaskResponse,
    summary="Ενημέρωση εργασίας"
)
async def update_task(
    task_id: int, 
    task_in: TaskUpdate, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    Ενημερώνει τα στοιχεία μιας εργασίας (π.χ. τίτλο, κατάσταση, due date).
    """
    service = TaskService(db)
    try:
        return await service.update_task(task_id, task_in)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@app.delete(
    "/tasks/{task_id}", 
    summary="Διαγραφή εργασίας"
)
async def delete_task(
    task_id: int, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    Διαγράφει μια εργασία και όλα τα reminders της βάσει του ID της.
    """
    service = TaskService(db)
    try:
        await service.delete_task(task_id)
        return {"detail": "Η εργασία διαγράφηκε επιτυχώς."}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))