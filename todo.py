from flask import Flask, request, jsonify, render_template, url_for, redirect, session
import sqlite3
import json
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "your_secret_key_here_change_in_production"

def init_db():
    conn = sqlite3.connect('todo.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tasks table with new professional features
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task TEXT NOT NULL,
            category TEXT DEFAULT 'other',
            priority TEXT DEFAULT 'medium',
            due_date DATE,
            status TEXT DEFAULT 'todo',
            subtasks TEXT DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('todo.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT id, username FROM users WHERE username = ? AND password = ?", (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for("home"))
        else:
            return "Invalid credentials", 401
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if not username or not password:
            return "Username and password are required", 400
        
        conn = get_db_connection()
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists", 400
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('todo.html')

@app.route('/add', methods=['POST'])
def add_task():
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    conn = None
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('task') or not data.get('category'):
            return jsonify({"error": "Task and category are required"}), 400
        
        # Prepare task data
        task_data = {
            'user_id': session['user_id'],
            'task': data['task'],
            'category': data.get('category', 'other'),
            'priority': data.get('priority', 'medium'),
            'due_date': data.get('dueDate') if data.get('dueDate') else None,
            'status': data.get('status', 'todo'),
            'subtasks': json.dumps(data.get('subtasks', [])),
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''
            INSERT INTO tasks (user_id, task, category, priority, due_date, status, subtasks, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            task_data['user_id'], task_data['task'], task_data['category'], 
            task_data['priority'], task_data['due_date'], task_data['status'],
            task_data['subtasks'], task_data['created_at'], task_data['updated_at']
        ))
        
        conn.commit()
        task_id = c.lastrowid
        
        return jsonify({"message": "Task added successfully!", "id": task_id})
        
    except Exception as e:
        return jsonify({"error": f"Error adding task: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/tasks')
def get_tasks():
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    conn = None
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''
            SELECT id, task, category, priority, due_date, status, subtasks, created_at, updated_at
            FROM tasks 
            WHERE user_id = ?
            ORDER BY 
                CASE priority 
                    WHEN 'high' THEN 1 
                    WHEN 'medium' THEN 2 
                    WHEN 'low' THEN 3 
                END,
                created_at DESC
        ''', (session['user_id'],))
        
        tasks = []
        for row in c.fetchall():
            task = {
                'id': row['id'],
                'task': row['task'],
                'category': row['category'],
                'priority': row['priority'],
                'dueDate': row['due_date'],
                'status': row['status'],
                'subtasks': json.loads(row['subtasks']) if row['subtasks'] else [],
                'createdAt': row['created_at'],
                'updatedAt': row['updated_at']
            }
            tasks.append(task)
        
        return jsonify(tasks)
        
    except Exception as e:
        return jsonify({"error": f"Error loading tasks: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/delete/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    conn = None
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Verify task belongs to user
        c.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        task = c.fetchone()
        
        if not task:
            return jsonify({"error": "Task not found or access denied"}), 404
        
        c.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        conn.commit()
        
        return jsonify({"message": "Task deleted successfully"})
        
    except Exception as e:
        return jsonify({"error": f"Error deleting task: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/edit/<int:task_id>', methods=['PUT'])
def edit_task(task_id):
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    conn = None
    try:
        data = request.get_json()
        conn = get_db_connection()
        c = conn.cursor()
        
        # Verify task belongs to user
        c.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        task = c.fetchone()
        
        if not task:
            return jsonify({"error": "Task not found or access denied"}), 404
        
        # Build update query dynamically based on what's provided
        update_fields = []
        update_values = []
        
        if 'new_task' in data:
            update_fields.append("task = ?")
            update_values.append(data['new_task'])
        
        if 'status' in data:
            update_fields.append("status = ?")
            update_values.append(data['status'])
        
        if 'category' in data:
            update_fields.append("category = ?")
            update_values.append(data['category'])
        
        if 'priority' in data:
            update_fields.append("priority = ?")
            update_values.append(data['priority'])
        
        if 'dueDate' in data:
            update_fields.append("due_date = ?")
            update_values.append(data['dueDate'] if data['dueDate'] else None)
        
        if 'subtasks' in data:
            update_fields.append("subtasks = ?")
            update_values.append(json.dumps(data['subtasks']))
        
        if 'toggleSubtask' in data:
            # Handle subtask toggle
            c.execute("SELECT subtasks FROM tasks WHERE id = ?", (task_id,))
            current_subtasks = json.loads(c.fetchone()['subtasks'])
            
            # Find and toggle the specific subtask
            for subtask in current_subtasks:
                if subtask['id'] == data['toggleSubtask']:
                    subtask['completed'] = not subtask['completed']
                    break
            
            update_fields.append("subtasks = ?")
            update_values.append(json.dumps(current_subtasks))
        
        # Always update the updated_at timestamp
        update_fields.append("updated_at = ?")
        update_values.append(datetime.now().isoformat())
        
        if update_fields:
            update_values.append(task_id)
            update_values.append(session['user_id'])
            
            query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id = ? AND user_id = ?"
            c.execute(query, update_values)
            conn.commit()
        
        return jsonify({"message": "Task updated successfully"})
        
    except Exception as e:
        return jsonify({"error": f"Error updating task: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/tasks/stats')
def get_task_stats():
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    conn = None
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Get total tasks
        c.execute("SELECT COUNT(*) as total FROM tasks WHERE user_id = ?", (session['user_id'],))
        total = c.fetchone()['total']
        
        # Get completed tasks
        c.execute("SELECT COUNT(*) as completed FROM tasks WHERE user_id = ? AND status = 'done'", (session['user_id'],))
        completed = c.fetchone()['completed']
        
        # Get overdue tasks
        c.execute('''
            SELECT COUNT(*) as overdue FROM tasks 
            WHERE user_id = ? AND due_date < date('now') AND status != 'done'
        ''', (session['user_id'],))
        overdue = c.fetchone()['overdue']
        
        # Get pending tasks
        pending = total - completed
        
        return jsonify({
            'total': total,
            'completed': completed,
            'pending': pending,
            'overdue': overdue
        })
        
    except Exception as e:
        return jsonify({"error": f"Error loading stats: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/tasks/search')
def search_tasks():
    if 'user_id' not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    query = request.args.get('q', '').strip()
    if not query:
        return get_tasks()
    
    conn = None
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''
            SELECT id, task, category, priority, due_date, status, subtasks, created_at, updated_at
            FROM tasks 
            WHERE user_id = ? AND (
                task LIKE ? OR 
                category LIKE ? OR 
                priority LIKE ?
            )
            ORDER BY 
                CASE priority 
                    WHEN 'high' THEN 1 
                    WHEN 'medium' THEN 2 
                    WHEN 'low' THEN 3 
                END,
                created_at DESC
        ''', (session['user_id'], f'%{query}%', f'%{query}%', f'%{query}%'))
        
        tasks = []
        for row in c.fetchall():
            task = {
                'id': row['id'],
                'task': row['task'],
                'category': row['category'],
                'priority': row['priority'],
                'dueDate': row['due_date'],
                'status': row['status'],
                'subtasks': json.loads(row['subtasks']) if row['subtasks'] else [],
                'createdAt': row['created_at'],
                'updatedAt': row['updated_at']
            }
            tasks.append(task)
        
        return jsonify(tasks)
        
    except Exception as e:
        return jsonify({"error": f"Error searching tasks: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
