from app import db
from sqlalchemy import Column, Boolean, String

def upgrade():
    # Add new columns to User table
    with db.engine.connect() as conn:
        conn.execute('ALTER TABLE user ADD COLUMN display_name VARCHAR(100)')
        conn.execute('ALTER TABLE user ADD COLUMN email_notifications BOOLEAN DEFAULT 1')
        conn.execute('ALTER TABLE user ADD COLUMN backup_reminders BOOLEAN DEFAULT 1')
        conn.execute('ALTER TABLE user ADD COLUMN profile_private BOOLEAN DEFAULT 0')
        conn.execute("ALTER TABLE user ADD COLUMN theme VARCHAR(10) DEFAULT 'light'")

def downgrade():
    # SQLite does not support dropping columns easily, so this is a no-op or requires table recreation
    pass

if __name__ == '__main__':
    upgrade()
