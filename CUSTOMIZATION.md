# ⚙️ Class Management System - Configuration & Customization Guide

## Overview
This guide shows how to customize and configure the Class Management System to match your specific needs.

---

## 🔧 Configuration Options

### Admin Password Change

**In app.py, modify the default admin credentials:**

Find this section in `init_database()`:
```python
# Add default admin if not exists
c.execute("SELECT * FROM users WHERE username = 'admin'")
if not c.fetchone():
    admin_password = hash_password('admin123')
    c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
             ('admin', admin_password, 'Admin'))
```

Change `'admin123'` to your desired password before first run:
```python
admin_password = hash_password('YourNewPassword123!')
```

### Streamlit Page Configuration

Customize page title and icon in `main()`:
```python
st.set_page_config(
    page_title="Your School Name - Class Management",
    page_icon="🏫",  # Change icon
    layout="wide",
    initial_sidebar_state="expanded"
)
```

**Available icons:** 📚, 🏫, 🎓, 👨‍🎓, etc.

---

## 🎨 UI Customization

### Change Application Title
In `show_login_page()`:
```python
st.markdown("## 🏫 Your School Name - Class Management System")
```

### Customize Colors & Styling
Modify the CSS in `main()`:
```python
st.markdown("""
<style>
.metric-card {
    background-color: #f0f2f6;      # Change background
    padding: 1.5rem;
    border-radius: 0.5rem;
    border-left: 4px solid #1f77b4;  # Change border color
}
...
</style>
""", unsafe_allow_html=True)
```

**Color suggestions:**
- Primary: `#1f3864` (Dark Blue)
- Success: `#28a745` (Green)
- Warning: `#ffc107` (Yellow)
- Error: `#dc3545` (Red)

### Custom Logo
Add your school logo at the top of `show_login_page()`:
```python
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.image("your_logo.png", width=150)
    st.markdown("### Your School Name")
```

---

## 📊 Attendance Configuration

### Change Attendance Threshold
Default is 75%. To change it:

In analytics page:
```python
threshold = st.slider("Attendance Threshold (%)", 0, 100, 80)  # Changed from 75
```

In admin dashboard alert:
```python
low_attendance = get_low_attendance_students(80)  # Change from 75
```

### Create Attendance Report
Add this function:
```python
def generate_attendance_report(month=None):
    """Generate monthly attendance report"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT s.name, COUNT(a.id) as total, 
               SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        WHERE strftime('%Y-%m', a.date) = ?
        GROUP BY s.name
    """
    df = pd.read_sql_query(query, conn, params=(month,))
    conn.close()
    return df
```

---

## 📝 Marks Configuration

### Change Total Marks Default
In `show_admin_marks_page()`:
```python
total_marks = st.number_input("Total Marks", min_value=1.0, value=50.0, step=0.5)  # Changed from 100
```

### Add Grade System
```python
def calculate_grade(marks, total=100):
    """Convert marks to letter grade"""
    percentage = (marks / total) * 100
    if percentage >= 90:
        return 'A'
    elif percentage >= 80:
        return 'B'
    elif percentage >= 70:
        return 'C'
    elif percentage >= 60:
        return 'D'
    else:
        return 'F'
```

Use in marks display:
```python
student_marks['grade'] = student_marks.apply(
    lambda row: calculate_grade(row['marks'], row['total_marks']),
    axis=1
)
```

### Performance Levels
```python
def get_performance_level(average):
    """Categorize student performance"""
    if average >= 90:
        return "Excellent 🌟"
    elif average >= 75:
        return "Good 👍"
    elif average >= 60:
        return "Average ⚠️"
    else:
        return "Needs Improvement 📚"
```

---

## 📚 Assignment Configuration

### Auto-remind Students
```python
def get_upcoming_assignments(student_id, days=7):
    """Get assignments due within specified days"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT a.title, a.deadline, 
               (julianday(a.deadline) - julianday('now')) as days_remaining
        FROM assignments a
        LEFT JOIN submissions s ON a.id = s.assignment_id 
            AND s.student_id = ?
        WHERE s.status = 'Not Submitted'
        AND julianday(a.deadline) - julianday('now') <= ?
        AND julianday(a.deadline) - julianday('now') > 0
        ORDER BY a.deadline
    """
    df = pd.read_sql_query(query, conn, params=(student_id, days))
    conn.close()
    return df
```

### Assignment Categories
```python
def add_assignment_extended(title, description, deadline, subject, 
                           assignment_type='Homework', difficulty='Medium'):
    """Add assignment with additional metadata"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("""
        INSERT INTO assignments 
        (title, description, deadline, subject, assignment_type, difficulty)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, deadline, subject, assignment_type, difficulty))
    
    conn.commit()
    conn.close()
```

