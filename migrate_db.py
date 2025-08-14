#!/usr/bin/env python3
"""
Database Migration Script for Laisur Todo App
This script will migrate your existing database to support the new professional features.
"""

import sqlite3
import os
from datetime import datetime

def backup_database():
    """Create a backup of the existing database"""
    if os.path.exists('todo.db'):
        backup_name = f'todo_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        os.system(f'cp todo.db {backup_name}')
        print(f"✅ Database backed up as: {backup_name}")
        return True
    return False

def migrate_database():
    """Migrate the database to the new structure"""
    try:
        conn = sqlite3.connect('todo.db')
        c = conn.cursor()
        
        print("🔄 Starting database migration...")
        
        # Check if migration is needed
        c.execute("PRAGMA table_info(tasks)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'category' in columns and 'priority' in columns:
            print("✅ Database is already migrated!")
            conn.close()
            return
        
        print("📋 Migrating tasks table...")
        
        # Create new tasks table with all features
        c.execute('''
            CREATE TABLE IF NOT EXISTS tasks_new (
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
        
        # Migrate existing data
        if 'user_id' in columns:
            # New structure already exists
            c.execute('''
                INSERT INTO tasks_new (id, user_id, task, category, priority, due_date, status, subtasks, created_at, updated_at)
                SELECT id, user_id, task, 'other', 'medium', NULL, 'todo', '[]', 
                       COALESCE(created_at, CURRENT_TIMESTAMP), CURRENT_TIMESTAMP
                FROM tasks
            ''')
        else:
            # Old structure - need to handle user field
            c.execute('''
                INSERT INTO tasks_new (id, user_id, task, category, priority, due_date, status, subtasks, created_at, updated_at)
                SELECT id, 
                       CASE 
                           WHEN user IS NOT NULL AND user != '' THEN 
                               (SELECT id FROM users WHERE username = user LIMIT 1)
                           ELSE 1
                       END as user_id,
                       task, 'other', 'medium', NULL, 'todo', '[]', 
                       CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
                FROM tasks
            ''')
        
        # Drop old table and rename new one
        c.execute('DROP TABLE tasks')
        c.execute('ALTER TABLE tasks_new RENAME TO tasks')
        
        # Update users table if needed
        c.execute("PRAGMA table_info(users)")
        user_columns = [column[1] for column in c.fetchall()]
        
        if 'created_at' not in user_columns:
            print("👥 Updating users table...")
            c.execute('ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
        
        conn.commit()
        conn.close()
        
        print("✅ Database migration completed successfully!")
        print("🎉 Your todo app now supports all professional features!")
        
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        print("🔧 Please check the error and try again, or restore from backup.")
        conn.close()

def main():
    """Main migration function"""
    print("🚀 Laisur Todo Database Migration Tool")
    print("=" * 50)
    
    # Check if database exists
    if not os.path.exists('todo.db'):
        print("❌ No database found. Please run the app first to create the database.")
        return
    
    # Create backup
    if not backup_database():
        print("❌ Failed to create backup. Migration aborted.")
        return
    
    # Confirm migration
    response = input("⚠️  This will modify your database. Continue? (y/N): ")
    if response.lower() != 'y':
        print("❌ Migration cancelled.")
        return
    
    # Perform migration
    migrate_database()

if __name__ == "__main__":
    main() 