# 📚 Class Management System

A comprehensive, production-grade class management system built with **Streamlit** and **SQLite**. Features secure authentication, role-based access control, attendance tracking, grade management, and assignment handling.

---

## ✨ Features

### 🔐 Authentication & Security
- **Secure Login System** with SHA-256 password hashing
- **Role-Based Access Control**:
  - Admin Panel for school administrators
  - Student Panel for students
- **Session Management** using Streamlit's session state
- **No Public Registration** - Only admins can create student accounts
- **Default Admin Account** (username: `admin`, password: `admin123`)

### 👨‍💼 Admin Features
- **Student Management**
  - Add new students with credentials
  - Edit student information (name, email, phone)
  - Delete students and their associated records
  - View all students list

- **Attendance System**
  - Mark daily attendance (Present/Absent)
  - View attendance summaries per student
  - Automatic attendance percentage calculation
  - Alert system for low attendance (<75%)

- **Marks Management**
  - Record marks for multiple subjects
  - Track average, highest, and lowest scores
  - View comprehensive marks reports
  - Support for custom total marks

- **Assignment Management**
  - Create assignments with title, description, and deadline
  - Track assignment submissions
  - Auto-generate submission entries for all students
  - Delete assignments if needed

- **Analytics & Insights**
  - Dashboard with key metrics:
    - Total students
    - Attendance records count
    - Marks records count
    - Pending submissions
    - Average class attendance
  - Low attendance alerts (below 75%)
  - Weak performer detection (below configurable threshold)
  - Top performers ranking
  - Performance trend analysis

### 👨‍🎓 Student Features
- **Personal Dashboard** showing quick stats
  - Attendance percentage
  - Average marks
  - Pending assignments count

- **Attendance View**
  - View personal attendance records
  - Check attendance percentage
  - See date-wise status (Present/Absent)

- **Marks View**
  - View marks across all subjects
  - See statistics (average, highest, lowest)
  - Interactive bar chart visualization

- **Assignments View**
  - View all assignments with deadlines
  - Filter by status (All, Pending, Submitted)
  - Mark assignments as submitted
  - View submission dates

---

## 🛠️ Technical Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | Streamlit |
| **Database** | SQLite 3 |
| **Data Processing** | Pandas, NumPy |
| **Language** | Python 3.7+ |
| **Security** | SHA-256 Password Hashing |

---

## 📋 Prerequisites

- **Python 3.7 or higher**
- **pip** (Python package manager)
- **Internet connection** (for initial installation)

---

## 🚀 Installation & Setup

