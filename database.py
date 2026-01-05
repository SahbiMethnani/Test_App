# database.py
import sqlite3
import pandas as pd
from contextlib import contextmanager


@contextmanager
def get_db_connection():
    conn = sqlite3.connect('tickets.db')
    try:
        yield conn
    finally:
        conn.close()


def init_database():
    with get_db_connection() as conn:
        c = conn.cursor()

        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL UNIQUE,
                email TEXT,
                role TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        c.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL,
                type_ticket TEXT NOT NULL,
                parent_id INTEGER,
                developpeur_id INTEGER,
                createur_id INTEGER NOT NULL,
                description TEXT,
                type_dev TEXT,
                request_response TEXT,
                composant TEXT,
                analyse TEXT,
                urgence TEXT NOT NULL,
                statut TEXT DEFAULT 'Ouvert',
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_modification TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_id) REFERENCES tickets (id),
                FOREIGN KEY (developpeur_id) REFERENCES users (id),
                FOREIGN KEY (createur_id) REFERENCES users (id)
            )
        ''')

        c.execute("SELECT COUNT(*) FROM users")
        if c.fetchone()[0] == 0:
            default_users = [
                ('Admin', 'admin@test.com', 'Admin'),
                ('Développeur 1', 'dev1@test.com', 'Développeur'),
                ('Développeur 2', 'dev2@test.com', 'Développeur'),
                ('Testeur 1', 'test1@test.com', 'Testeur')
            ]
            c.executemany("INSERT INTO users (nom, email, role) VALUES (?, ?, ?)", default_users)

        conn.commit()


def get_users_dropdown_options():
    with get_db_connection() as conn:
        df = pd.read_sql_query("SELECT id, nom, role FROM users ORDER BY nom", conn)
    return [{"label": f"{r['nom']} ({r['role']})", "value": r['id']} for _, r in df.iterrows()]


def get_parent_tickets_dropdown_options():
    with get_db_connection() as conn:
        df = pd.read_sql_query("SELECT id, titre FROM tickets WHERE type_ticket = 'parent' ORDER BY id DESC", conn)
    return [{"label": f"#{r['id']} - {r['titre']}", "value": r['id']} for _, r in df.iterrows()]