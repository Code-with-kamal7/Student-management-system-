# ⚡ Quick Start Guide - Class Management System

## 5-Minute Setup

### Step 1: Prepare Your System
```bash
# Create project folder
mkdir class_management_system
cd class_management_system
```

### Step 2: Install Dependencies
```bash
# Install Python packages
pip install -r requirements.txt

# OR install individually
pip install streamlit pandas numpy
```

### Step 3: Run the Application
```bash
streamlit run app.py
```

The app opens automatically in your browser at `http://localhost:8501`

---

## 🔑 First Login

**Admin Default Credentials:**
- Username: `admin`
- Password: `admin123`

---

## 📋 Checklist

- [ ] Python 3.7+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `app.py` in your project folder
- [ ] Run `streamlit run app.py`
- [ ] Login with admin credentials
- [ ] Create your first student

---

## 🎯 Common Commands

```bash
# Run with specific port
streamlit run app.py --server.port 8502

# Run in headless mode
streamlit run app.py --logger.level=error

# Clear cache
streamlit cache clear

# Help
streamlit --help
```

---

## 📚 What You Get

✅ Complete student management system  
✅ Attendance tracking with percentage calculation  
✅ Marks management with analytics  
✅ Assignment tracking  
✅ Role-based access control  
✅ SQLite database  
✅ Secure password hashing  
✅ Admin and Student dashboards  
✅ Performance analytics  
✅ Low attendance alerts  

---

## 🚀 Next Steps

1. **Login as Admin** (username: admin, password: admin123)
2. **Add Your First Student** (Students → Add Student)
3. **Create Test Data** (Add some marks and attendance)
4. **Login as Student** (Use student credentials)
5. **Explore Student Dashboard**

---

## ⚠️ Important

- Change admin password after first login
- Backup `class_management.db` regularly
- Ensure Python is properly installed
- Run from the correct directory

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Port already in use | Use `streamlit run app.py --server.port 8502` |
| Database locked | Close all instances and restart |
| Cannot login | Check username/password spelling |

---

## 📞 Need Help?

1. Check README.md for detailed documentation
2. Verify all dependencies are installed
3. Ensure you're in the correct directory
4. Check Python version: `python --version`

---

**Ready to go! Happy teaching! 📚**