### Step 1: Install Python
Download and install Python from [python.org](https://www.python.org/downloads/)

Verify installation:
```bash
python --version
pip --version
```

### Step 2: Create Project Directory
```bash
mkdir class_management_system
cd class_management_system
```

### Step 3: Create Virtual Environment (Recommended)
```bash
python -m venv venv
```

Activate virtual environment:
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **macOS/Linux:**
  ```bash
  source venv/bin/activate
  ```

### Step 4: Install Required Packages
```bash
pip install streamlit pandas numpy
```

Or install from requirements file:
```bash
pip install -r requirements.txt
```

### Step 5: Download the Application
Save the `app.py` file in your project directory.

---

## 📂 Project Structure

```
class_management_system/
├── app.py                      # Main application file
├── class_management.db         # SQLite database (auto-created)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## ▶️ Running the Application

### Method 1: Direct Command
```bash
streamlit run app.py
```

### Method 2: With Port Specification
```bash
streamlit run app.py --server.port 8501
```

The application will open in your default browser at:
```
http://localhost:8501
```

---

## 🔑 Default Admin Credentials

- **Username:** `admin`
- **Password:** `admin123`

⚠️ **Important:** Change the admin password immediately after first login!

---

## 📖 Usage Guide

### For Administrators

#### 1. **Login**
- Enter username: `admin`
- Enter password: `admin123`
- Click "Login"

#### 2. **Add Students**
- Navigate to **Students** → **Add Student**
- Enter:
  - Username (for login)
  - Password (minimum 6 characters)
  - Full Name
  - Email (optional)
  - Phone (optional)
- Click "Add Student"

#### 3. **Mark Attendance**
- Navigate to **Attendance**
- Select student name and date
- Choose status (Present/Absent)
- Click "Mark Attendance"

#### 4. **Record Marks**
- Navigate to **Marks** → **Add Marks**
- Select student
- Enter subject name
- Enter marks obtained
- Enter total marks (default: 100)
- Click "Add Marks"

#### 5. **Create Assignments**
- Navigate to **Assignments** → **Add Assignment**
- Enter:
  - Assignment Title
  - Subject
  - Description
  - Deadline
- Click "Add Assignment"

#### 6. **View Analytics**
- Navigate to **Analytics**
- View low attendance alerts
- Identify weak performers
- See top performers

#### 7. **Dashboard**
- Navigate to **Dashboard**
- View key metrics
- Quick access to common tasks
- See warning alerts

---

### For Students

#### 1. **Login**
- Enter your username (created by admin)
- Enter your password (set by admin)
- Click "Login"

#### 2. **View Dashboard**
- See your attendance percentage
- View average marks
- Check pending assignments count

#### 3. **Check Attendance**
- Navigate to **Attendance**
- View all attendance records
- See attendance percentage
- Get alerts if attendance is low

#### 4. **View Marks**
- Navigate to **Marks**
- See all your marks
- View statistics
- See performance chart

#### 5. **Manage Assignments**
- Navigate to **Assignments**
- View all assignments with deadlines
- Mark assignments as submitted
- Track submission status

---

## 🗄️ Database Structure

### Users Table
```sql
- id (Primary Key)
- username (Unique)
- password (Hashed SHA-256)
- role (Admin/Student)
- created_at
```

### Students Table
```sql
- id (Primary Key)
- user_id (Foreign Key)
- name
- email
- phone
- enrollment_date
```

### Attendance Table
```sql
- id (Primary Key)
- student_id (Foreign Key)
- date
- status (Present/Absent)
```

### Marks Table
```sql
- id (Primary Key)
- student_id (Foreign Key)
- subject
- marks
- total_marks
- date_entered
```

### Assignments Table
```sql
- id (Primary Key)
- title
- description
- deadline
- subject
- created_at
```

### Submissions Table
```sql
- id (Primary Key)
- student_id (Foreign Key)
- assignment_id (Foreign Key)
- submission_date
- status (Not Submitted/Submitted)
```

---

## 🔒 Security Features

1. **Password Security**
   - Passwords hashed using SHA-256
   - Never stored in plain text
   - Verified during authentication

2. **Session Management**
   - User session stored in Streamlit session state
   - Automatic logout on browser close
   - Role-based page access

3. **Role-Based Access Control**
   - Students cannot access admin features
   - Admin-only functions protected
   - Separate dashboards per role

4. **Data Integrity**
   - Foreign key constraints
   - Unique constraints on critical fields
   - Transaction support for atomic operations

---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'streamlit'"
**Solution:** Install required packages
```bash
pip install streamlit pandas numpy
```

### Issue: Database locked error
**Solution:** Close other instances of the application and try again.

### Issue: Port 8501 already in use
**Solution:** Use a different port
```bash
streamlit run app.py --server.port 8502
```

### Issue: Cannot login
**Solution:** 
- Verify username and password are correct
- Check if you're using the right role (Admin/Student)
- For students, ensure an admin created your account

### Issue: Attendance percentage shows 0%
**Solution:** Attendance is only calculated when records exist. Start marking attendance.

---

## 📊 Example Workflow

### Setting up a class:

1. **Login as Admin**
   - Username: `admin`, Password: `admin123`

2. **Add Students**
   - Student 1: Username `john_doe`, Password `pass123`, Name: John Doe
   - Student 2: Username `jane_smith`, Password `pass123`, Name: Jane Smith

3. **Mark Attendance**
   - Today's date: Mark John as Present, Jane as Absent

4. **Add Marks**
   - Subject: Mathematics, John: 85, Jane: 92

5. **Create Assignment**
   - Title: Chapter 1 Exercise, Deadline: Next week

6. **View Analytics**
   - See attendance trends
   - Identify top performers

7. **Students Login**
   - Students can see their records
   - Check assignments
   - View marks

---

## 🎯 Key Features Explained

### Low Attendance Detection
- Automatically identifies students with attendance below 75%
- Shows alert on admin dashboard
- Customizable threshold in analytics

### Weak Student Detection
- Identifies students scoring below configurable marks
- Shows subject-wise performance
- Helps in early intervention

### Top Performers
- Displays highest performing students
- Shows average marks and subjects
- Updates automatically

### Assignment Tracking
- Auto-created for all students upon creation
- Students can mark submissions
- Tracks submission dates

---

## 📝 Requirements File

Create a `requirements.txt` file:
```
streamlit>=1.28.0
pandas>=1.3.0
numpy>=1.20.0
```

Install all requirements:
```bash
pip install -r requirements.txt
```

---

## 🔄 Updating & Maintenance

### Backing up Database
```bash
# Copy the database file
cp class_management.db class_management_backup.db
```

### Resetting Database
```bash
# Delete the database file (it will be recreated on next run)
rm class_management.db
```

---

## 💡 Tips & Best Practices

1. **Admin Password**: Change the default admin password immediately
2. **Regular Backups**: Regularly backup `class_management.db`
3. **Student Onboarding**: Create strong initial passwords for students
4. **Attendance**: Mark attendance daily for accurate records
5. **Marks**: Record marks promptly to keep data current
6. **Assignments**: Create assignments with clear deadlines

---

## 🚀 Future Enhancements

Possible features for future versions:
- Email notifications for low attendance/marks
- Student performance trends
- Parent/Guardian access
- Automated report generation
- Multi-class support
- File upload for assignments
- Bulk import/export functionality

---

## 📄 License

This project is provided as-is for educational purposes.

---

## 👨‍💻 Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify all dependencies are installed
3. Ensure Python version is 3.7 or higher
4. Check file permissions and directory structure

---

## 🙏 Acknowledgments

Built with:
- **Streamlit**: For the amazing web framework
- **SQLite**: For reliable database management
- **Pandas**: For data manipulation
- **NumPy**: For numerical operations

---

## 📞 Contact & Feedback

Have suggestions or found a bug? Feel free to reach out!

---

**Happy Teaching & Learning! 📚✨**
