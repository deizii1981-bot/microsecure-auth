# Microsecure Authentication System

A secure web-based authentication system demonstrating core cybersecurity principles including secure login, role-based access control (RBAC), brute-force protection, and dynamic forensic logging.

## Core Features
- **Secure Authentication:** Using Flask-Bcrypt for password hashing (no plain-text passwords stored) and Flask-Login for session management.
- **Brute Force Defense:** Tracks invalid login attempts and completely locks the user account after 3 failures.
- **Role-Based Access Control (RBAC):** Users are assigned roles (e.g. `admin` or `customer`). Admins have access to exclusive views protected by server-side decorators.
- **Forensic Activity Logging:** An internal system logs all sign-in behaviors (Success, Failed, Locked) complete with timestamps and IP records.

## Technology Stack
- **Backend:** Python 3.x, Flask
- **Database:** SQLite & Flask-SQLAlchemy (ORM)
- **Frontend:** HTML5, CSS3 (Vanilla Glassmorphism UI)

## Local Development Setup

Follow these steps to run the secure application locally:

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd microsecure_auth
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the environment:**
   - On Windows:
     ```bash
     .\venv\Scripts\Activate
     ```
   - On Mac/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Application:**
   ```bash
   python app.py
   ```
   > The application will automatically create the `database.db` file upon the first run.
   
6. **Access:**
   Navigate your web browser to `http://127.0.0.1:5000/`. Register a user named `admin` to automatically receive Administrator privileges for testing purposes!
