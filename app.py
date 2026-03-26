"""
Class Management System using Streamlit & SQLite
A comprehensive system for managing students, attendance, marks, and assignments
with role-based authentication (Admin & Student).

Author: Your Team
Date: 2024
"""

import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path

# ============================================================================
# DATABASE SETUP
# ============================================================================

def init_database():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Students table
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Attendance table
    c.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(id),
            UNIQUE(student_id, date)
        )
    ''')
    
    # Marks table
    c.execute('''
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            marks REAL NOT NULL,
            total_marks REAL DEFAULT 100,
            date_entered TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    ''')
    
    # Assignments table
    c.execute('''
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            deadline TEXT NOT NULL,
            subject TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Assignment submissions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            assignment_id INTEGER,
            submission_date TEXT,
            status TEXT DEFAULT 'Not Submitted',
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(assignment_id) REFERENCES assignments(id),
            UNIQUE(student_id, assignment_id)
        )
    ''')
    
    conn.commit()
    
    # Add default admin if not exists
    c.execute("SELECT * FROM users WHERE username = 'admin'")
    if not c.fetchone():
        admin_password = hash_password('admin123')
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                 ('admin', admin_password, 'Admin'))
        conn.commit()
    
    conn.close()

# ============================================================================
# AUTHENTICATION & PASSWORD MANAGEMENT
# ============================================================================

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_hash, provided_password):
    """Verify password by comparing hashes"""
    return stored_hash == hash_password(provided_password)

def authenticate_user(username, password):
    """Authenticate user and return user info if successful"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("SELECT id, username, role FROM users WHERE username = ?", (username,))
    user = c.fetchone()
    
    if user:
        user_id, user_name, role = user
        c.execute("SELECT password FROM users WHERE id = ?", (user_id,))
        stored_password = c.fetchone()[0]
        
        if verify_password(stored_password, password):
            conn.close()
            return {'id': user_id, 'username': user_name, 'role': role}
    
    conn.close()
    return None

# ============================================================================
# USER MANAGEMENT FUNCTIONS
# ============================================================================

def get_all_students():
    """Get all students with their details"""
    conn = sqlite3.connect('class_management.db')
    query = '''
        SELECT s.id, s.name, s.email, s.phone, u.username, s.enrollment_date
        FROM students s
        JOIN users u ON s.user_id = u.id
        ORDER BY s.name
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def add_student(username, password, name, email, phone):
    """Add a new student to the system"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        # Check if username already exists
        c.execute("SELECT id FROM users WHERE username = ?", (username,))
        if c.fetchone():
            return False, "Username already exists!"
        
        # Create user
        hashed_password = hash_password(password)
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                 (username, hashed_password, 'Student'))
        user_id = c.lastrowid
        
        # Create student record
        c.execute("""
            INSERT INTO students (user_id, name, email, phone)
            VALUES (?, ?, ?, ?)
        """, (user_id, name, email, phone))
        
        conn.commit()
        conn.close()
        return True, "Student added successfully!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def delete_student(student_id):
    """Delete a student and their associated user account"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        # Get user_id
        c.execute("SELECT user_id FROM students WHERE id = ?", (student_id,))
        result = c.fetchone()
        
        if not result:
            return False, "Student not found!"
        
        user_id = result[0]
        
        # Delete related records
        c.execute("DELETE FROM submissions WHERE student_id = ?", (student_id,))
        c.execute("DELETE FROM marks WHERE student_id = ?", (student_id,))
        c.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
        c.execute("DELETE FROM students WHERE id = ?", (student_id,))
        c.execute("DELETE FROM users WHERE id = ?", (user_id,))
        
        conn.commit()
        conn.close()
        return True, "Student deleted successfully!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def update_student(student_id, name, email, phone):
    """Update student information"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        c.execute("""
            UPDATE students
            SET name = ?, email = ?, phone = ?
            WHERE id = ?
        """, (name, email, phone, student_id))
        
        conn.commit()
        conn.close()
        return True, "Student updated successfully!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

# ============================================================================
# ATTENDANCE FUNCTIONS
# ============================================================================

def mark_attendance(student_id, date, status):
    """Mark attendance for a student"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        c.execute("""
            INSERT OR REPLACE INTO attendance (student_id, date, status)
            VALUES (?, ?, ?)
        """, (student_id, date, status))
        
        conn.commit()
        conn.close()
        return True, "Attendance marked successfully!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_student_attendance(student_id):
    """Get attendance records for a student"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT date, status FROM attendance
        WHERE student_id = ?
        ORDER BY date DESC
    """
    df = pd.read_sql_query(query, conn, params=(student_id,))
    conn.close()
    return df

def calculate_attendance_percentage(student_id):
    """Calculate attendance percentage for a student"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    c.execute("""
        SELECT COUNT(*) as total, 
               SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) as present
        FROM attendance
        WHERE student_id = ?
    """, (student_id,))
    
    result = c.fetchone()
    conn.close()
    
    if result[0] == 0:
        return 0
    
    return (result[1] / result[0]) * 100

def get_attendance_for_all_students():
    """Get attendance summary for all students"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT 
            s.id,
            s.name,
            COUNT(a.id) as total_days,
            SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) as present_days
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id, s.name
        ORDER BY s.name
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if len(df) > 0:
        df['attendance_percentage'] = (df['present_days'] / df['total_days'].replace(0, 1) * 100).round(2)
    
    return df

