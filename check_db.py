#!/usr/bin/env python3
"""
Database Diagnostic Script for Laisur Todo App
This script will check the current database structure and help fix issues.
"""

import sqlite3
import os

def check_database():
    """Check the current database structure"""
    if not os.path.exists('todo.db'):
        print("❌ No database file found!")
        return False
    
    print("🔍 Checking current database structure...")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('todo.db')
        c = conn.cursor()
        
        # Check tables
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = c.fetchall()
        print(f"📋 Tables found: {[table[0] for table in tables]}")
        
        # Check users table structure
        if ('users',) in tables:
            print("\n👥 Users table structure:")
            c.execute("PRAGMA table_info(users)")
            columns = c.fetchall()
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
        else:
            print("\n❌ Users table not found!")
        
        # Check tasks table structure
        if ('tasks',) in tables:
            print("\n📝 Tasks table structure:")
            c.execute("PRAGMA table_info(tasks)")
            columns = c.fetchall()
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
        else:
            print("\n❌ Tasks table not found!")
        
        # Check if there's data
        if ('tasks',) in tables:
            c.execute("SELECT COUNT(*) FROM tasks")
            task_count = c.fetchone()[0]
            print(f"\n📊 Tasks count: {task_count}")
            
            if task_count > 0:
                c.execute("SELECT * FROM tasks LIMIT 1")
                sample_task = c.fetchone()
                print(f"📋 Sample task: {sample_task}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error checking database: {str(e)}")
        return False

def fix_database():
    """Fix the database structure"""
    print("\n🔧 Fixing database structure...")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('todo.db')
        c = conn.cursor()
        
        # Check current tasks table structure
        c.execute("PRAGMA table_info(tasks)")
        columns = [col[1] for col in c.fetchall()]
        
        print(f"Current columns: {columns}")
        
        # Add missing columns
        if 'user_id' not in columns:
            print("➕ Adding user_id column...")
            c.execute('ALTER TABLE tasks ADD COLUMN user_id INTEGER')
        
        if 'category' not in columns:
            print("➕ Adding category column...")
            c.execute('ALTER TABLE tasks ADD COLUMN category TEXT DEFAULT "other"')
        
        if 'priority' not in columns:
            print("➕ Adding priority column...")
            c.execute('ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT "medium"')
        
        if 'due_date' not in columns:
            print("➕ Adding due_date column...")
            c.execute('ALTER TABLE tasks ADD COLUMN due_date DATE')
        
        if 'status' not in columns:
            print("➕ Adding status column...")
            c.execute('ALTER TABLE tasks ADD COLUMN status TEXT DEFAULT "todo"')
        
        if 'subtasks' not in columns:
            print("➕ Adding subtasks column...")
            c.execute('ALTER TABLE tasks ADD COLUMN subtasks TEXT DEFAULT "[]"')
        
        if 'created_at' not in columns:
            print("➕ Adding created_at column...")
            c.execute('ALTER TABLE tasks ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
        
        if 'updated_at' not in columns:
            print("➕ Adding updated_at column...")
            c.execute('ALTER TABLE tasks ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
        
        # Update existing tasks to have user_id = 1
        print("🔄 Updating existing tasks...")
        c.execute('UPDATE tasks SET user_id = 1 WHERE user_id IS NULL')
        
        # Commit changes
        conn.commit()
        conn.close()
        
        print("✅ Database structure fixed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing database: {str(e)}")
        return False

def main():
    """Main function"""
    print("🚀 Laisur Todo Database Diagnostic & Fix Tool")
    print("=" * 60)
    
    # Check current state
    if not check_database():
        return
    
    # Ask user if they want to fix
    response = input("\n❓ Do you want to fix the database structure? (y/N): ")
    if response.lower() == 'y':
        if fix_database():
            print("\n🎉 Database fixed! You can now restart your app.")
            print("💡 Run: python todo.py")
        else:
            print("\n❌ Failed to fix database. Please check the error above.")
    else:
        print("\n❌ Database not fixed. You'll need to fix it manually.")

if __name__ == "__main__":
    main() 