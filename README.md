# GenTech Portal

## Project structure

```text
GenTech.edu/
├── app.py                 # Flask app, SQLAlchemy models, authentication, imports, and routes
├── seed.py                # Creates demo users, badges, and sample grades
├── requirements.txt
├── static/
│   └── logo-placeholder.svg # Replace this with the final GenTech logo
└── templates/
    ├── login.html         # Shared login screen
    ├── dashboard.html     # Student gradebook and trophy case
    └── admin.html         # Bulk upload and manual administration tools
```

## Setup and run

```powershell
python -m pip install -r requirements.txt
python seed.py
python app.py
```

Open `http://127.0.0.1:5000`. The reset seed script recreates the database and prints the administrator credentials:

- Admin 1: `ADMIN-001` / `Admin123!`
- Admin 2: `ADMIN-002` / `Instructor123!`

Set a strong `SECRET_KEY` and replace the demo passwords before deploying. You can also set `DATABASE_URL` to point to another SQLite database.

For local PostgreSQL development, set the variables in your shell using the values in `.env.example`. Never commit `.env` or paste a real database URL into source files. For Render, add `SECRET_KEY`, `DATABASE_URL`, and `COOKIE_SECURE=1` in the service's Environment settings.

Bulk files must contain these columns:

```text
student_id, assessment_name, assessment_type, score, max_score, session_date
```

`assessment_type` accepts `quiz`, `exam`, or `assignment`. `session_date` must be the Monday session date in `YYYY-MM-DD` format. Each assessment title should be unique across the course (for example, `Week 1 Quiz`, `Week 2 Quiz`). Existing assessment/student grade pairs are updated, and exam scores of at least 90% or quiz scores of 100% automatically unlock their badges.

### Monday session-date migration

Student-of-the-Week/Month rankings use an assessment's session date. Before reloading the updated application against an existing SQLite database:

```bash
python backup_db.py
python migrate_session_dates.py
```

The migration safely adds a nullable `session_date` column to the existing `assessment` table and can be run more than once. Existing assessments remain undated and are preserved; new grade records require a Monday date. Old records can be given dates by editing/re-importing their grades.

### Student account status migration

Before deploying account deactivation controls to an existing SQLite database, back it up and add the active-status column:

```bash
python backup_db.py
python migrate_student_active.py
```

The migration can be run more than once and keeps existing accounts active. Admins can deactivate/reactivate student accounts from their profiles; deactivation blocks sign-in without removing grades or badges. The admin Students directory shows active accounts by default and can be filtered to deactivated or all students so admins can still restore access. Re-importing a roster does not reactivate a deactivated account. Permanent deletion requires typing the student's exact ID and removes the account, grades, badges, and recognition selections.

The student dashboard displays the highest average percentage for the current Monday-to-Sunday week and current calendar month. Students need at least one dated grade in that period. If the top average is tied, an administrator selects one of the tied students in **Admin dashboard > Recognition**. The selection is stored by period, and the app creates the required table automatically when it starts.

To add students after the initial seed, log in as `ADMIN-001`, open the admin dashboard, and use **Import data > Student roster**. The roster file must contain:

```text
student_id,name,email,password
```

For regular class grade entry, use **Batch grade entry** in the admin dashboard. Set the assessment name, type, maximum score, and Monday session date to load all active students in one score table. Existing scores are prefilled; entered scores create or update grades, and blank inputs leave records unchanged. Valid rows are saved even when another row has an invalid score; invalid rows are reported so they can be corrected and resubmitted. A database backup is created before any grades are saved.

### Session attendance

Admins can open **Attendance** from the admin dashboard, create a named session with its date, and record each active student's status as present, absent, late, or excused. Multiple named sessions can be recorded on the same date, and saved attendance can be corrected by reopening that session. Students see their own attendance history on their dashboard; they cannot view other students' records. Attendance tables are created automatically when the app starts, so no migration is required for an existing database.

The seed script **deletes all existing tables and data** before recreating the administrator accounts and 20 badges. It does not create students or grades, so the roster import is the source of student accounts. Back up `grades.db` before running it.

Students can change their password from the dashboard by entering their current password and a new password of at least 8 characters. The new password must be confirmed and must differ from the current password.

