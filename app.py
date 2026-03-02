import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from config.db_config import get_db_connection, init_db, DB_CONFIG, CREATE_TABLES_SQL
from functools import wraps
import mysql.connector

app = Flask(__name__)
app.secret_key = 'skill_exchange_secret_key'  # Set to something more secure in production

# Initialize database
def initialize():
    try:
        # Create database
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.commit()
        cursor.close()
        conn.close()

        # Create tables
        db_conn = get_db_connection()
        if db_conn:
            cursor = db_conn.cursor()
            for statement in CREATE_TABLES_SQL.strip().split(';'):
                if statement.strip():
                    cursor.execute(statement)
            db_conn.commit()
            cursor.close()
            db_conn.close()
    except Exception as e:
        print(f"Error during initialization: {str(e)}")

# Custom decorator to protect routes
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Public Routes ---

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        year = request.form['year']
        password = request.form['password']
        
        hashed_password = generate_password_hash(password)
        
        db_conn = get_db_connection()
        if db_conn:
            try:
                cursor = db_conn.cursor()
                cursor.execute(
                    "INSERT INTO users (name, email, department, year, password) VALUES (%s, %s, %s, %s, %s)",
                    (name, email, department, year, hashed_password)
                )
                db_conn.commit()
                flash("Registration successful! Please log in.", "success")
                return redirect(url_for('login'))
            except mysql.connector.Error as e:
                # Handle duplicate email error
                if e.errno == 1062:
                    flash("Email address already exists.", "danger")
                else:
                    flash(f"An error occurred: {str(e)}", "danger")
            finally:
                cursor.close()
                db_conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db_conn = get_db_connection()
        if db_conn:
            cursor = db_conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            cursor.close()
            db_conn.close()
            
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['user_email'] = user['email']
                flash(f"Welcome back, {user['name']}!", "success")
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid email or password.", "danger")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

@app.route('/browse')
def browse():
    search_query = request.args.get('search', '')
    category = request.args.get('category', '')
    
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        query = "SELECT s.*, u.name as owner_name FROM skills s JOIN users u ON s.user_id = u.id WHERE 1=1"
        params = []
        
        if search_query:
            query += " AND (s.skill_name LIKE %s OR s.description LIKE %s)"
            params.extend([f"%{search_query}%", f"%{search_query}%"])
            
        if category:
            query += " AND s.category = %s"
            params.append(category)
            
        query += " ORDER BY s.created_at DESC"
        cursor.execute(query, tuple(params))
        skills = cursor.fetchall()
        
        # Get distinct categories for filtering
        cursor.execute("SELECT DISTINCT category FROM skills")
        categories = [row['category'] for row in cursor.fetchall() if row['category']]
        
        cursor.close()
        db_conn.close()
        return render_template('browse_skills.html', skills=skills, categories=categories, search_query=search_query, current_category=category)
    return render_template('browse_skills.html', skills=[], categories=[], search_query=search_query)

@app.route('/announcements')
def announcements():
    search_query = request.args.get('search', '').strip()
    
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        query = """
            SELECT a.*, u.name as author_name, u.department as author_dept 
            FROM announcements a 
            JOIN users u ON a.user_id = u.id 
            WHERE 1=1
        """
        params = []
        if search_query:
            query += " AND (a.title LIKE %s OR a.content LIKE %s)"
            params.extend([f"%{search_query}%", f"%{search_query}%"])
            
        query += " ORDER BY a.created_at DESC"
        cursor.execute(query, tuple(params))
        announcements = cursor.fetchall()
        cursor.close()
        db_conn.close()
        return render_template('announcements.html', announcements=announcements, search_query=search_query)
    return render_template('announcements.html', announcements=[], search_query=search_query)

@app.route('/add-announcement', methods=['GET', 'POST'])
@login_required
def add_announcement():
    if request.method == 'POST':
        title = request.form['title'].strip()
        content = request.form['content'].strip()
        
        if not title or not content:
            flash("Title and content are required.", "danger")
            return redirect(url_for('add_announcement'))
            
        db_conn = get_db_connection()
        if db_conn:
            cursor = db_conn.cursor()
            cursor.execute(
                "INSERT INTO announcements (title, content, user_id) VALUES (%s, %s, %s)",
                (title, content, session['user_id'])
            )
            db_conn.commit()
            cursor.close()
            db_conn.close()
            flash("Announcement posted successfully!", "success")
            return redirect(url_for('announcements'))
            
    return render_template('add_announcement.html')