# ============================================================================
# MARKS FUNCTIONS
# ============================================================================

def add_marks(student_id, subject, marks, total_marks=100):
    """Add marks for a student"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        c.execute("""
            INSERT INTO marks (student_id, subject, marks, total_marks)
            VALUES (?, ?, ?, ?)
        """, (student_id, subject, marks, total_marks))
        
        conn.commit()
        conn.close()
        return True, "Marks added successfully!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_student_marks(student_id):
    """Get marks for a student"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT id, subject, marks, total_marks, date_entered
        FROM marks
        WHERE student_id = ?
        ORDER BY date_entered DESC
    """
    df = pd.read_sql_query(query, conn, params=(student_id,))
    conn.close()
    return df

def get_marks_for_all_students():
    """Get marks summary for all students"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT 
            s.id,
            s.name,
            COUNT(DISTINCT m.subject) as total_subjects,
            ROUND(AVG(m.marks), 2) as average_marks,
            MAX(m.marks) as highest_marks,
            MIN(m.marks) as lowest_marks
        FROM students s
        LEFT JOIN marks m ON s.id = m.student_id
        GROUP BY s.id, s.name
        ORDER BY average_marks DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def delete_mark(mark_id):
    """Delete a mark record"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        c.execute("DELETE FROM marks WHERE id = ?", (mark_id,))
        conn.commit()
        conn.close()
        return True, "Mark deleted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

# ============================================================================
# ASSIGNMENT FUNCTIONS
# ============================================================================

def add_assignment(title, description, deadline, subject):
    """Add a new assignment"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        c.execute("""
            INSERT INTO assignments (title, description, deadline, subject)
            VALUES (?, ?, ?, ?)
        """, (title, description, deadline, subject))
        
        assignment_id = c.lastrowid
        
        # Create submission entries for all students
        c.execute("SELECT id FROM students")
        students = c.fetchall()
        
        for student in students:
            c.execute("""
                INSERT INTO submissions (student_id, assignment_id, status)
                VALUES (?, ?, ?)
            """, (student[0], assignment_id, 'Not Submitted'))
        
        conn.commit()
        conn.close()
        return True, "Assignment added successfully!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_all_assignments():
    """Get all assignments"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT id, title, description, deadline, subject, created_at
        FROM assignments
        ORDER BY deadline
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_student_assignments(student_id):
    """Get assignments with submission status for a student"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT 
            a.id,
            a.title,
            a.description,
            a.deadline,
            a.subject,
            s.status,
            s.submission_date
        FROM assignments a
        LEFT JOIN submissions s ON a.id = s.assignment_id AND s.student_id = ?
        ORDER BY a.deadline
    """
    df = pd.read_sql_query(query, conn, params=(student_id,))
    conn.close()
    return df

