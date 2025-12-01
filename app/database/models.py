import sqlite3
import json
import logging
from datetime import datetime, timedelta
from contextlib import contextmanager

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path="aptos_pay.db"):
        self.db_path = db_path
        self.init_db()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def init_db(self):
        """Initialize database tables"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Users table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        photon_id TEXT UNIQUE,
                        email TEXT UNIQUE NOT NULL,
                        full_name TEXT,
                        avatar_url TEXT,
                        is_active BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Wallets table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS wallets (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        address TEXT UNIQUE NOT NULL,
                        public_key TEXT NOT NULL,
                        private_key_encrypted TEXT NOT NULL,
                        is_primary BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                
                # Sessions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        session_token TEXT UNIQUE NOT NULL,
                        expires_at TIMESTAMP NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                
                # Transactions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        wallet_id INTEGER NOT NULL,
                        tx_hash TEXT UNIQUE,
                        from_address TEXT NOT NULL,
                        to_address TEXT NOT NULL,
                        amount_apt REAL NOT NULL,
                        amount_usd REAL NOT NULL,
                        fee_apt REAL DEFAULT 0,
                        status TEXT DEFAULT 'pending',
                        transaction_type TEXT NOT NULL,
                        category TEXT,
                        note TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id),
                        FOREIGN KEY (wallet_id) REFERENCES wallets (id)
                    )
                ''')
                
                # Analytics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS analytics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        month_year TEXT NOT NULL,
                        total_spent REAL DEFAULT 0,
                        total_received REAL DEFAULT 0,
                        category_breakdown TEXT,
                        top_categories TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                
                # AI Chat History table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS ai_chat_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        message TEXT NOT NULL,
                        response TEXT NOT NULL,
                        agent_type TEXT DEFAULT 'general',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
            raise

    # User methods
    def create_user(self, photon_id, email, full_name=None, avatar_url=None):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (photon_id, email, full_name, avatar_url)
                VALUES (?, ?, ?, ?)
            ''', (photon_id, email, full_name, avatar_url))
            
            user_id = cursor.lastrowid
            conn.commit()
            return user_id
    
    def get_user_by_photon_id(self, photon_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE photon_id = ?', (photon_id,))
            user = cursor.fetchone()
            return dict(user) if user else None
    
    def get_user_by_email(self, email):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
            user = cursor.fetchone()
            return dict(user) if user else None
    
    def get_user_by_id(self, user_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            user = cursor.fetchone()
            return dict(user) if user else None

    def update_user(self, user_id, full_name=None, avatar_url=None, email=None, is_active=None):
        """Update user fields provided (partial update)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            fields = []
            params = []

            if full_name is not None:
                fields.append('full_name = ?')
                params.append(full_name)
            if avatar_url is not None:
                fields.append('avatar_url = ?')
                params.append(avatar_url)
            if email is not None:
                fields.append('email = ?')
                params.append(email)
            if is_active is not None:
                fields.append('is_active = ?')
                params.append(1 if is_active else 0)

            if not fields:
                return False

            # Always update the updated_at timestamp
            fields.append("updated_at = CURRENT_TIMESTAMP")

            params.append(user_id)

            sql = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
            cursor.execute(sql, params)
            conn.commit()
            return True
    
    # Wallet methods
    def create_wallet(self, user_id, address, public_key, private_key_encrypted, is_primary=True):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO wallets (user_id, address, public_key, private_key_encrypted, is_primary)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, address, public_key, private_key_encrypted, is_primary))
            
            wallet_id = cursor.lastrowid
            conn.commit()
            return wallet_id
    
    def get_user_wallets(self, user_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM wallets WHERE user_id = ?', (user_id,))
            wallets = cursor.fetchall()
            return [dict(wallet) for wallet in wallets]
    
    def get_primary_wallet(self, user_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM wallets WHERE user_id = ? AND is_primary = 1', (user_id,))
            wallet = cursor.fetchone()
            return dict(wallet) if wallet else None
    
    # Session methods
    def create_session(self, user_id, session_token, expires_hours=24):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            expires_at = datetime.now() + timedelta(hours=expires_hours)
            
            cursor.execute('''
                INSERT INTO sessions (user_id, session_token, expires_at)
                VALUES (?, ?, ?)
            ''', (user_id, session_token, expires_at))
            
            conn.commit()
    
    def get_valid_session(self, session_token):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT s.*, u.* FROM sessions s
                JOIN users u ON s.user_id = u.id
                WHERE s.session_token = ? AND s.expires_at > datetime('now')
            ''', (session_token,))
            
            session = cursor.fetchone()
            return dict(session) if session else None
    
    # Transaction methods
    def create_transaction(self, user_id, wallet_id, tx_hash, from_address, to_address, 
                          amount_apt, amount_usd, transaction_type, category=None, note=None):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO transactions 
                (user_id, wallet_id, tx_hash, from_address, to_address, amount_apt, amount_usd, 
                 transaction_type, category, note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, wallet_id, tx_hash, from_address, to_address, amount_apt, 
                  amount_usd, transaction_type, category, note))
            
            transaction_id = cursor.lastrowid
            conn.commit()
            return transaction_id
    
    def get_user_transactions(self, user_id, limit=50):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM transactions 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (user_id, limit))
            
            transactions = cursor.fetchall()
            return [dict(tx) for tx in transactions]
    
    # AI Chat methods
    def save_chat_message(self, user_id, message, response, agent_type="general"):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO ai_chat_history (user_id, message, response, agent_type)
                VALUES (?, ?, ?, ?)
            ''', (user_id, message, response, agent_type))
            
            conn.commit()
    
    def get_chat_history(self, user_id, limit=20):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM ai_chat_history 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (user_id, limit))
            
            messages = cursor.fetchall()
            return [dict(msg) for msg in messages]

# Global database instance
db = Database()