Admins can reset a student's password from **Reset student password** in the admin header. Passwords are stored as one-way hashes, so admins cannot view existing passwords. Resets require a new password of at least 8 characters and create a database backup before saving; communicate the new password privately and encourage the student to change it after signing in.

Admins can open a student profile from the **Student profiles** list. The profile shows account details, grade and badge summaries, dated assessments, and badge award dates. Admins can update a student's name/email, correct or delete that student's grades, and award/remove manually granted badges. Each edit creates a backup first. Automatic badges are recalculated after grade corrections and are removed only when the student no longer qualifies through any grade; manual badges are unchanged.

Admins can manage shared links from **Course resources** in the admin header. Add a title, optional short description, resource type (video, PDF, or other link), HTTPS URL, group, and display order. Existing resources are collapsed into summary rows; expand one to edit. Edits save automatically after a short pause without reloading the page, with visible save/error status. Each saved change creates a database backup. YouTube, Google Drive, and other HTTPS sites are supported. Students open **Course resources** from their dashboard; resources are grouped by name and can be filtered by group and type or searched by title, description, or group. Lower display-order numbers appear first within each group. Links open in a new tab, and deactivated accounts cannot sign in to access the page.

For an existing deployment that already has a `course_resource` table, back up the database and run this one-time, repeatable migration before reloading the updated app:

```bash
python backup_db.py
python migrate_course_resource_organization.py
```

Existing resources are assigned to the **General** group with display order `0`. A fresh database creates the complete table automatically.

## Live project improvement roadmap

Use this checklist when planning future updates to the live GenTech Portal. Complete backups before making production changes, and test changes with a separate development database first.

### Phase 1: Protect the live system

- [ ] Configure a daily scheduled SQLite backup task on the production host.
- [x] Create a backup before every grade or student import.
- [ ] Copy backups periodically to storage outside the application account.
- [ ] Test restoring a backup.
- [ ] Replace all default admin passwords with strong private passwords.
- [x] Add CSRF protection to all state-changing forms.
- [x] Configure HTTP-only and SameSite session cookies; set `COOKIE_SECURE=1` in production.
- [ ] Add session expiration and logout-from-all-devices support.
- [ ] Add login rate limiting and temporary account lockout.
- [ ] Require students to change temporary passwords on first login.
- [x] Add an admin password-reset workflow for students.

### Phase 2: Improve administration

- [x] Add student profiles with grades, badges, account summaries, and scoped editing.
- [x] Add student search and filtering in the admin **Students** tab.
- [x] Allow admins to edit student names and email addresses.
- [x] Add admin controls to deactivate/reactivate student accounts or permanently delete them with confirmation.
- [x] Add student password reset support.
- [x] Filter student grades by student, assessment type, and date.
- [x] Filter the admin Recorded grades log immediately by assessment name and type.
- [x] Export student grades as CSV without sensitive account fields.
- [x] Add an assessment once and enter or update scores for all active students in a batch.
- [x] Manage shared course-resource links from the admin dashboard.
- [x] Organize course resources into groups with admin-controlled display order.
- [x] Allow admins to edit and delete incorrect grades.
- [ ] Record who changed a grade and when.
- [ ] Add CSV/Excel preview before committing an import.
- [ ] Show row-level import validation errors.
- [x] Create an automatic backup before each import and manual grade/badge/password change.
- [ ] Add admin badge creation and editing.
- [ ] Add configurable automatic badge thresholds.
- [ ] Add badge-award history.

### Phase 3: Improve the student experience

- [x] Show Student of the Week and Student of the Month using Monday session dates, with admin tie resolution.
- [x] Add grade filters by assessment category on the student dashboard.
- [ ] Show averages for quizzes, exams, and assignments separately.
- [ ] Add grade trends over time.
- [ ] Show points needed for the next badge or milestone.
- [ ] Add recent activity.
- [x] Add an admin student profile page.
- [x] Let signed-in students browse course resources and open linked videos, PDFs, and websites.
- [x] Let students search and filter course resources by group and type.
- [x] Record attendance for named sessions and show each student their own attendance history.
- [ ] Add instructor comments per assessment.
- [ ] Add private teacher-student questions or messages.
- [ ] Improve keyboard navigation and screen-reader labels.
- [ ] Verify color contrast and mobile layouts.

### Phase 4: Improve privacy