@app.route('/skill/<int:id>')
def skill_detail(id):
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, u.name as owner_name, u.email as owner_email, u.department as owner_dept, u.year as owner_year 
            FROM skills s JOIN users u ON s.user_id = u.id 
            WHERE s.id = %s
        """, (id,))
        skill = cursor.fetchone()
        
        # Check if current user already sent a request
        existing_request = None
        if 'user_id' in session and skill:
            cursor.execute("SELECT * FROM requests WHERE requester_id = %s AND skill_id = %s", (session['user_id'], id))
            existing_request = cursor.fetchone()
            
        cursor.close()
        db_conn.close()
        if skill:
            return render_template('skill_detail.html', skill=skill, existing_request=existing_request)
    flash("Skill not found.", "warning")
    return redirect(url_for('browse'))

# --- Protected Routes ---

@app.route('/dashboard')
@login_required
def dashboard():
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        
        # Get user's skills
        cursor.execute("SELECT * FROM skills WHERE user_id = %s ORDER BY created_at DESC", (session['user_id'],))
        my_skills = cursor.fetchall()
        
        # Get incoming requests for user's skills
        cursor.execute("""
            SELECT r.*, s.skill_name, u.name as requester_name, u.email as requester_email
            FROM requests r 
            JOIN skills s ON r.skill_id = s.id 
            JOIN users u ON r.requester_id = u.id
            WHERE s.user_id = %s
            ORDER BY r.created_at DESC
        """, (session['user_id'],))
        incoming_requests = cursor.fetchall()
        
        # Get outgoing requests sent by user
        cursor.execute("""
            SELECT r.*, s.skill_name, u.name as owner_name
            FROM requests r
            JOIN skills s ON r.skill_id = s.id
            JOIN users u ON s.user_id = u.id
            WHERE r.requester_id = %s
            ORDER BY r.created_at DESC
        """, (session['user_id'],))
        outgoing_requests = cursor.fetchall()
        
        cursor.close()
        db_conn.close()
        return render_template('dashboard.html', 
                             my_skills=my_skills, 
                             incoming_requests=incoming_requests, 
                             outgoing_requests=outgoing_requests)
    return redirect(url_for('home'))

@app.route('/add-skill', methods=['GET', 'POST'])
@login_required
def add_skill():
    if request.method == 'POST':
        skill_name = request.form['skill_name']
        category = request.form['category']
        level = request.form['level']
        description = request.form['description']
        availability = request.form['availability']
        
        db_conn = get_db_connection()
        if db_conn:
            cursor = db_conn.cursor()
            cursor.execute("""
                INSERT INTO skills (skill_name, category, level, description, availability, user_id) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (skill_name, category, level, description, availability, session['user_id']))
            db_conn.commit()
            cursor.close()
            db_conn.close()
            flash("Skill added successfully!", "success")
            return redirect(url_for('dashboard'))
    return render_template('add_skill.html')

@app.route('/add-learning')
@login_required
def add_learning():
    # Render the added learning page for exploration
    return render_template('add_learning.html')

@app.route('/send-request/<int:skill_id>', methods=['POST'])
@login_required
def send_request(skill_id):
    message = request.form.get('message', 'Hi! I am interested in learning this skill from you.')
    
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        
        # Check if user owns the skill
        cursor.execute("SELECT user_id FROM skills WHERE id = %s", (skill_id,))
        skill = cursor.fetchone()
        if skill and skill['user_id'] == session['user_id']:
            flash("You cannot request your own skill.", "danger")
            return redirect(url_for('skill_detail', id=skill_id))
            
        # Check for duplicate request
        cursor.execute("SELECT * FROM requests WHERE requester_id = %s AND skill_id = %s", (session['user_id'], skill_id))
        if cursor.fetchone():
            flash("You have already sent a request for this skill.", "warning")
            return redirect(url_for('skill_detail', id=skill_id))
            
        # Send request
        cursor.execute("INSERT INTO requests (requester_id, skill_id, message) VALUES (%s, %s, %s)",
                       (session['user_id'], skill_id, message))
        db_conn.commit()
        cursor.close()
        db_conn.close()
        flash("Request sent successfully!", "success")
        return redirect(url_for('dashboard'))
    return redirect(url_for('browse'))

@app.route('/my-requests')
@login_required
def my_requests():
    # Similar to dashboard, focused on summary
    return redirect(url_for('dashboard'))

@app.route('/messages')
@login_required
def messages():
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        # Get conversations where user is either requester or skill owner
        query = """
            SELECT c.id, s.skill_name, c.created_at,
                   u1.name as requester_name, u2.name as owner_name,
                   IF(r.requester_id = %s, u2.name, u1.name) as other_user_name,
                   (SELECT message FROM messages WHERE conversation_id = c.id ORDER BY created_at DESC LIMIT 1) as last_message
            FROM conversations c
            JOIN requests r ON c.request_id = r.id
            JOIN skills s ON r.skill_id = s.id
            JOIN users u1 ON r.requester_id = u1.id
            JOIN users u2 ON s.user_id = u2.id
            WHERE r.requester_id = %s OR s.user_id = %s
            ORDER BY (SELECT created_at FROM messages WHERE conversation_id = c.id ORDER BY created_at DESC LIMIT 1) DESC, c.created_at DESC
        """
        cursor.execute(query, (session['user_id'], session['user_id'], session['user_id']))
        conversations = cursor.fetchall()
        cursor.close()
        db_conn.close()
        return render_template('messages.html', conversations=conversations)
    return redirect(url_for('dashboard'))

