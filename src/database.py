import sqlite3
import os
from pathlib import Path

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.ensure_db_dir()

    def ensure_db_dir(self):
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)

    def run_migrations(self, migrations_dir: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA foreign_keys=ON;")
        
        migrations_path = Path(migrations_dir)
        if not migrations_path.exists():
            print(f"Migrations directory {migrations_dir} does not exist.")
            return

        migration_files = sorted(migrations_path.glob("*.sql"))

        for migration_file in migration_files:
            with open(migration_file, 'r', encoding='utf-8') as f:
                sql = f.read()
                cursor.executescript(sql)
                print(f"Applied migration: {migration_file.name}")
        
        conn.commit()
        conn.close()

def init_db(db_path: str, migrations_dir: str):
    manager = DatabaseManager(db_path)
    manager.run_migrations(migrations_dir)