---

## 📈 Analytics Customization

### Add Custom Performance Report
```python
def generate_performance_report(subject=None):
    """Generate subject-wise performance report"""
    conn = sqlite3.connect('class_management.db')
    
    if subject:
        query = """
            SELECT s.name, m.marks, m.total_marks,
                   ROUND((m.marks / m.total_marks * 100), 2) as percentage
            FROM marks m
            JOIN students s ON m.student_id = s.id
            WHERE m.subject = ?
            ORDER BY m.marks DESC
        """
        df = pd.read_sql_query(query, conn, params=(subject,))
    else:
        query = """
            SELECT s.name, m.subject, m.marks, m.total_marks,
                   ROUND((m.marks / m.total_marks * 100), 2) as percentage
            FROM marks m
            JOIN students s ON m.student_id = s.id
            ORDER BY s.name, m.subject
        """
        df = pd.read_sql_query(query, conn)
    
    conn.close()
    return df
```

### Achievement Milestones
```python
def check_milestones(student_id):
    """Check if student achieved milestones"""
    avg = get_student_average(student_id)
    milestones = []
    
    if avg >= 95:
        milestones.append("🥇 Perfect Score Achievement")
    if avg >= 90:
        milestones.append("⭐ Excellence Award")
    if avg >= 100:  # Extra credit
        milestones.append("🚀 Exceptional Performance")
    
    return milestones
```

---

## 🔐 Security Customization

### Add Session Timeout
```python
import time

if 'login_time' not in st.session_state:
    st.session_state.login_time = time.time()

# Check if 30 minutes have passed
if time.time() - st.session_state.login_time > 1800:
    st.session_state.user = None
    st.warning("Session expired. Please login again.")
    st.rerun()
```

### Add Activity Logging
```python
def log_activity(user_id, action, details=""):
    """Log user activities for audit trail"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("""
        INSERT INTO activity_log (user_id, action, details, timestamp)
        VALUES (?, ?, ?, datetime('now'))
    """, (user_id, action, details))
    
    conn.commit()
    conn.close()

# Use in functions:
log_activity(st.session_state.user['id'], 'mark_attendance', 
             f'Marked {student_id} as {status}')
```

### Enhanced Password Policy
```python
def validate_password(password):
    """Validate password strength"""
    issues = []
    
    if len(password) < 8:
        issues.append("Minimum 8 characters")
    if not any(c.isupper() for c in password):
        issues.append("At least one uppercase letter")
    if not any(c.isdigit() for c in password):
        issues.append("At least one number")
    if not any(c in "!@#$%^&*" for c in password):
        issues.append("At least one special character")
    
    return issues
```

---

## 💾 Database Customization

### Add New Table
```python
def add_new_feature():
    """Add custom table to database"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS your_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            field1 TEXT,
            field2 REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    ''')
    
    conn.commit()
    conn.close()
```

### Add Database Indexes
```python
def add_indexes():
    """Add indexes for performance"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_user_id ON students(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_student_attendance ON attendance(student_id)",
        "CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(date)",
        "CREATE INDEX IF NOT EXISTS idx_student_marks ON marks(student_id)",
        "CREATE INDEX IF NOT EXISTS idx_marks_subject ON marks(subject)",
    ]
    
    for index in indexes:
        c.execute(index)
    
    conn.commit()
    conn.close()
```

---

## 🎓 Feature Extensions

### Add Parent/Guardian Login
```python
def authenticate_parent(email, password):
    """Authenticate parent/guardian"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("""
        SELECT id, email, role FROM parents 
        WHERE email = ?
    """, (email,))
    
    parent = c.fetchone()
    conn.close()
    
    if parent and verify_password(parent[2], password):
        return {'id': parent[0], 'email': parent[1], 'role': 'Parent'}
    return None
```

### Add Notifications
```python
def send_notification(user_id, message, notification_type='info'):
    """Send notification to user"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("""
        INSERT INTO notifications (user_id, message, type, created_at)
        VALUES (?, ?, ?, datetime('now'))
    """, (user_id, message, notification_type))
    
    conn.commit()
    conn.close()
```

### Add File Upload for Assignments
```python
def upload_assignment_file(student_id, assignment_id, file_data):
    """Store assignment submission file"""
    import os
    
    upload_dir = f"submissions/{student_id}/{assignment_id}"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, file_data.name)
    with open(file_path, 'wb') as f:
        f.write(file_data.getbuffer())
    
    return file_path
```

---

