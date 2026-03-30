import os
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, request, flash, abort
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from functools import wraps
from models import db, User, ActivityLog

# Load local environment variables if available
load_dotenv()

app = Flask(__name__)
# Configurations
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-key-for-dev')

# Ensure Heroku / Supabase style formatting is parsed correctly by SQLAlchemy
db_url = os.environ.get('DATABASE_URL', 'sqlite:///database.db')
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
    
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Extensions
db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Helper decorator for RBAC (Requires 'admin' role)
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403) # Forbidden
        return f(*args, **kwargs)
    return decorated_function

# Helper for Logging
def log_activity(action, user_id=None):
    ip_addr = request.remote_addr
    new_log = ActivityLog(user_id=user_id, action=action, ip_address=ip_addr)
    db.session.add(new_log)
    db.session.commit()

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# --- ROUTES ---

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Validation
        if not username or not password:
            flash('Please fill in all fields.', 'danger')
            return redirect(url_for('register'))
            
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'warning')
            return redirect(url_for('register'))
            
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        # Auto-assign admin if they use 'admin' exact name (for testing logic)
        role = 'admin' if username.lower() == 'admin' else 'customer'
        
        new_user = User(username=username, password_hash=hashed_pw, role=role)
        db.session.add(new_user)
        db.session.commit()
        
        log_activity("USER_REGISTERED", user_id=new_user.id)
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if not user:
            log_activity(f"LOGIN_FAILED_UNKNOWN_USER ({username})")
            flash('Login Unsuccessful. Please check username and password.', 'danger')
            return redirect(url_for('login'))
            
        # Brute Force Check
        if user.is_locked:
            log_activity("BLOCKED_LOGIN_ATTEMPT", user_id=user.id)
            flash('Your account has been locked due to too many failed login attempts.', 'danger')
            return redirect(url_for('login'))
            
        if bcrypt.check_password_hash(user.password_hash, password):
            # Success
            user.failed_attempts = 0 # reset attempts
            db.session.commit()
            
            login_user(user, remember=False)
            log_activity("LOGIN_SUCCESS", user_id=user.id)
            return redirect(url_for('dashboard'))
        else:
            # Login Failed
            user.failed_attempts += 1
            if user.failed_attempts >= 3:
                user.is_locked = True
                log_activity("ACCOUNT_LOCKED", user_id=user.id)
                db.session.commit()
                flash('Account locked due to 3 failed attempts.', 'danger')
            else:
                log_activity("LOGIN_FAILED", user_id=user.id)
                db.session.commit()
                flash(f'Login Unsuccessful. {3 - user.failed_attempts} attempts remaining.', 'warning')
                
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    log_activity("LOGOUT", user_id=current_user.id)
    logout_user()
    return redirect(url_for('login'))

@app.route('/logs')
@admin_required
def logs():
    # Fetch all logs in descending order
    all_logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template('logs.html', logs=all_logs)


if __name__ == '__main__':
    # Initialize the database file if it doesn't exist
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
