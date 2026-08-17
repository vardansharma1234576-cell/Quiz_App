# Fullstack Authentication & Exam Management System

A robust, premium-designed fullstack web application built with **FastAPI** on the backend and **Vanilla HTML/CSS/JS** on the frontend. The system supports full role-based access control (RBAC) with three distinct user roles: **Student**, **Examiner**, and **Admin**. 

## 🏗️ Technical Architecture

### Backend Stack
- **Framework**: FastAPI (Python) - *Chosen for high performance, automatic OpenAPI documentation, and asynchronous capabilities.*
- **Database**: SQLite - *Lightweight local database.*
- **ORM**: SQLAlchemy - *Used for defining models and interacting with the database.*
- **Authentication**: JWT (JSON Web Tokens) stored securely in **HTTP-only Cookies**.
- **Password Hashing**: `passlib` with `bcrypt`.

### Frontend Stack
- **Structure**: Semantic HTML5.
- **Styling**: Vanilla CSS3 - *Custom premium glassmorphism design system without reliance on external CSS frameworks (like Bootstrap or Tailwind). Uses CSS Grid/Flexbox and CSS variables for theming.*
- **Interactivity**: Vanilla JavaScript (ES6+) - *Uses modern `fetch` API for async backend communication and DOM manipulation.*

---

## 📂 Project Structure

```text
fullstack-auth-app/
├── app/                        # Backend Application Package
│   ├── __init__.py
│   ├── auth.py                 # JWT token generation, cookie handling, RBAC dependencies
│   ├── config.py               # Application configurations (Secret Keys, DB URL)
│   ├── database.py             # SQLAlchemy engine and session factory
│   ├── main.py                 # FastAPI application entry point & static file routing
│   ├── models.py               # SQLAlchemy Database Models (Tables)
│   ├── schemas.py              # Pydantic Models for Request/Response validation
│   └── routers/                # API Endpoints
│       ├── attempts.py         # Exam attempt lifecycle (start, submit, results, history)
│       ├── auth.py             # Login, Register, Logout endpoints
│       ├── exams.py            # CRUD operations for Exams & Questions
│       ├── stats.py            # Global statistics for the Admin dashboard
│       └── users.py            # User management for Admins
├── static/                     # Frontend Static Files
│   ├── css/
│   │   └── style.css           # Global glassmorphism design system
│   ├── js/
│   │   └── app.js              # Global frontend logic (auth checks, toast notifications)
│   ├── admin.html              # Admin Dashboard
│   ├── dashboard.html          # (Deprecated) Old user dashboard, replaced by role-specific dashboards
│   ├── examiner.html           # Examiner Dashboard
│   ├── index.html              # Public Landing Page
│   ├── login.html              # Login Page
│   ├── register.html           # Registration Page
│   ├── result.html             # Exam Results Screen
│   ├── student.html            # Student Dashboard
│   └── take_exam.html          # Live Examination Interface
├── app.db                      # SQLite Database File
├── requirements.txt            # Python dependencies
└── README.md                   # Project Documentation
```

---

## 👥 Role-Based Access Control (RBAC)

The system utilizes JWT claims and database lookups to enforce strict role-based access.

### 1. Student (Default Role)
- **Dashboard**: `student.html`
- **Capabilities**:
  - View list of available exams.
  - Start an exam (Creates a new `ExamAttempt`).
  - View live questions and submit answers.
  - Cannot retake an exam once submitted (enforced by frontend UI and backend validation).
  - View personal historical exam results and dynamically computed percentages.

### 2. Examiner
- **Dashboard**: `examiner.html`
- **Capabilities**:
  - Create, edit, and delete Exams.
  - Add, edit, and delete Multiple Choice Questions (MCQs) for their exams.
  - View a global table of all Student Attempts and their scores.

### 3. Admin
- **Dashboard**: `admin.html`
- **Capabilities**:
  - View global system statistics (Total Users, Exams, Attempts).
  - Modify user roles (Promote a Student to Examiner or Admin).
  - Delete any user account.
  - Delete any exam (Bypasses ownership constraints).
  - **Danger Zone**: Wipe all historical exam attempts and answers across the entire system.

---

## 🗄️ Database Schema (SQLAlchemy Models)

1. **User**: `id`, `username`, `email`, `hashed_password`, `role`, `created_at`
2. **Exam**: `id`, `title`, `description`, `time_limit_minutes`, `creator_id`
3. **Question**: `id`, `exam_id`, `question_text`, `option_a`, `option_b`, `option_c`, `option_d`, `correct_option`, `marks`
4. **ExamAttempt**: `id`, `student_id`, `exam_id`, `start_time`, `end_time`, `status`, `score`
   - *Note: Deleting an Exam cascades and removes orphaned Attempts and Questions.*
5. **StudentAnswer**: `id`, `attempt_id`, `question_id`, `selected_option`

---

## 🚀 How to Run the Server

1. **Install Requirements**:
   Make sure you have Python installed, then install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Uvicorn Server**:
   Execute the following command from the root of the project:
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```

3. **Access the Application**:
   Open your browser and navigate to: `http://127.0.0.1:8000/`

---

## 🎨 Design System

The frontend utilizes a custom "Glassmorphism" design.
- **Color Palette**: Deep Navy background with Electric Purple to Blue gradient accents.
- **Glass Effect**: Achieved using `rgba(255, 255, 255, 0.05)` backgrounds with `backdrop-filter: blur(20px)`.
- **Animations**: CSS `@keyframes` are used for floating background orbs and smooth Toast notification slide-ins. 
- **Forms**: Premium floating labels, rounded inputs with focus glows, and dynamic password strength indicators.
