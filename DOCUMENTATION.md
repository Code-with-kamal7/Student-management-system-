# 📖 Class Management System - Complete Documentation

## Table of Contents
1. [Installation](#installation)
2. [Getting Started](#getting-started)
3. [Admin Guide](#admin-guide)
4. [Student Guide](#student-guide)
5. [API Reference](#api-reference)
6. [Database Schema](#database-schema)
7. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Steps

```bash
# 1. Create project directory
mkdir class_management_system
cd class_management_system

# 2. Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run application
streamlit run app.py
```

---

## Getting Started

### Default Admin Account
```
Username: admin
Password: admin123
```

### First-Time Setup
1. Run `streamlit run app.py`
2. Login with admin credentials
3. Navigate to Students → Add Student
4. Create your first student account
5. Have student login with their credentials

---

## Admin Guide

### Dashboard Overview

The admin dashboard shows:
- **Total Students**: Number of enrolled students
- **Attendance Records**: Total attendance entries
- **Marks Records**: Total marks entries
- **Pending Submissions**: Outstanding assignments
- **Average Attendance**: Class-wide attendance percentage

### Managing Students

#### Add a Student
```
Path: Students → Add Student
Required Fields:
  - Username (login username)
  - Password (minimum 6 characters)
  - Full Name
Optional Fields:
  - Email
  - Phone
```

Example:
```
Username: john_doe
Password: SecurePass123
Name: John Doe
Email: john@school.edu
Phone: 9876543210
```

#### Edit Student
```
Path: Students → View Students
1. Select student from dropdown
2. Modify fields (Name, Email, Phone)
3. Click "Update Student"
```

#### Delete Student
```
Path: Students → View Students
1. Select student from dropdown
2. Click "Delete Student"
⚠️ This removes all associated data (attendance, marks, submissions)
```

### Marking Attendance

#### Single Student
```
Path: Attendance
1. Select Student
2. Select Date
3. Choose Status (Present/Absent)
4. Click "Mark Attendance"
```

#### View Attendance Summary
```
Path: Attendance → Attendance Summary
Shows:
  - Student Name
  - Total Days
  - Present Days
  - Attendance Percentage
```

**Formula:** `Attendance % = (Present Days / Total Days) × 100`

### Recording Marks

#### Add Marks
```
Path: Marks → Add Marks
1. Select Student
2. Enter Subject Name
3. Enter Marks Obtained
4. Enter Total Marks (default: 100)
5. Click "Add Marks"
```

Example:
```
Student: John Doe
Subject: Mathematics
Marks: 85
Total Marks: 100
```

#### View Marks Summary
```
Path: Marks → View Marks → All Marks Records
Shows per student:
  - Number of subjects
  - Average marks
  - Highest marks
  - Lowest marks
```

### Managing Assignments

#### Create Assignment
```
Path: Assignments → Add Assignment
1. Enter Assignment Title
2. Enter Subject
3. Enter Description (optional)
4. Select Deadline
5. Click "Add Assignment"
```

Example:
```
Title: Chapter 5 Exercise
Subject: Mathematics
Description: Complete all problems 1-20
Deadline: 2024-12-31
```

**Note:** Submissions are auto-created for all students

#### Track Submissions
Visible in admin dashboard:
- **Pending Submissions**: Count of not-submitted assignments
- **Submission Status**: Per-student tracking

#### Delete Assignment
```
Path: Assignments → View Assignments
Click "Delete" button next to assignment
⚠️ This removes all submission records
```

### Analytics & Insights

#### Low Attendance Alert
```
Path: Analytics → Low Attendance
Customizable threshold (default: 75%)
Shows:
  - Student Name
  - Present Days
  - Total Days
  - Attendance Percentage
```

#### Weak Performers
```
Path: Analytics → Weak Students
Customizable mark threshold (default: 50)
Shows:
  - Student Name
  - Subject
  - Marks Scored
  - Average Marks
```

#### Top Performers
```
Path: Analytics → Top Performers
Customizable limit (1-20, default: 5)
Shows:
  - Student Name
  - Average Marks
  - Total Subjects
```

---

## Student Guide

### Login
```
1. Enter username (created by admin)
2. Enter password (set by admin)
3. Click "Login"
```

### Student Dashboard
Shows personal quick stats:
- **Attendance %**: Calculated from all records
- **Average Marks**: Mean of all marks
- **Pending Assignments**: Count of not-submitted assignments

Also shows:
- Recent 5 marks
- Upcoming assignments

### Attendance View
```
Path: Attendance
Shows:
  - Attendance Percentage
  - All attendance records (date and status)
  - Warning if below 75%
```

### Marks View
```
Path: Marks
Shows:
  - Average Marks
  - Highest Mark
  - Lowest Mark
  - All marks by subject
  - Performance chart (bar graph)
```

### Assignments
```
Path: Assignments

Tabs:
  1. All Assignments
     - All assignments with deadlines
     - Status: Present/Not Submitted
  
  2. Pending Assignments
     - Only not-submitted assignments
     - Option to mark as submitted
  
  3. Submitted Assignments
     - Completed assignments
     - Shows submission date
```

#### Submitting an Assignment
```
1. Navigate to Assignments → Pending
2. Click "Mark as Submitted"
3. Submission date auto-recorded
```

---

## API Reference

### Authentication Functions

#### `authenticate_user(username, password)`
Authenticates user and returns user info
```python
user = authenticate_user('john_doe', 'password123')
# Returns: {'id': 1, 'username': 'john_doe', 'role': 'Student'}
# Returns: None if authentication fails
```

#### `hash_password(password)`
Hashes password using SHA-256
```python
hashed = hash_password('mypassword')
```

#### `verify_password(stored_hash, provided_password)`
Verifies password against hash
```python
is_valid = verify_password(stored_hash, 'mypassword')
# Returns: True/False
```

### Student Management

#### `add_student(username, password, name, email, phone)`
Adds new student to system
```python
success, message = add_student(
    username='jane_doe',
    password='SecurePass123',
    name='Jane Doe',
    email='jane@school.edu',
    phone='9876543210'
)
```

#### `get_all_students()`
Retrieves all students as DataFrame
```python
df = get_all_students()
# Columns: id, name, email, phone, username, enrollment_date
```

#### `update_student(student_id, name, email, phone)`
Updates student information
```python
success, message = update_student(1, 'John Updated', 'john@new.edu', '1234567890')
```

#### `delete_student(student_id)`
Deletes student and all associated data
```python
success, message = delete_student(1)
```

### Attendance Functions

#### `mark_attendance(student_id, date, status)`
Marks attendance for a student
```python
success, message = mark_attendance(1, '2024-12-15', 'Present')
# Status: 'Present' or 'Absent'
```

#### `get_student_attendance(student_id)`
Gets attendance records for a student
```python
df = get_student_attendance(1)
# Columns: date, status
```

#### `calculate_attendance_percentage(student_id)`
Calculates attendance percentage
```python
percentage = calculate_attendance_percentage(1)
# Returns: 85.5
```

#### `get_attendance_for_all_students()`
Gets attendance summary for all students
```python
df = get_attendance_for_all_students()
# Columns: id, name, total_days, present_days, attendance_percentage
```

### Marks Functions

#### `add_marks(student_id, subject, marks, total_marks=100)`
Records marks for a student
```python
success, message = add_marks(1, 'Mathematics', 85, 100)
```

#### `get_student_marks(student_id)`
Gets marks for a student
```python
df = get_student_marks(1)
# Columns: id, subject, marks, total_marks, date_entered
```

#### `get_marks_for_all_students()`
Gets marks summary for all students
```python
df = get_marks_for_all_students()
# Columns: id, name, total_subjects, average_marks, highest_marks, lowest_marks
```

#### `delete_mark(mark_id)`
Deletes a mark record
```python
success, message = delete_mark(5)
```

### Assignment Functions

#### `add_assignment(title, description, deadline, subject)`
Creates new assignment
```python
success, message = add_assignment(
    title='Chapter 5 Exercise',
    description='Complete problems 1-20',
    deadline='2024-12-31',
    subject='Mathematics'
)
```

#### `get_all_assignments()`
Retrieves all assignments
```python
df = get_all_assignments()
# Columns: id, title, description, deadline, subject, created_at
```

#### `get_student_assignments(student_id)`
Gets assignments with submission status for student
```python
df = get_student_assignments(1)
# Columns: id, title, description, deadline, subject, status, submission_date
```

#### `update_submission_status(student_id, assignment_id, status)`
Updates submission status
```python
success, message = update_submission_status(1, 5, 'Submitted')
# Status: 'Not Submitted' or 'Submitted'
```

#### `delete_assignment(assignment_id)`
Deletes assignment and all submissions
```python
success, message = delete_assignment(5)
```

### Analytics Functions

#### `get_low_attendance_students(threshold=75)`
Gets students below attendance threshold
```python
df = get_low_attendance_students(75)
# Columns: id, name, total_days, present_days, attendance_percentage
```

#### `get_top_performers(limit=5)`
Gets top performing students
```python
df = get_top_performers(5)
# Columns: id, name, total_subjects, average_marks
```

#### `detect_weak_students(mark_threshold=50)`
Detects students scoring below threshold
```python
df = detect_weak_students(50)
# Columns: id, name, subject, marks, avg_marks
```

#### `get_dashboard_stats()`
Gets overall dashboard statistics
```python
stats = get_dashboard_stats()
# Returns: {
#     'total_students': 30,
#     'total_attendance_records': 600,
#     'total_marks_records': 150,
#     'pending_submissions': 45,
#     'avg_attendance': 87.5
# }
```

---

## Database Schema

### users
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,          -- 'Admin' or 'Student'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### students
```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    user_id INTEGER UNIQUE,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);
```

### attendance
```sql
CREATE TABLE attendance (
    id INTEGER PRIMARY KEY,
    student_id INTEGER,
    date TEXT NOT NULL,
    status TEXT NOT NULL,        -- 'Present' or 'Absent'
    FOREIGN KEY(student_id) REFERENCES students(id),
    UNIQUE(student_id, date)
);
```

### marks
```sql
CREATE TABLE marks (
    id INTEGER PRIMARY KEY,
    student_id INTEGER,
    subject TEXT NOT NULL,
    marks REAL NOT NULL,
    total_marks REAL DEFAULT 100,
    date_entered TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(student_id) REFERENCES students(id)
);
```

### assignments
```sql
CREATE TABLE assignments (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    deadline TEXT NOT NULL,
    subject TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### submissions
```sql
CREATE TABLE submissions (
    id INTEGER PRIMARY KEY,
    student_id INTEGER,
    assignment_id INTEGER,
    submission_date TEXT,
    status TEXT DEFAULT 'Not Submitted',
    FOREIGN KEY(student_id) REFERENCES students(id),
    FOREIGN KEY(assignment_id) REFERENCES assignments(id),
    UNIQUE(student_id, assignment_id)
);
```

---

## Troubleshooting

### Common Issues

#### 1. Module Not Found Error
```bash
Error: ModuleNotFoundError: No module named 'streamlit'
Solution: pip install -r requirements.txt
```

#### 2. Port Already in Use
```bash
Error: Port 8501 is already in use
Solution: streamlit run app.py --server.port 8502
```

#### 3. Database Lock
```bash
Error: database is locked
Solution: 
- Close all instances of the app
- Wait 30 seconds
- Restart the application
```

#### 4. Cannot Login
```bash
Verify:
- Username spelled correctly
- Password is exact (case-sensitive for characters)
- User role matches expected interface
- Account exists in database
```

#### 5. Blank Dashboard
```bash
Solution:
- Ensure database is initialized (run once)
- Check that students exist
- Verify attendance records exist for percentages
```

### Debug Mode

Enable verbose logging:
```bash
streamlit run app.py --logger.level=debug
```

Check database integrity:
```bash
# Use SQLite CLI
sqlite3 class_management.db
.tables
.schema
```

---

## Performance Optimization

### Database Indexing
For large datasets, consider adding indexes:
```sql
CREATE INDEX idx_student_id ON attendance(student_id);
CREATE INDEX idx_date ON attendance(date);
CREATE INDEX idx_marks_student ON marks(student_id);
```

### Query Optimization
- Attendance percentage recalculated on-demand
- Use pagination for large datasets
- Cache dashboard stats

---

## Security Best Practices

1. **Change Default Password**
   - Immediately change admin password
   - Use strong passwords (min 12 chars, mixed case, numbers)

2. **Regular Backups**
   ```bash
   # Backup database weekly
   cp class_management.db class_management.db.backup
   ```

3. **Access Control**
   - Only admins can modify data
   - Students are read-only (except submissions)
   - Session-based authentication

4. **Password Security**
   - SHA-256 hashing
   - No plaintext storage
   - Unique per user

---

## Deployment

### Local Network
```bash
streamlit run app.py --server.headless true --server.address 0.0.0.0
```

### Using ngrok (cloud exposure)
```bash
# Install ngrok
pip install pyngrok

# Expose with ngrok
ngrok http 8501
```

### Docker Deployment
Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

---

## FAQ

**Q: Can I reset the database?**
A: Delete `class_management.db` and restart the app. New database will be created.

**Q: How do I export data?**
A: Use Streamlit's download functionality on data tables, or export directly from SQLite.

**Q: Can multiple users login simultaneously?**
A: Yes, each browser session maintains independent session state.

**Q: What if I forget the admin password?**
A: Delete database and restart to reset to default credentials.

**Q: How is attendance calculated?**
A: `(Present Days / Total Days) × 100`, updated automatically.

---

## Support & Updates

For issues, questions, or feature requests, refer to:
1. This documentation
2. README.md for general information
3. QUICKSTART.md for immediate setup

---

**Last Updated:** December 2024  
**Version:** 1.0  
**Maintained By:** Development Team
