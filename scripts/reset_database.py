# reset_database.py
import sqlite3
import os

def reset_database():
    """Reset the database to start fresh"""
    db_path = "trading_journal.db"
    
    if os.path.exists(db_path):
        os.remove(db_path)
        print("✅ Database deleted")
    
    print("✅ Database reset complete. Run your sync again to start fresh.")

if __name__ == "__main__":
    reset_database()