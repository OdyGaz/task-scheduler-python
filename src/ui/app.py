import streamlit as st
import httpx
from datetime import datetime, date, time, timedelta
from typing import List, Dict, Any

# Διεύθυνση του FastAPI Backend
API_URL = "http://127.0.0.1:8000"

# Ρύθμιση της σελίδας
st.set_page_config(
    page_title="Task Planner & Scheduler",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================================
# CUSTOM CSS STYLING (Με βάση την επιλεγμένη χρωματική παλέτα)
# =====================================================================
st.markdown(
    f"""
    <style>
    /* Φόντο Εφαρμογής - Palladian (#EEE9DF) */
    .stApp {{
        background-color: #EEE9DF;
        color: #1B2632;
    }}
    
    /* Header & Sidebar backgrounds - Oatmeal (#C9C1B1) */
    [data-testid="stHeader"] {{
        background-color: #EEE9DF;
    }}
    [data-testid="stSidebar"] {{
        background-color: #C9C1B1;
        color: #1B2632;
    }}
    
    /* Τίτλοι - Abyssal Anchorfish Blue (#1B2632) */
    h1, h2, h3, h4, h5, h6, .stMarkdown p {{
        color: #1B2632 !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }}

    /* Task Cards - Oatmeal (#C9C1B1) με Blue Fantastic (#2C3B4D) border */
    .task-card {{
        background-color: #C9C1B1;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 15px;
        border-left: 6px solid #2C3B4D;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    }}
    
    /* Completed Task Cards - Truffle Trouble (#A35139) border */
    .task-card-completed {{
        background-color: #C9C1B1;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 15px;
        border-left: 6px solid #A35139;
        opacity: 0.75;
    }}

    /* Buttons - Blue Fantastic (#2C3B4D) */
    div.stButton > button {{
        background-color: #2C3B4D !important;
        color: #EEE9DF !important;
        border: none !important;
        border-radius: 5px !important;
        padding: 8px 16px !important;
        font-weight: bold !important;
        transition: all 0.3s ease;
    }}
    
    /* Button Hover - Burning Flame (#FFB162) */
    div.stButton > button:hover {{
        background-color: #FFB162 !important;
        color: #1B2632 !important;
        transform: translateY(-2px);
    }}

    /* Badges */
    .badge-pending {{
        background-color: #FFB162; /* Burning Flame */
        color: #1B2632;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.85em;
    }}
    .badge-completed {{
        background-color: #A35139; /* Truffle Trouble */
        color: #EEE9DF;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.85em;
    }}
    .reminder-tag {{
        background-color: #2C3B4D;
        color: #EEE9DF;
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 0.8em;
        margin-right: 5px;
        display: inline-block;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# =====================================================================
# ΣΥΝΑΡΤΗΣΕΙΣ ΕΠΙΚΟΙΝΩΝΙΑΣ ΜΕ TO API (HTTPX)
# =====================================================================

def fetch_tasks(status_filter: str = None) -> List[Dict[str, Any]]:
    """Ανάκτηση των Tasks από το API"""
    params = {"status_filter": status_filter} if status_filter else {}
    try:
        response = httpx.get(f"{API_URL}/tasks", params=params, timeout=5.0)
        if response.status_code == 200:
            return response.json()
    except httpx.RequestError:
        st.error("🔌 Αδυναμία σύνδεσης με το Backend (FastAPI). Βεβαιωθείτε ότι εκτελείται.")
    return []

def create_task(payload: Dict[str, Any]) -> bool:
    """Δημιουργία νέου Task μέσω του API"""
    try:
        response = httpx.post(f"{API_URL}/tasks", json=payload, timeout=5.0)
        if response.status_code == 201:
            st.success("✅ Η εργασία και οι υπενθυμίσεις δημιουργήθηκαν!")
            return True
        else:
            st.error(f"❌ Σφάλμα: {response.json().get('detail', 'Άγνωστο σφάλμα')}")
    except httpx.RequestError:
        st.error("🔌 Αδυναμία σύνδεσης με το Backend.")
    return False

def update_task_status(task_id: int, new_status: str) -> None:
    """Ενημέρωση κατάστασης (status) ενός Task"""
    try:
        response = httpx.put(f"{API_URL}/tasks/{task_id}", json={"status": new_status}, timeout=5.0)
        if response.status_code == 200:
            st.rerun()
    except httpx.RequestError:
        st.error("🔌 Αδυναμία επικοινωνίας με το Backend.")

def delete_task(task_id: int) -> None:
    """Διαγραφή Task"""
    try:
        response = httpx.delete(f"{API_URL}/tasks/{task_id}", timeout=5.0)
        if response.status_code == 200:
            st.rerun()
    except httpx.RequestError:
        st.error("🔌 Αδυναμία επικοινωνίας με το Backend.")

# =====================================================================
# USER INTERFACE (UI)
# =====================================================================

st.title("📋 Task Planner & Scheduler")
st.write("Οργανώστε τις εργασίες σας και προγραμματίστε αυτόματες υπενθυμίσεις.")

# Διαχωρισμός σε 2 στήλες: Αριστερά η Φόρμα Δημιουργίας, Δεξιά η Λίστα Εργασιών
col_form, col_list = st.columns([1, 2], gap="large")

# ---------------------------------------------------------------------
# ΣΤΗΛΗ 1: ΔΗΜΙΟΥΡΓΙΑ ΕΡΓΑΣΙΑΣ
# ---------------------------------------------------------------------
with col_form:
    st.header("✨ Νέα Εργασία")
    
    with st.form("create_task_form", clear_on_submit=True):
        title = st.text_input("📝 Τίτλος Εργασίας *", placeholder="π.χ. Παράδοση Project")
        description = st.text_area("📖 Περιγραφή (Προαιρετικό)", placeholder="Λεπτομέρειες για την εργασία...")
        
        # Ημερομηνία και ώρα παράδοσης (Due Date)
        col_d, col_t = st.columns(2)
        due_d = col_d.date_input("📅 Ημερομηνία Λήξης", value=date.today() + timedelta(days=1))
        due_t = col_t.time_input("⏰ Ώρα Λήξης", value=time(12, 0))
        
        # Υπολογισμός τελικού due_date
        due_datetime = datetime.combine(due_d, due_t)
        
        # Επιλογή Υπενθυμίσεων με Presets για εύκολο testing!
        st.subheader("🔔 Προγραμματισμός Υπενθυμίσεων")
        presets = st.multiselect(
            "Επιλέξτε πότε θέλετε να ειδοποιηθείτε:",
            options=[
                "10 δευτερόλεπτα από τώρα (Για Δοκιμή)",
                "1 λεπτό πριν την προθεσμία",
                "1 ώρα πριν την προθεσμία",
                "1 ημέρα πριν την προθεσμία"
            ],
            default=[]
        )
        
        submitted = st.form_submit_button("Προσθήκη Εργασίας")
        
        if submitted:
            if not title.strip():
                st.warning("Παρακαλώ συμπληρώστε τον τίτλο της εργασίας.")
            else:
                # Υπολογισμός των reminder datetimes βάσει των presets
                reminder_times: List[str] = []
                now = datetime.now()
                
                for preset in presets:
                    if "10 δευτερόλεπτα" in preset:
                        r_time = now + timedelta(seconds=10)
                    elif "1 λεπτό" in preset:
                        r_time = due_datetime - timedelta(minutes=1)
                    elif "1 ώρα" in preset:
                        r_time = due_datetime - timedelta(hours=1)
                    elif "1 ημέρα" in preset:
                        r_time = due_datetime - timedelta(days=1)
                    
                    # Προσθήκη μόνο αν η υπενθύμιση είναι στο μέλλον και πριν το deadline
                    if r_time > now and r_time < due_datetime:
                        reminder_times.append(r_time.isoformat())
                
                # Payload για το API
                payload = {
                    "title": title,
                    "description": description if description.strip() else None,
                    "due_date": due_datetime.isoformat(),
                    "status": "pending",
                    "reminder_times": reminder_times
                }
                
                if create_task(payload):
                    st.rerun()

# ---------------------------------------------------------------------
# ΣΤΗΛΗ 2: ΛΙΣΤΑ ΕΡΓΑΣΙΩΝ (TASKS)
# ---------------------------------------------------------------------
with col_list:
    st.header("📂 Οι Εργασίες μου")
    
    # Φιλτράρισμα εργασιών
    filter_option = st.radio(
        "Φιλτράρισμα βάσει κατάστασης:",
        ["Όλες", "Εκκρεμείς", "Ολοκληρωμένες"],
        horizontal=True
    )
    
    status_map = {
        "Όλες": None,
        "Εκκρεμείς": "pending",
        "Ολοκληρωμένες": "completed"
    }
    
    tasks = fetch_tasks(status_filter=status_map[filter_option])
    
    if not tasks:
        st.info("Δεν βρέθηκαν εργασίες για το συγκεκριμένο φίλτρο.")
    else:
        for task in tasks:
            is_completed = task["status"] == "completed"
            card_class = "task-card-completed" if is_completed else "task-card"
            
            # Έλεγχος αν ο χρήστης επεξεργάζεται αυτή τη συγκεκριμένη εργασία
            is_editing = st.session_state.get("editing_task_id") == task["id"]
            
            if is_editing:
                # -------------------------------------------------------------
                # ΦΟΡΜΑ ΕΠΕΞΕΡΓΑΣΙΑΣ (EDIT MODE)
                # -------------------------------------------------------------
                st.subheader(f"✏️ Επεξεργασία: {task['title']}")
                with st.form(key=f"edit_form_{task['id']}"):
                    edit_title = st.text_input("📝 Νέος Τίτλος *", value=task["title"])
                    edit_desc = st.text_area("📖 Νέα Περιγραφή", value=task["description"] or "")
                    
                    # Μετατροπή της τρέχουσας due_date σε datetime για προ-συμπλήρωση των inputs
                    current_due = datetime.fromisoformat(task["due_date"])
                    col_ed, col_et = st.columns(2)
                    edit_due_d = col_ed.date_input("📅 Νέα Ημερομηνία", value=current_due.date(), key=f"ed_d_{task['id']}")
                    edit_due_t = col_et.time_input("⏰ Νέα Ώρα", value=current_due.time(), key=f"ed_t_{task['id']}")
                    
                    edit_status = st.selectbox(
                        "Κατάσταση",
                        options=["pending", "completed"],
                        index=0 if task["status"] == "pending" else 1,
                        key=f"ed_status_{task['id']}"
                    )
                    
                    col_save, col_cancel = st.columns(2)
                    
                    # Αποθήκευση αλλαγών
                    if col_save.form_submit_button("💾 Αποθήκευση"):
                        if not edit_title.strip():
                            st.warning("Ο τίτλος δεν μπορεί να είναι κενός.")
                        else:
                            updated_due = datetime.combine(edit_due_d, edit_due_t)
                            edit_payload = {
                                "title": edit_title,
                                "description": edit_desc if edit_desc.strip() else None,
                                "due_date": updated_due.isoformat(),
                                "status": edit_status
                            }
                            try:
                                response = httpx.put(f"{API_URL}/tasks/{task['id']}", json=edit_payload, timeout=5.0)
                                if response.status_code == 200:
                                    st.session_state.editing_task_id = None
                                    st.success("Οι αλλαγές αποθηκεύτηκαν!")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Σφάλμα: {response.json().get('detail', 'Άγνωστο σφάλμα')}")
                            except httpx.RequestError:
                                st.error("🔌 Αδυναμία επικοινωνίας με το Backend.")
                    
                    # Ακύρωση επεξεργασίας
                    if col_cancel.form_submit_button("❌ Ακύρωση"):
                        st.session_state.editing_task_id = None
                        st.rerun()
            else:
                # -------------------------------------------------------------
                # ΚΑΝΟΝΙΚΗ ΠΡΟΒΟΛΗ ΚΑΡΤΑΣ (VIEW MODE)
                # -------------------------------------------------------------
                st.markdown(
                    f"""
                    <div class="{card_class}">
                        <span class="{"badge-completed" if is_completed else "badge-pending"}">
                            {task['status'].upper()}
                        </span>
                        <h3 style="margin: 10px 0 5px 0;">{task['title']}</h3>
                        <p style="margin: 0 0 10px 0; font-size: 0.95em; color: #4A5568;">
                            {task['description'] or "<i>Χωρίς περιγραφή</i>"}
                        </p>
                        <p style="margin: 0 0 10px 0; font-size: 0.9em; font-weight: bold;">
                            📅 Προθεσμία: {datetime.fromisoformat(task['due_date']).strftime('%d/%m/%Y %H:%M')}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Εμφάνιση προγραμματισμένων Reminders
                if task.get("reminders"):
                    st.write("🔔 Προγραμματισμένες Υπενθυμίσεις:")
                    tags_html = ""
                    for r in task["reminders"]:
                        r_time = datetime.fromisoformat(r["reminder_time"]).strftime("%H:%M:%S")
                        status_icon = "✅" if r["is_sent"] else "⏳"
                        tags_html += f'<span class="reminder-tag">{status_icon} {r_time}</span>'
                    st.markdown(tags_html, unsafe_allow_html=True)
                    st.write("")  # whitespace
                
                # Κουμπιά διαχείρισης (Actions)
                col_act1, col_act2, col_act3, _ = st.columns([1.2, 1.2, 1, 1.5])
                
                # Κουμπί Αλλαγής Κατάστασης (Complete / Reopen)
                if is_completed:
                    if col_act1.button("🔄 Επαναφορά", key=f"reopen_{task['id']}"):
                        update_task_status(task["id"], "pending")
                else:
                    if col_act1.button("✔️ Ολοκλήρωση", key=f"complete_{task['id']}"):
                        update_task_status(task["id"], "completed")
                
                # Κουμπί Επεξεργασίας (Edit)
                if col_act2.button("✏️ Επεξεργασία", key=f"edit_btn_{task['id']}"):
                    st.session_state.editing_task_id = task["id"]
                    st.rerun()
                
                # Κουμπί Διαγραφής
                if col_act3.button("🗑️ Διαγραφή", key=f"delete_{task['id']}"):
                    delete_task(task["id"])
                
                st.markdown("---")