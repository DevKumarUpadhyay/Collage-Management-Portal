# Aligarh College of Engineering & Technology — Academic Portal

A Streamlit-based college management portal for **Aligarh College of Engineering & Technology (ACET)** with Student, Faculty/Teacher, and Admin dashboards, SQLite storage, PBKDF2-SHA256 hashed passwords, persistent sessions, marks/grades, attendance, and CSV/Excel exports.

## Run on Windows (VS Code / PowerShell)

1. Extract this ZIP folder.
2. Open the extracted `school-management-system-main` folder in VS Code or PowerShell.
3. Install dependencies (if not already installed):

   ```powershell
   py -m pip install -r requirements.txt
   ```

4. Start the portal:

   ```powershell
   py -m streamlit run app.py
   ```

5. Open **http://localhost:8501** in your browser.
6. On first launch (if no database exists yet), create your Admin username and password.

## Features

- **Admin Portal:** Overview analytics, Student admission & filtering, Faculty registration approvals, Branches/Batches & Subjects setup, Academic Records filter & metrics, Attendance overview, CSV/Excel exports, and Activity Log.
- **Faculty / Teacher Portal:** Overview feed, Student Directory, Marks & Grade entry with live grade preview, Single & Bulk Attendance marking, and Official Profile Card.
- **Student Portal (View-Only):** Academic dashboard with subject chart, attendance progress bar, downloadable results CSV, attendance ledger, and Official Profile Card.
- **Auto-Save & Form Reset:** Credentials and sessions persist in `school_management.db`, and registration/creation forms clear automatically after successful submission.

## Data & Backup

- `school_management.db` stores all portal data (admins, students, faculty, branches, subjects, marks, attendance, activity, sessions).
- Back up `school_management.db` regularly and do not share it publicly.

## Grade Scale

A+ (90+), A (80–89.99), B (70–79.99), C (60–69.99), D (50–59.99), E (33–49.99), F (below 33).