## 📱 Mobile Responsiveness

### Optimize for Mobile
In `main()`:
```python
# Check screen size
import streamlit.components.v1 as components

screen_js = """
<script>
let width = window.innerWidth;
</script>
"""

components.html(screen_js)
```

Use conditional layouts:
```python
# For mobile
if screen_width < 768:
    # Use single column
    col1, = st.columns(1)
else:
    # Use multiple columns
    col1, col2, col3 = st.columns(3)
```

---

## 🌐 Internationalization

### Add Multi-Language Support
```python
LANGUAGES = {
    'en': {
        'login': 'Login',
        'dashboard': 'Dashboard',
        'students': 'Students',
    },
    'es': {
        'login': 'Iniciar sesión',
        'dashboard': 'Panel de control',
        'students': 'Estudiantes',
    }
}

# Use in app
if 'language' not in st.session_state:
    st.session_state.language = 'en'

language = st.sidebar.selectbox("Language", ['en', 'es'])
st.session_state.language = language

# Display with language
st.markdown(f"## {LANGUAGES[language]['dashboard']}")
```

---

## ⚙️ Performance Optimization

### Add Caching
```python
from functools import lru_cache

@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_cached_students():
    """Cached student retrieval"""
    return get_all_students()

@st.cache_data(ttl=600)  # Cache for 10 minutes
def get_cached_attendance(student_id):
    """Cached attendance retrieval"""
    return get_student_attendance(student_id)
```

### Database Query Optimization
```python
def get_student_stats_optimized(student_id):
    """Get all stats in single query"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("""
        SELECT 
            (SELECT COUNT(*) FROM attendance WHERE student_id = ?) as total_attendance,
            (SELECT AVG(marks) FROM marks WHERE student_id = ?) as avg_marks,
            (SELECT COUNT(*) FROM submissions 
             WHERE student_id = ? AND status = 'Not Submitted') as pending
    """, (student_id, student_id, student_id))
    
    result = c.fetchone()
    conn.close()
    return result
```

---

## 📝 Email Integration

### Add Email Notifications
```python
import smtplib
from email.mime.text import MIMEText

def send_email(to_email, subject, message):
    """Send email notification"""
    smtp_server = "smtp.gmail.com"
    sender_email = "your_email@gmail.com"
    sender_password = "your_app_password"
    
    msg = MIMEText(message)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = to_email
    
    server = smtplib.SMTP_SSL(smtp_server, 465)
    server.login(sender_email, sender_password)
    server.sendmail(sender_email, to_email, msg.as_string())
    server.quit()

# Use it
def notify_low_attendance():
    """Notify students with low attendance"""
    students = get_low_attendance_students(75)
    for _, student in students.iterrows():
        send_email(
            student['email'],
            "Attendance Alert",
            f"Your attendance is below 75%: {student['attendance_percentage']}%"
        )
```

---

## 🔄 Backup & Export

### Automated Daily Backup
```python
import shutil
from datetime import datetime

def backup_database():
    """Create daily backup of database"""
    backup_dir = "backups"
    os.makedirs(backup_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_dir, f"cms_backup_{timestamp}.db")
    
    shutil.copy('class_management.db', backup_path)
    return backup_path

# Schedule in main
if __name__ == "__main__":
    # Run backup
    backup_database()
    main()
```

### Export to CSV
```python
def export_all_data():
    """Export all data to CSV files"""
    export_dir = "exports"
    os.makedirs(export_dir, exist_ok=True)
    
    # Export students
    students_df = get_all_students()
    students_df.to_csv(f"{export_dir}/students.csv", index=False)
    
    # Export attendance
    attendance_df = get_attendance_for_all_students()
    attendance_df.to_csv(f"{export_dir}/attendance.csv", index=False)
    
    # Export marks
    marks_df = get_marks_for_all_students()
    marks_df.to_csv(f"{export_dir}/marks.csv", index=False)
```

---

## 🎯 Customization Checklist

- [ ] Change admin password
- [ ] Update page title and icon
- [ ] Customize colors/styling
- [ ] Add school logo
- [ ] Configure attendance threshold
- [ ] Set default total marks
- [ ] Add grade system
- [ ] Implement performance levels
- [ ] Add activity logging
- [ ] Set up email notifications
- [ ] Create automated backups
- [ ] Optimize database with indexes

---

## 📚 Next Steps

1. **Understand the Code**: Read through app.py
2. **Identify Customizations**: Decide what to customize
3. **Make Changes**: Implement customizations
4. **Test**: Thoroughly test changes
5. **Deploy**: Roll out to production

---

**Happy Customizing! 🎨✨**
