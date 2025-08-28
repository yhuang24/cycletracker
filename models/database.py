"""
Database models for CycleTracker application
"""

import sqlite3
from datetime import datetime, date
from typing import List, Tuple, Optional
import os

class DatabaseManager:
    def __init__(self, db_path: str = "cycletracker.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subscription_type TEXT DEFAULT 'free',
                subscription_expiry TIMESTAMP
            )
        ''')
        
        # Create cycles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cycles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                notes TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Create daily notes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                note_date DATE NOT NULL,
                flow_level INTEGER, -- 1-3 (light, medium, heavy)
                mood TEXT,
                symptoms TEXT,
                sexual_activity BOOLEAN DEFAULT 0,
                notes TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, username: str, email: str, password_hash: str) -> Optional[int]:
        """Add a new user to the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            return None  # User already exists
    
    def get_user_by_credentials(self, username: str, password_hash: str) -> Optional[Tuple]:
        """Get user by username and password"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, subscription_type, subscription_expiry
            FROM users
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        user = cursor.fetchone()
        conn.close()
        return user
    
    def add_cycle(self, user_id: int, start_date: date, end_date: date, notes: str = "") -> bool:
        """Add a menstrual cycle entry"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO cycles (user_id, start_date, end_date, notes)
                VALUES (?, ?, ?, ?)
            ''', (user_id, start_date, end_date, notes))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_user_cycles(self, user_id: int) -> List[Tuple]:
        """Get all cycles for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, start_date, end_date, notes
            FROM cycles
            WHERE user_id = ?
            ORDER BY start_date DESC
        ''', (user_id,))
        
        cycles = cursor.fetchall()
        conn.close()
        return cycles
    
    def add_daily_note(self, user_id: int, note_date: date, flow_level: int = None,
                      mood: str = None, symptoms: str = None, sexual_activity: bool = False,
                      notes: str = None) -> bool:
        """Add a daily note entry"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO daily_notes (user_id, note_date, flow_level, mood, symptoms, sexual_activity, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, note_date, flow_level, mood, symptoms, sexual_activity, notes))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_daily_notes(self, user_id: int, start_date: date, end_date: date) -> List[Tuple]:
        """Get daily notes for a date range"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT note_date, flow_level, mood, symptoms, sexual_activity, notes
            FROM daily_notes
            WHERE user_id = ? AND note_date BETWEEN ? AND ?
            ORDER BY note_date
        ''', (user_id, start_date, end_date))
        
        notes = cursor.fetchall()
        conn.close()
        return notes
    
    def update_subscription(self, user_id: int, subscription_type: str, expiry_date: date) -> bool:
        """Update user subscription information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users
                SET subscription_type = ?, subscription_expiry = ?
                WHERE id = ?
            ''', (subscription_type, expiry_date, user_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False

# Create a global instance
db_manager = DatabaseManager()