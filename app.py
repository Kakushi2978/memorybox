from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import re
from datetime import datetime
import io
import csv
import json
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    gender = db.Column(db.String(10))
    birthday = db.Column(db.Date)
    country = db.Column(db.String(100))
    agreed_to_terms = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Entry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('entries', lazy=True))

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_email'] = user.email
            flash('Login successful!', 'success')
            return redirect(url_for('memorybox'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        gender = request.form.get('gender')
        birthday_day = request.form.get('birthday_day')
        birthday_month = request.form.get('birthday_month')
        birthday_year = request.form.get('birthday_year')
        country = request.form.get('country')
        agreed_to_terms = request.form.get('agree_terms')
        
        # Validation
        errors = []
        
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered')
        
        # Check if passwords match
        if password != confirm_password:
            errors.append('Passwords do not match')
        
        # Check password strength
        if len(password) < 8:
            errors.append('Password must be at least 8 characters long')
        if not re.search(r"[A-Z]", password):
            errors.append('Password must contain at least one uppercase letter')
        if not re.search(r"[a-z]", password):
            errors.append('Password must contain at least one lowercase letter')
        if not re.search(r"[0-9]", password):
            errors.append('Password must contain at least one number')
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            errors.append('Password must contain at least one special character')
        
        # Check if terms are agreed to
        if not agreed_to_terms:
            errors.append('You must agree to the terms and conditions')
        
        # If there are errors, show them
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html')
        
        # Create birthday date object
        try:
            birthday = datetime(int(birthday_year), int(birthday_month), int(birthday_day))
        except:
            flash('Invalid date', 'error')
            return render_template('register.html')
        
        # Create new user
        hashed_password = generate_password_hash(password, method='sha256')
        new_user = User(
            email=email,
            password=hashed_password,
            gender=gender,
            birthday=birthday,
            country=country,
            agreed_to_terms=True if agreed_to_terms else False
        )
        
        db.session.add(new_user)
        db.session.commit()

        return render_template('register.html', show_success_modal=True)

    return render_template('register.html', show_success_modal=False)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user_email = session.get('user_email', 'User')

    # Import Entry model if not already imported
    from app import Entry

    # Calculate total entries
    total_entries = Entry.query.filter_by(user_id=user_id).count()

    # Calculate recent entries in last 7 days
    from datetime import datetime, timedelta
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_entries_count = Entry.query.filter(Entry.user_id==user_id, Entry.created_at >= seven_days_ago).count()

    # Placeholder for reminders count (assuming no reminders model yet)
    reminders_count = 0

    # Motivational quote (hardcoded for now)
    motivational_quote = "The palest ink is better than the best memory."

    quick_websites = [
        {
            "name": "Gmail",
            "url": "https://mail.google.com",
            "thumbnail": "https://ssl.gstatic.com/ui/v1/icons/mail/rfr/gmail.ico"
        },
        {
            "name": "YouTube",
            "url": "https://youtube.com",
            "thumbnail": "https://www.youtube.com/s/desktop/6a3a3a3a/img/favicon.ico"
        },
        {
            "name": "Facebook",
            "url": "https://facebook.com",
            "thumbnail": "https://static.xx.fbcdn.net/rsrc.php/yo/r/iRmz9lCMBD2.ico"
        },
        {
            "name": "WhatsApp",
            "url": "https://web.whatsapp.com",
            "thumbnail": "https://web.whatsapp.com/favicon.ico"
        },
        {
            "name": "Outlook",
            "url": "https://outlook.live.com",
            "thumbnail": "https://outlook.live.com/favicon.ico"
        },
        {
            "name": "Twitter",
            "url": "https://twitter.com",
            "thumbnail": "https://abs.twimg.com/favicons/twitter.ico"
        }
    ]

    return render_template('dashboard.html',
                           user_email=user_email,
                           total_entries=total_entries,
                           recent_entries_count=recent_entries_count,
                           reminders_count=reminders_count,
                           motivational_quote=motivational_quote,
                           quick_websites=quick_websites)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/memorybox', methods=['GET', 'POST'])
def memorybox():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            title = request.form.get('title')
            content = request.form.get('content')
            category = request.form.get('category')
            if not title or not content:
                flash('Title and content are required', 'error')
            else:
                new_entry = Entry(user_id=user_id, title=title, content=content, category=category)
                db.session.add(new_entry)
                db.session.commit()
                flash('Entry added successfully', 'success')
        elif action == 'edit':
            entry_id = request.form.get('entry_id')
            entry = Entry.query.filter_by(id=entry_id, user_id=user_id).first()
            if entry:
                entry.title = request.form.get('title')
                entry.content = request.form.get('content')
                entry.category = request.form.get('category')
                db.session.commit()
                flash('Entry updated successfully', 'success')
            else:
                flash('Entry not found', 'error')
        elif action == 'delete':
            entry_id = request.form.get('entry_id')
            entry = Entry.query.filter_by(id=entry_id, user_id=user_id).first()
            if entry:
                db.session.delete(entry)
                db.session.commit()
                flash('Entry deleted successfully', 'success')
            else:
                flash('Entry not found', 'error')

    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()
    total_entries = len(entries)

    return render_template('memorybox.html', entries=entries, total_entries=total_entries)

from flask import make_response
import csv
import io
import json
from fpdf import FPDF

@app.route('/export/pdf')
def export_pdf():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Memory Box Entries", ln=True, align='C')
    pdf.ln(10)

    for entry in entries:
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, entry.title, ln=True)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, entry.content)
        if entry.category:
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(0, 10, f"Category: {entry.category}", ln=True)
        pdf.ln(5)

    response = make_response(pdf.output(dest='S').encode('latin1'))
    response.headers.set('Content-Type', 'application/pdf')
    response.headers.set('Content-Disposition', 'attachment', filename='memorybox_entries.pdf')
    return response