def update_submission_status(student_id, assignment_id, status):
    """Update submission status for an assignment"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        
        submission_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S') if status == 'Submitted' else None
        
        c.execute("""
            UPDATE submissions
            SET status = ?, submission_date = ?
            WHERE student_id = ? AND assignment_id = ?
        """, (status, submission_date, student_id, assignment_id))
        
        conn.commit()
        conn.close()
        return True, "Submission status updated!"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def delete_assignment(assignment_id):
    """Delete an assignment"""
    try:
        conn = sqlite3.connect('class_management.db')
        c = conn.cursor()
        c.execute("DELETE FROM submissions WHERE assignment_id = ?", (assignment_id,))
        c.execute("DELETE FROM assignments WHERE id = ?", (assignment_id,))
        conn.commit()
        conn.close()
        return True, "Assignment deleted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

# ============================================================================
# ANALYTICS & INSIGHTS FUNCTIONS
# ============================================================================

def get_low_attendance_students(threshold=75):
    """Get students with attendance below threshold"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT 
            s.id,
            s.name,
            COUNT(a.id) as total_days,
            SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) as present_days
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id, s.name
        HAVING COUNT(a.id) > 0
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if len(df) > 0:
        df['attendance_percentage'] = (df['present_days'] / df['total_days'] * 100).round(2)
        low_attendance = df[df['attendance_percentage'] < threshold]
        return low_attendance.sort_values('attendance_percentage')
    
    return pd.DataFrame()

def get_top_performers(limit=5):
    """Get top performing students"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT 
            s.id,
            s.name,
            COUNT(DISTINCT m.subject) as total_subjects,
            ROUND(AVG(m.marks), 2) as average_marks
        FROM students s
        LEFT JOIN marks m ON s.id = m.student_id
        WHERE m.marks IS NOT NULL
        GROUP BY s.id, s.name
        ORDER BY average_marks DESC
        LIMIT ?
    """
    df = pd.read_sql_query(query, conn, params=(limit,))
    conn.close()
    return df

def detect_weak_students(mark_threshold=50):
    """Detect students scoring below threshold"""
    conn = sqlite3.connect('class_management.db')
    query = """
        SELECT 
            s.id,
            s.name,
            m.subject,
            m.marks,
            ROUND(AVG(m.marks) OVER (PARTITION BY s.id), 2) as avg_marks
        FROM students s
        JOIN marks m ON s.id = m.student_id
        WHERE m.marks < ?
        ORDER BY s.name, m.marks
    """
    df = pd.read_sql_query(query, conn, params=(mark_threshold,))
    conn.close()
    return df

def get_dashboard_stats():
    """Get overall dashboard statistics"""
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    
    # Total students
    c.execute("SELECT COUNT(*) FROM students")
    total_students = c.fetchone()[0]
    
    # Total attendance records
    c.execute("SELECT COUNT(*) FROM attendance")
    total_attendance_records = c.fetchone()[0]
    
    # Total marks records
    c.execute("SELECT COUNT(*) FROM marks")
    total_marks_records = c.fetchone()[0]
    
    # Pending assignments
    c.execute("""
        SELECT COUNT(*) FROM submissions 
        WHERE status = 'Not Submitted'
    """)
    pending_submissions = c.fetchone()[0]
    
    # Average attendance
    c.execute("""
        SELECT AVG(present_days * 1.0 / total_days * 100)
        FROM (
            SELECT 
                s.id,
                SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) as present_days,
                COUNT(a.id) as total_days
            FROM students s
            LEFT JOIN attendance a ON s.id = a.student_id
            GROUP BY s.id
            HAVING COUNT(a.id) > 0
        )
    """)
    avg_attendance = c.fetchone()[0] or 0
    
    conn.close()
    
    return {
        'total_students': total_students,
        'total_attendance_records': total_attendance_records,
        'total_marks_records': total_marks_records,
        'pending_submissions': pending_submissions,
        'avg_attendance': round(avg_attendance, 2)
    }

# ============================================================================
# STREAMLIT UI - MAIN APP
# ============================================================================

