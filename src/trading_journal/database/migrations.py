"""Database migrations for Trading Journal."""

import sqlite3
from typing import Dict


def run_migrations(db_path: str) -> None:
    """Run database migrations to add missing columns."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get existing columns
        cursor.execute("PRAGMA table_info(instruments)")
        existing_cols = [r[1] for r in cursor.fetchall()]

        # Define migrations
        migrations: Dict[str, str] = {
            'contract_size': "ALTER TABLE instruments ADD COLUMN contract_size REAL DEFAULT 1",
            'tick_size': "ALTER TABLE instruments ADD COLUMN tick_size REAL DEFAULT 0.01",
            'tick_value': "ALTER TABLE instruments ADD COLUMN tick_value REAL DEFAULT 1.0",
            'point_value': "ALTER TABLE instruments ADD COLUMN point_value REAL DEFAULT 1.0",
            'expiration_date': "ALTER TABLE instruments ADD COLUMN expiration_date DATE",
            'strike_price': "ALTER TABLE instruments ADD COLUMN strike_price REAL",
            'option_type': "ALTER TABLE instruments ADD COLUMN option_type TEXT"
        }

        # Apply migrations
        for col, sql in migrations.items():
            if col not in existing_cols:
                try:
                    cursor.execute(sql)
                except Exception:
                    # Column might already exist or other error
                    pass

        conn.commit()
    except Exception:
        # Migration failed, but don't crash the app
        pass
    finally:
        conn.close()