@app.route('/export/json')
def export_json():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    entries_list = []
    for entry in entries:
        entries_list.append({
            'title': entry.title,
            'content': entry.content,
            'category': entry.category,
            'created_at': entry.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })

    response = make_response(json.dumps(entries_list, indent=4))
    response.headers.set('Content-Type', 'application/json')
    response.headers.set('Content-Disposition', 'attachment', filename='memorybox_entries.json')
    return response

@app.route('/export/csv')
def export_csv():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Title', 'Content', 'Category', 'Created At'])
    for entry in entries:
        cw.writerow([entry.title, entry.content, entry.category, entry.created_at.strftime('%Y-%m-%d %H:%M:%S')])

    response = make_response(si.getvalue())
    response.headers.set('Content-Type', 'text/csv')
    response.headers.set('Content-Disposition', 'attachment', filename='memorybox_entries.csv')
    return response

# Export entries as CSV
@app.route('/memorybox/export/csv')
def export_csv_memorybox():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Title', 'Content', 'Category', 'Created At'])
    for entry in entries:
        cw.writerow([entry.title, entry.content, entry.category or '', entry.created_at.strftime('%Y-%m-%d %H:%M')])

    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers["Content-Disposition"] = "attachment; filename=memorybox_entries.csv"
    return output

# Export entries as JSON
@app.route('/memorybox/export/json')
def export_json_memorybox():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    entries_list = []
    for entry in entries:
        entries_list.append({
            'title': entry.title,
            'content': entry.content,
            'category': entry.category or '',
            'created_at': entry.created_at.strftime('%Y-%m-%d %H:%M')
        })

    return jsonify(entries_list)

# Export entries as PDF
@app.route('/memorybox/export/pdf')
def export_pdf():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - inch

    p.setFont("Helvetica-Bold", 16)
    p.drawString(inch, y, "MemoryBox Entries")
    y -= 0.5 * inch

    p.setFont("Helvetica", 12)
    for entry in entries:
        if y < inch:
            p.showPage()
            y = height - inch
            p.setFont("Helvetica", 12)
        p.drawString(inch, y, f"Title: {entry.title}")
        y -= 14
        p.drawString(inch, y, f"Content: {entry.content}")
        y -= 14
        p.drawString(inch, y, f"Category: {entry.category or 'None'}")
        y -= 14
        p.drawString(inch, y, f"Created At: {entry.created_at.strftime('%Y-%m-%d %H:%M')}")
        y -= 28

    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="memorybox_entries.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

# Export entries as CSV
@app.route('/memorybox/export/csv')
def export_csv():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Title', 'Content', 'Category', 'Created At'])
    for entry in entries:
        cw.writerow([entry.title, entry.content, entry.category or '', entry.created_at.strftime('%Y-%m-%d %H:%M')])

    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=memorybox_entries.csv"
    output.headers["Content-type"] = "text/csv"
    return output

# Export entries as JSON
@app.route('/memorybox/export/json')
def export_json():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    entries_list = []
    for entry in entries:
        entries_list.append({
            'title': entry.title,
            'content': entry.content,
            'category': entry.category or '',
            'created_at': entry.created_at.strftime('%Y-%m-%d %H:%M')
        })

    return jsonify(entries_list)

# Export entries as PDF
@app.route('/memorybox/export/pdf')
def export_pdf():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    entries = Entry.query.filter_by(user_id=user_id).order_by(Entry.created_at.desc()).all()

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - inch

    p.setFont("Helvetica-Bold", 16)
    p.drawString(inch, y, "MemoryBox Entries")
    y -= 0.5 * inch

    p.setFont("Helvetica", 12)
    for entry in entries:
        if y < inch:
            p.showPage()
            y = height - inch
            p.setFont("Helvetica", 12)
        p.drawString(inch, y, f"Title: {entry.title}")
        y -= 14
        p.drawString(inch, y, f"Content: {entry.content}")
        y -= 14
        p.drawString(inch, y, f"Category: {entry.category or 'None'}")
        y -= 14
        p.drawString(inch, y, f"Created At: {entry.created_at.strftime('%Y-%m-%d %H:%M')}")
        y -= 28

    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="memorybox_entries.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