def main():
    """Main Streamlit application"""
    
    # Page configuration
    st.set_page_config(
        page_title="Class Management System",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better UI
    st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        color: #155724;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
        color: #721c24;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        color: #856404;
    }
    h1, h2, h3 {
        color: #1f3864;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'page' not in st.session_state:
        st.session_state.page = 'login'
    
    # Initialize database
    init_database()
    
    # Login page
    if st.session_state.user is None:
        show_login_page()
    else:
        # User is logged in
        if st.session_state.user['role'] == 'Admin':
            show_admin_dashboard()
        else:
            show_student_dashboard()

def show_login_page():
    """Display login page"""
    st.markdown("## 🔐 Class Management System")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Login")
        
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        if st.button("Login", use_container_width=True, type="primary"):
            if not username or not password:
                st.error("❌ Please enter both username and password!")
            else:
                user = authenticate_user(username, password)
                if user:
                    st.session_state.user = user
                    st.success(f"✅ Welcome, {user['username']}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password!")
        
        st.markdown("---")
        st.info("📌 **Note:** Students cannot register themselves. Contact your admin for access.")
        st.info("🔑 **Demo Admin Credentials:**\n- Username: `admin`\n- Password: `admin123`")

def show_admin_dashboard():
    """Display admin dashboard"""
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 👨‍💼 Admin Panel")
        st.markdown(f"**Logged in as:** {st.session_state.user['username']}")
        
        page = st.radio(
            "Navigation",
            ["Dashboard", "Students", "Attendance", "Marks", "Assignments", "Analytics"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        if st.button("🔓 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = 'login'
            st.rerun()
    
    # Main content
    if page == "Dashboard":
        show_admin_dashboard_page()
    elif page == "Students":
        show_admin_students_page()
    elif page == "Attendance":
        show_admin_attendance_page()
    elif page == "Marks":
        show_admin_marks_page()
    elif page == "Assignments":
        show_admin_assignments_page()
    elif page == "Analytics":
        show_admin_analytics_page()

def show_admin_dashboard_page():
    """Admin dashboard home page"""
    st.markdown("## 📊 Dashboard")
    
    stats = get_dashboard_stats()
    
    # Display metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(label="👥 Total Students", value=stats['total_students'])
    
    with col2:
        st.metric(label="✅ Attendance Records", value=stats['total_attendance_records'])
    
    with col3:
        st.metric(label="📝 Marks Records", value=stats['total_marks_records'])
    
    with col4:
        st.metric(label="⏳ Pending Submissions", value=stats['pending_submissions'])
    
    with col5:
        st.metric(label="📈 Avg Attendance", value=f"{stats['avg_attendance']}%")
    
    st.markdown("---")
    
    # Quick actions
    st.markdown("### ⚡ Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Add New Student", use_container_width=True):
            st.session_state.page = 'add_student'
    
    with col2:
        if st.button("📝 Mark Attendance", use_container_width=True):
            st.session_state.page = 'mark_attendance'
    
    with col3:
        if st.button("✏️ Add Assignment", use_container_width=True):
            st.session_state.page = 'add_assignment'
    
    st.markdown("---")
    
    # Low attendance warning
    low_attendance = get_low_attendance_students(75)
    if len(low_attendance) > 0:
        st.markdown("### ⚠️ Students with Low Attendance (<75%)")
        st.dataframe(
            low_attendance[['name', 'attendance_percentage']].rename(
                columns={'name': 'Name', 'attendance_percentage': 'Attendance %'}
            ),
            use_container_width=True,
            hide_index=True
        )
    
    st.markdown("---")
    
    # Top performers
    top_performers = get_top_performers(5)
    if len(top_performers) > 0:
        st.markdown("### 🏆 Top Performers")
        st.dataframe(
            top_performers.rename(
                columns={'name': 'Name', 'average_marks': 'Average Marks', 'total_subjects': 'Subjects'}
            ),
            use_container_width=True,
            hide_index=True
        )

def show_admin_students_page():
    """Admin students management page"""
    st.markdown("## 👥 Manage Students")
    
    tab1, tab2 = st.tabs(["View Students", "Add Student"])
    
    with tab1:
        st.markdown("### All Students")
        
        students_df = get_all_students()
        
        if len(students_df) > 0:
            st.dataframe(
                students_df.rename(
                    columns={
                        'id': 'ID',
                        'name': 'Name',
                        'email': 'Email',
                        'phone': 'Phone',
                        'username': 'Username',
                        'enrollment_date': 'Enrollment Date'
                    }
                ),
                use_container_width=True,
                hide_index=True
            )
            
            st.markdown("---")
            st.markdown("### ✏️ Edit or Delete Student")
            
            col1, col2 = st.columns(2)
            
            with col1:
                selected_student_name = st.selectbox(
                    "Select Student",
                    students_df['name'].tolist() if len(students_df) > 0 else []
                )
            
            if selected_student_name and len(students_df) > 0:
                selected_student = students_df[students_df['name'] == selected_student_name].iloc[0]
                student_id = selected_student['id']
                
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    new_name = st.text_input("Name", value=selected_student['name'])
                with col2:
                    new_email = st.text_input("Email", value=selected_student['email'] or "")
                with col3:
                    new_phone = st.text_input("Phone", value=selected_student['phone'] or "")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("💾 Update Student", use_container_width=True):
                        success, message = update_student(student_id, new_name, new_email, new_phone)
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                
                with col2:
                    if st.button("🗑️ Delete Student", use_container_width=True, type="secondary"):
                        success, message = delete_student(student_id)
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
        else:
            st.info("No students added yet. Create your first student!")
    
    with tab2:
        st.markdown("### Add New Student")
        
        col1, col2 = st.columns(2)
        
        with col1:
            new_username = st.text_input("Username", placeholder="e.g., john_doe", key="new_username")
        with col2:
            new_password = st.text_input("Password", type="password", placeholder="Create a password", key="new_password")
        
        col1, col2 = st.columns(2)
        
        with col1:
            new_name = st.text_input("Full Name", placeholder="e.g., John Doe", key="new_name")
        with col2:
            new_email = st.text_input("Email", placeholder="e.g., john@example.com", key="new_email")
        
        new_phone = st.text_input("Phone Number", placeholder="e.g., 9876543210", key="new_phone")
        
        if st.button("➕ Add Student", use_container_width=True, type="primary"):
            if not new_username or not new_password or not new_name:
                st.error("❌ Please fill in all required fields (Username, Password, Name)!")
            elif len(new_password) < 6:
                st.error("❌ Password must be at least 6 characters!")
            else:
                success, message = add_student(new_username, new_password, new_name, new_email, new_phone)
                if success:
                    st.success(message)
                    st.balloons()
                    # Clear form
                    for key in ['new_username', 'new_password', 'new_name', 'new_email', 'new_phone']:
                        if key in st.session_state:
                            st.session_state[key] = ""
                    st.rerun()
                else:
                    st.error(message)

def show_admin_attendance_page():
    """Admin attendance marking page"""
    st.markdown("## ✅ Mark Attendance")
    
    students_df = get_all_students()
    
    if len(students_df) == 0:
        st.warning("No students available. Please add students first.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        selected_student_name = st.selectbox(
            "Select Student",
            students_df['name'].tolist()
        )
    
    with col2:
        attendance_date = st.date_input("Date", value=datetime.now().date())
    
    selected_student = students_df[students_df['name'] == selected_student_name].iloc[0]
    student_id = selected_student['id']
    
    status = st.radio(
        "Attendance Status",
        ["Present", "Absent"],
        horizontal=True
    )
    
    if st.button("📝 Mark Attendance", use_container_width=True, type="primary"):
        success, message = mark_attendance(student_id, attendance_date.isoformat(), status)
        if success:
            st.success(message)
        else:
            st.error(message)
    
    st.markdown("---")
    st.markdown("### 📊 Attendance Summary")
    
    attendance_summary = get_attendance_for_all_students()
    
    if len(attendance_summary) > 0:
        attendance_summary = attendance_summary[attendance_summary['total_days'] > 0].copy()
        if len(attendance_summary) > 0:
            st.dataframe(
                attendance_summary.rename(
                    columns={
                        'name': 'Student Name',
                        'total_days': 'Total Days',
                        'present_days': 'Present Days',
                        'attendance_percentage': 'Attendance %'
                    }
                ),
                use_container_width=True,
                hide_index=True
            )

def show_admin_marks_page():
    """Admin marks management page"""
    st.markdown("## 📊 Manage Marks")
    
    tab1, tab2 = st.tabs(["Add Marks", "View Marks"])
    
    with tab1:
        st.markdown("### Add Marks for Student")
        
        students_df = get_all_students()
        
        if len(students_df) == 0:
            st.warning("No students available. Please add students first.")
        else:
            col1, col2 = st.columns(2)
            
            with col1:
                selected_student_name = st.selectbox(
                    "Select Student",
                    students_df['name'].tolist(),
                    key="marks_student"
                )
            
            with col2:
                subject = st.text_input("Subject", placeholder="e.g., Mathematics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                marks = st.number_input("Marks Obtained", min_value=0.0, max_value=100.0, step=0.5)
            
            with col2:
                total_marks = st.number_input("Total Marks", min_value=1.0, value=100.0, step=0.5)
            
            if st.button("➕ Add Marks", use_container_width=True, type="primary"):
                if not subject:
                    st.error("❌ Please enter subject name!")
                else:
                    selected_student = students_df[students_df['name'] == selected_student_name].iloc[0]
                    student_id = selected_student['id']
                    success, message = add_marks(student_id, subject, marks, total_marks)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
    
    with tab2:
        st.markdown("### All Marks Records")
        
        marks_summary = get_marks_for_all_students()
        
        if len(marks_summary) > 0:
            st.dataframe(
                marks_summary.rename(
                    columns={
                        'name': 'Student Name',
                        'total_subjects': 'Subjects',
                        'average_marks': 'Average',
                        'highest_marks': 'Highest',
                        'lowest_marks': 'Lowest'
                    }
                ),
                use_container_width=True,
                hide_index=True
            )
            
            st.markdown("---")
            st.markdown("### 📝 Detailed Marks by Student")
            
            students_df = get_all_students()
            
            if len(students_df) > 0:
                selected_student_name = st.selectbox(
                    "Select Student",
                    students_df['name'].tolist(),
                    key="view_marks_student"
                )
                
                selected_student = students_df[students_df['name'] == selected_student_name].iloc[0]
                student_id = selected_student['id']
                
                student_marks = get_student_marks(student_id)
                
                if len(student_marks) > 0:
                    st.dataframe(
                        student_marks.rename(
                            columns={
                                'subject': 'Subject',
                                'marks': 'Marks',
                                'total_marks': 'Total',
                                'date_entered': 'Date'
                            }
                        ),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No marks recorded for this student yet.")

def show_admin_assignments_page():
    """Admin assignments management page"""
    st.markdown("## 📚 Manage Assignments")
    
    tab1, tab2 = st.tabs(["View Assignments", "Add Assignment"])
    
    with tab1:
        st.markdown("### All Assignments")
        
        assignments_df = get_all_assignments()
        
        if len(assignments_df) > 0:
            for idx, assignment in assignments_df.iterrows():
                col1, col2 = st.columns([0.8, 0.2])
                
                with col1:
                    st.markdown(f"#### {assignment['title']}")
                    st.write(f"**Subject:** {assignment['subject']}")
                    st.write(f"**Description:** {assignment['description']}")
                    st.write(f"**Deadline:** {assignment['deadline']}")
                
                with col2:
                    if st.button("🗑️ Delete", key=f"delete_assign_{assignment['id']}", use_container_width=True):
                        success, message = delete_assignment(assignment['id'])
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                
                st.divider()
        else:
            st.info("No assignments created yet.")
    
    with tab2:
        st.markdown("### Add New Assignment")
        
        title = st.text_input("Assignment Title", placeholder="e.g., Mathematics Quiz 1")
        subject = st.text_input("Subject", placeholder="e.g., Mathematics")
        description = st.text_area("Description", placeholder="Enter assignment details")
        deadline = st.date_input("Deadline")
        
        if st.button("➕ Add Assignment", use_container_width=True, type="primary"):
            if not title or not subject:
                st.error("❌ Please fill in all required fields!")
            else:
                success, message = add_assignment(title, description, deadline.isoformat(), subject)
                if success:
                    st.success(message)
                    st.balloons()
                    st.rerun()
                else:
                    st.error(message)

def show_admin_analytics_page():
    """Admin analytics page"""
    st.markdown("## 📈 Analytics & Insights")
    
    tab1, tab2, tab3 = st.tabs(["Low Attendance", "Weak Students", "Top Performers"])
    
    with tab1:
        st.markdown("### 🚨 Low Attendance Alert")
        
        threshold = st.slider("Attendance Threshold (%)", 0, 100, 75)
        
        low_attendance = get_low_attendance_students(threshold)
        
        if len(low_attendance) > 0:
            st.warning(f"⚠️ {len(low_attendance)} student(s) have attendance below {threshold}%")
            st.dataframe(
                low_attendance[['name', 'present_days', 'total_days', 'attendance_percentage']].rename(
                    columns={
                        'name': 'Student Name',
                        'present_days': 'Present Days',
                        'total_days': 'Total Days',
                        'attendance_percentage': 'Attendance %'
                    }
                ),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success(f"✅ All students have attendance above {threshold}%")
    
    with tab2:
        st.markdown("### ⚠️ Weak Performers")
        
        mark_threshold = st.slider("Mark Threshold", 0, 100, 50)
        
        weak_students = detect_weak_students(mark_threshold)
        
        if len(weak_students) > 0:
            st.warning(f"⚠️ {len(weak_students.groupby('name'))} student(s) scored below {mark_threshold}%")
            st.dataframe(
                weak_students.rename(
                    columns={
                        'name': 'Student Name',
                        'subject': 'Subject',
                        'marks': 'Marks',
                        'avg_marks': 'Avg Marks'
                    }
                ),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success(f"✅ All students are performing well (above {mark_threshold}%)")
    
    with tab3:
        st.markdown("### 🏆 Top Performers")
        
        limit = st.slider("Show Top Students", 1, 20, 5)
        
        top_performers = get_top_performers(limit)
        
        if len(top_performers) > 0:
            st.success(f"⭐ Excellent performance by these {len(top_performers)} students!")
            st.dataframe(
                top_performers.rename(
                    columns={
                        'name': 'Student Name',
                        'average_marks': 'Average Marks',
                        'total_subjects': 'Total Subjects'
                    }
                ),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No marks recorded yet.")

def show_student_dashboard():
    """Display student dashboard"""
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 👨‍🎓 Student Panel")
        st.markdown(f"**Logged in as:** {st.session_state.user['username']}")
        
        page = st.radio(
            "Navigation",
            ["Dashboard", "Attendance", "Marks", "Assignments"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        if st.button("🔓 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = 'login'
            st.rerun()
    
    # Get student ID
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    c.execute("SELECT id FROM students WHERE user_id = ?", (st.session_state.user['id'],))
    result = c.fetchone()
    conn.close()
    
    if not result:
        st.error("❌ Student profile not found!")
        return
    
    student_id = result[0]
    
    # Main content
    if page == "Dashboard":
        show_student_dashboard_page(student_id)
    elif page == "Attendance":
        show_student_attendance_page(student_id)
    elif page == "Marks":
        show_student_marks_page(student_id)
    elif page == "Assignments":
        show_student_assignments_page(student_id)

def show_student_dashboard_page(student_id):
    """Student dashboard home page"""
    st.markdown("## 📊 My Dashboard")
    
    # Get student info
    conn = sqlite3.connect('class_management.db')
    c = conn.cursor()
    c.execute("SELECT name, email, phone FROM students WHERE id = ?", (student_id,))
    student_info = c.fetchone()
    conn.close()
    
    if student_info:
        st.markdown(f"### Welcome, {student_info[0]}!")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**📧 Email**")
            st.write(student_info[1] or "Not provided")
        
        with col2:
            st.markdown("**📱 Phone**")
            st.write(student_info[2] or "Not provided")
        
        with col3:
            st.markdown("**📚 Student ID**")
            st.write(f"#{student_id}")
    
    st.markdown("---")
    
    # Quick stats
    attendance_percentage = calculate_attendance_percentage(student_id)
    
    student_marks = get_student_marks(student_id)
    avg_marks = student_marks['marks'].mean() if len(student_marks) > 0 else 0
    
    assignments = get_student_assignments(student_id)
    pending = len(assignments[assignments['status'] == 'Not Submitted']) if len(assignments) > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="✅ Attendance", value=f"{attendance_percentage:.1f}%")
    
    with col2:
        st.metric(label="📊 Average Marks", value=f"{avg_marks:.2f}")
    
    with col3:
        st.metric(label="⏳ Pending Assignments", value=pending)
    
    st.markdown("---")
    
    # Recent marks
    if len(student_marks) > 0:
        st.markdown("### 📈 Recent Marks")
        recent_marks = student_marks.head(5)
        st.dataframe(
            recent_marks[['subject', 'marks', 'total_marks']].rename(
                columns={'subject': 'Subject', 'marks': 'Marks', 'total_marks': 'Total'}
            ),
            use_container_width=True,
            hide_index=True
        )
    
    st.markdown("---")
    
    # Upcoming assignments
    if len(assignments) > 0:
        upcoming = assignments[assignments['deadline'] >= datetime.now().date().isoformat()]
        if len(upcoming) > 0:
            st.markdown("### 📝 Upcoming Assignments")
            st.dataframe(
                upcoming[['title', 'subject', 'deadline', 'status']].rename(
                    columns={'title': 'Assignment', 'subject': 'Subject', 'deadline': 'Deadline', 'status': 'Status'}
                ),
                use_container_width=True,
                hide_index=True
            )

def show_student_attendance_page(student_id):
    """Student attendance view page"""
    st.markdown("## ✅ My Attendance")
    
    attendance_percentage = calculate_attendance_percentage(student_id)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(label="Attendance Percentage", value=f"{attendance_percentage:.1f}%")
    
    with col2:
        if attendance_percentage < 75:
            st.warning("⚠️ Your attendance is below 75%! Please improve.")
        elif attendance_percentage >= 90:
            st.success("✅ Great attendance! Keep it up!")
    
    st.markdown("---")
    st.markdown("### Attendance Records")
    
    attendance_records = get_student_attendance(student_id)
    
    if len(attendance_records) > 0:
        st.dataframe(
            attendance_records.rename(
                columns={'date': 'Date', 'status': 'Status'}
            ),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No attendance records yet.")

def show_student_marks_page(student_id):
    """Student marks view page"""
    st.markdown("## 📊 My Marks")
    
    student_marks = get_student_marks(student_id)
    
    if len(student_marks) > 0:
        # Calculate statistics
        avg_marks = student_marks['marks'].mean()
        highest = student_marks['marks'].max()
        lowest = student_marks['marks'].min()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(label="Average Marks", value=f"{avg_marks:.2f}")
        
        with col2:
            st.metric(label="Highest", value=f"{highest:.2f}")
        
        with col3:
            st.metric(label="Lowest", value=f"{lowest:.2f}")
        
        st.markdown("---")
        st.markdown("### All Marks")
        
        st.dataframe(
            student_marks[['subject', 'marks', 'total_marks', 'date_entered']].rename(
                columns={
                    'subject': 'Subject',
                    'marks': 'Marks',
                    'total_marks': 'Total',
                    'date_entered': 'Date'
                }
            ),
            use_container_width=True,
            hide_index=True
        )
        
        # Visualization
        st.markdown("---")
        st.markdown("### 📈 Performance Chart")
        
        chart_data = student_marks[['subject', 'marks']].copy()
        chart_data = chart_data.rename(columns={'marks': 'Marks'})
        
        st.bar_chart(
            data=chart_data.set_index('subject'),
            use_container_width=True
        )
    
    else:
        st.info("No marks recorded yet.")

def show_student_assignments_page(student_id):
    """Student assignments view page"""
    st.markdown("## 📚 My Assignments")
    
    assignments = get_student_assignments(student_id)
    
    if len(assignments) > 0:
        # Filter tabs
        tab1, tab2, tab3 = st.tabs(["All", "Pending", "Submitted"])
        
        with tab1:
            st.markdown("### All Assignments")
            for idx, assignment in assignments.iterrows():
                col1, col2 = st.columns([0.8, 0.2])
                
                with col1:
                    st.markdown(f"#### {assignment['title']}")
                    st.write(f"**Subject:** {assignment['subject']}")
                    st.write(f"**Description:** {assignment['description']}")
                    st.write(f"**Deadline:** {assignment['deadline']}")
                    
                    status_color = "🟢" if assignment['status'] == 'Submitted' else "🔴"
                    st.write(f"**Status:** {status_color} {assignment['status']}")
                
                st.divider()
        
        with tab2:
            pending_assignments = assignments[assignments['status'] == 'Not Submitted']
            
            if len(pending_assignments) > 0:
                st.markdown("### Pending Assignments")
                for idx, assignment in pending_assignments.iterrows():
                    col1, col2 = st.columns([0.8, 0.2])
                    
                    with col1:
                        st.markdown(f"#### {assignment['title']}")
                        st.write(f"**Subject:** {assignment['subject']}")
                        st.write(f"**Description:** {assignment['description']}")
                        st.write(f"**Deadline:** {assignment['deadline']}")
                    
                    with col2:
                        if st.button("✅ Mark as Submitted", key=f"submit_{assignment['id']}", use_container_width=True):
                            success, message = update_submission_status(
                                student_id,
                                assignment['id'],
                                'Submitted'
                            )
                            if success:
                                st.success(message)
                                st.rerun()
                    
                    st.divider()
            else:
                st.success("✅ No pending assignments!")
        
        with tab3:
            submitted_assignments = assignments[assignments['status'] == 'Submitted']
            
            if len(submitted_assignments) > 0:
                st.markdown("### Submitted Assignments")
                for idx, assignment in submitted_assignments.iterrows():
                    col1, col2 = st.columns([0.8, 0.2])
                    
                    with col1:
                        st.markdown(f"#### {assignment['title']}")
                        st.write(f"**Subject:** {assignment['subject']}")
                        st.write(f"**Description:** {assignment['description']}")
                        st.write(f"**Deadline:** {assignment['deadline']}")
                        st.write(f"**Submitted on:** {assignment['submission_date']}")
                    
                    st.divider()
            else:
                st.info("No submitted assignments yet.")
    
    else:
        st.info("No assignments available yet.")

# ============================================================================
# RUN APP
# ============================================================================

if __name__ == "__main__":
    main()