- [ ] Store only data required for the educational purpose.
- [x] Ensure student dashboards show only the signed-in student's grades and badges.
- [ ] Ensure student data never appears in public URLs or unauthenticated pages.
- [ ] Add an audit log for logins, imports, grade changes, badge awards, and password actions.
- [ ] Define retention periods for inactive accounts, grades, audit logs, and backups.
- [ ] Add a privacy notice explaining collection, access, use, and retention.
- [ ] Keep all secrets in PythonAnywhere environment variables.
- [ ] Never commit `.env`, databases, backups, or real student CSV files.
- [ ] Rotate credentials if they are ever shared or exposed.

### Phase 5: Technical maintenance

- [ ] Add Flask-Migrate/Alembic database migrations.
- [ ] Keep development and production databases separate.
- [ ] Add automated tests for authentication and authorization.
- [ ] Add tests for CSV validation and imports.
- [ ] Add tests for password changes and badge rules.
- [ ] Add tests confirming students cannot access admin data.
- [ ] Monitor the `/health` endpoint.
- [ ] Update dependencies regularly and test updates locally.
- [ ] Review PythonAnywhere logs after every deployment.

## Safe update workflow

Follow this process for every future production update:

```text
1. Back up the production database.
2. Make the change locally.
3. Test using a separate development database.
4. Review the code and affected screens.
5. Commit and push the change to GitHub.
6. Pull the update on PythonAnywhere.
7. Install any dependency changes.
8. Run migrations, if applicable.
9. Reload the PythonAnywhere web application.
10. Test login, student access, admin access, and /health.
11. Confirm the live application is working.
```

### CSRF protection

All state-changing browser forms now include Flask-WTF CSRF tokens, including login, logout, password operations, imports, grade changes, badge changes, and recognition selection. Requests with missing or invalid tokens receive HTTP 400 and must be retried after reloading the form.

After pulling this update into PythonAnywhere, activate the web app's virtual environment and install the updated dependencies:

```bash
pip install -r requirements.txt
```

Then reload the web app. No database migration is needed for CSRF protection.

### Critical warning

The current `seed.py` script is destructive. It drops all existing tables and data before recreating the database. Never run it against production after real student data has been imported unless a full reset is explicitly intended and a verified backup exists.

### Backup commands

Create a timestamped backup manually from the project directory:

```bash
python backup_db.py
```

The script stores up to 14 backups in `backups/`, and removes older copies automatically. The `backups/` directory is excluded from GitHub by `.gitignore`.

The application also creates a backup before student imports, grade imports, manual grade changes, badge awards, and password changes. If a backup cannot be created, the requested change is not saved.

The application creates backups automatically before supported changes; this does not create a daily backup by itself. For PythonAnywhere, create a scheduled task that runs once per day:

```bash
cd /home/YOUR_USERNAME/YOUR_REPOSITORY && /home/YOUR_USERNAME/YOUR_REPOSITORY/.venv/bin/python backup_db.py
```

Download copies periodically from the PythonAnywhere Files tab or copy them to storage outside the application account. A local backup folder alone does not protect against account or disk loss.

For production CSRF/session security, set a long random `SECRET_KEY` and set `COOKIE_SECURE=1` in the PythonAnywhere environment before reloading the web app. `COOKIE_SECURE=1` requires HTTPS, which PythonAnywhere provides for configured web apps.

## Recommended implementation order

1. Pre-change database backups (implemented; configure daily scheduled backups separately)
2. ~~CSRF protection~~ (implemented)
3. First-login password changes
4. Import preview and validation
5. Audit logging
6. Badge management UI
7. Student feedback and comments
8. Database migrations

## Render + PostgreSQL deployment

The application supports PostgreSQL through `DATABASE_URL`. In Render, configure:

```text
Build command: pip install -r requirements.txt
Start command: gunicorn app:app --bind 0.0.0.0:$PORT
```

Set these Render environment variables:

```text
SECRET_KEY=<long-random-production-secret>
DATABASE_URL=<PostgreSQL internal database URL>
COOKIE_SECURE=1
```

The `/health` endpoint verifies that the application is running and can reach the configured database. Run `python seed.py` once against the production `DATABASE_URL` to create the administrator and default badges; do not commit the database or real credentials to GitHub.
