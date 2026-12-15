
import sqlite3
import os


# ============================================================
# DATABASE PATH
# ============================================================

DATABASE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "scan_history.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def initialize_database():

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor()


        # ====================================================
        # USERS TABLE
        # ====================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT NOT NULL,

                email TEXT NOT NULL COLLATE NOCASE UNIQUE,

                password_hash TEXT NOT NULL,

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)


        # ====================================================
        # SCAN HISTORY TABLE
        # ====================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scan_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                scan_type TEXT NOT NULL,

                language TEXT,

                category TEXT,

                risk_level TEXT,

                score REAL,

                confidence REAL,

                message TEXT,

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)


        # ====================================================
        # USER FEEDBACK TABLE
        # ====================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_feedback (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                feedback_type TEXT NOT NULL,

                rating INTEGER NOT NULL
                    CHECK (rating BETWEEN 1 AND 5),

                name TEXT NOT NULL,

                email TEXT NOT NULL,

                feedback TEXT NOT NULL,

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)


        # ====================================================
        # USER SETTINGS TABLE
        # ====================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT,

                email TEXT,

                language TEXT DEFAULT 'English',

                scan_notifications INTEGER DEFAULT 1,

                safety_alerts INTEGER DEFAULT 1,

                usage_insights INTEGER DEFAULT 1,

                secure_analysis INTEGER DEFAULT 1,

                analysis_history INTEGER DEFAULT 1,

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)


        # ====================================================
        # CONTACT MESSAGES TABLE
        # ====================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contact_messages (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT NOT NULL,

                email TEXT NOT NULL,

                subject TEXT NOT NULL,

                message TEXT NOT NULL,

                created_at TIMESTAMP
                    DEFAULT CURRENT_TIMESTAMP
            )
        """)


        # ====================================================
        # SAVE DATABASE CHANGES
        # ====================================================

        connection.commit()

        print("Database initialized successfully.")

    except sqlite3.Error as error:

        if connection:

            connection.rollback()

        print("DATABASE INITIALIZATION ERROR:")
        print(error)

        raise

    finally:

        if connection:

            connection.close()


# ============================================================
# TEST DATABASE CONNECTION
# ============================================================

def test_database_connection():

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute("SELECT sqlite_version()")

        version = cursor.fetchone()[0]

        print("Database connection successful.")

        print("SQLite Version:", version)

        return True

    except sqlite3.Error as error:

        print("DATABASE CONNECTION ERROR:")
        print(error)

        return False

    finally:

        if connection:

            connection.close()
