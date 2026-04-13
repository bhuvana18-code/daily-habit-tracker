from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import date

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///habits.db'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ------------------ MODELS ------------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)

class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class Checkin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habit.id'))
    date = db.Column(db.Date, default=date.today)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ------------------ ROUTES ------------------

@app.route('/')
@login_required
def dashboard():
    habits = Habit.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', habits=habits)

# ADD HABIT
@app.route('/add', methods=['POST'])
@login_required
def add():
    name = request.form.get('habit')
    new_habit = Habit(name=name, user_id=current_user.id)
    db.session.add(new_habit)
    db.session.commit()
    return redirect(url_for('dashboard'))

# CHECK-IN
@app.route('/checkin/<int:habit_id>')
@login_required
def checkin(habit_id):
    check = Checkin(habit_id=habit_id)
    db.session.add(check)
    db.session.commit()
    return redirect(url_for('dashboard'))

# 🔥 ANALYTICS (FULL FIXED)
@app.route('/analytics')
@login_required
def analytics():
    habits = Habit.query.filter_by(user_id=current_user.id).all()

    habit_names = []
    completion_counts = []

    for habit in habits:
        count = Checkin.query.filter_by(habit_id=habit.id).count()
        
        habit_names.append(habit.name if habit.name else "Unknown")
        completion_counts.append(count if count else 0)

    total_checkins = sum(completion_counts)

    return render_template(
        'analytics.html',
        habit_names=habit_names,
        completion_counts=completion_counts,
        total_checkins=total_checkins,
        total_habits=len(habits)
    )
# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        user = User.query.filter_by(username=username).first()

        if not user:
            user = User(username=username)
            db.session.add(user)
            db.session.commit()

        login_user(user)
        return redirect(url_for('dashboard'))

    return render_template('login.html')

# LOGOUT
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ------------------ RUN ------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)