@app.route('/chat/<int:conversation_id>', methods=['GET', 'POST'])
@login_required
def chat(conversation_id):
    db_conn = get_db_connection()
    if not db_conn:
        return redirect(url_for('dashboard'))
        
    cursor = db_conn.cursor(dictionary=True)
    
    # Security: Verify user is part of the conversation
    cursor.execute("""
        SELECT c.*, r.requester_id, s.user_id as owner_id, s.skill_name,
               u1.name as requester_name, u1.email as requester_email,
               u2.name as owner_name, u2.email as owner_email
        FROM conversations c
        JOIN requests r ON c.request_id = r.id
        JOIN skills s ON r.skill_id = s.id
        JOIN users u1 ON r.requester_id = u1.id
        JOIN users u2 ON s.user_id = u2.id
        WHERE c.id = %s AND (r.requester_id = %s OR s.user_id = %s)
    """, (conversation_id, session['user_id'], session['user_id']))
    
    conv = cursor.fetchone()
    if not conv:
        cursor.close()
        db_conn.close()
        flash("Unauthorized access to chat.", "danger")
        return redirect(url_for('messages'))
        
    if request.method == 'POST':
        message_text = request.form.get('message', '').strip()
        if message_text:
            cursor.execute(
                "INSERT INTO messages (conversation_id, sender_id, message) VALUES (%s, %s, %s)",
                (conversation_id, session['user_id'], message_text)
            )
            db_conn.commit()
            return redirect(url_for('chat', conversation_id=conversation_id))
            
    # GET: Fetch messages
    cursor.execute("SELECT * FROM messages WHERE conversation_id = %s ORDER BY created_at ASC", (conversation_id,))
    messages = cursor.fetchall()
    
    # Identify the other user
    if conv['requester_id'] == session['user_id']:
        other_user = {'name': conv['owner_name'], 'email': conv['owner_email']}
    else:
        other_user = {'name': conv['requester_name'], 'email': conv['requester_email']}
        
    skill = {'skill_name': conv['skill_name']}
    
    cursor.close()
    db_conn.close()
    return render_template('chat.html', 
                         messages=messages, 
                         conversation_id=conversation_id, 
                         other_user=other_user,
                         skill=skill)

@app.route('/start-chat/<int:request_id>', methods=['POST'])
@login_required
def start_chat(request_id):
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        # Verify request exists, is accepted, and user is part of it
        cursor.execute("""
            SELECT r.*, s.user_id as owner_id 
            FROM requests r 
            JOIN skills s ON r.skill_id = s.id 
            WHERE r.id = %s AND r.status = 'accepted' AND (r.requester_id = %s OR s.user_id = %s)
        """, (request_id, session['user_id'], session['user_id']))
        
        req = cursor.fetchone()
        if req:
            # Check if conversation already exists
            cursor.execute("SELECT id FROM conversations WHERE request_id = %s", (request_id,))
            conv = cursor.fetchone()
            if conv:
                conversation_id = conv['id']
            else:
                # Create conversation
                cursor.execute("INSERT INTO conversations (request_id) VALUES (%s)", (request_id,))
                db_conn.commit()
                conversation_id = cursor.lastrowid
                
            cursor.close()
            db_conn.close()
            return redirect(url_for('chat', conversation_id=conversation_id))
            
        cursor.close()
        db_conn.close()
        flash("Cannot start chat for this request.", "warning")
    return redirect(url_for('dashboard'))

@app.route('/accept/<int:request_id>', methods=['POST'])
@login_required
def accept_request(request_id):
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        # Security Check: Ensure skill owner is accepting
        cursor.execute("""
            SELECT r.* FROM requests r 
            JOIN skills s ON r.skill_id = s.id 
            WHERE r.id = %s AND s.user_id = %s
        """, (request_id, session['user_id']))
        if cursor.fetchone():
            cursor.execute("UPDATE requests SET status = 'accepted' WHERE id = %s", (request_id,))
            # Auto-create conversation when accepted
            cursor.execute("INSERT IGNORE INTO conversations (request_id) VALUES (%s)", (request_id,))
            db_conn.commit()
            flash("Request accepted! A private chat room has been created.", "success")
        else:
            flash("Unauthorized action.", "danger")
        cursor.close()
        db_conn.close()
    return redirect(url_for('dashboard'))

@app.route('/reject/<int:request_id>', methods=['POST'])
@login_required
def reject_request(request_id):
    db_conn = get_db_connection()
    if db_conn:
        cursor = db_conn.cursor(dictionary=True)
        # Security Check: Ensure skill owner is rejecting
        cursor.execute("""
            SELECT r.* FROM requests r 
            JOIN skills s ON r.skill_id = s.id 
            WHERE r.id = %s AND s.user_id = %s
        """, (request_id, session['user_id']))
        if cursor.fetchone():
            cursor.execute("UPDATE requests SET status = 'rejected' WHERE id = %s", (request_id,))
            db_conn.commit()
            flash("Request rejected.", "info")
        else:
            flash("Unauthorized action.", "danger")
        cursor.close()
        db_conn.close()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    initialize()
    app.run(debug=True)
