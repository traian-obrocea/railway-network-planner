from dotenv import load_dotenv

from database import get_db

load_dotenv()
with open("demo_timetables.sql") as f:
    q = f.read()
with get_db() as conn:
    conn.execute("TRUNCATE TABLE timetable_entries RESTART IDENTITY CASCADE;")
    conn.execute("TRUNCATE TABLE timetable RESTART IDENTITY CASCADE;")
    conn.execute(q)
    conn.commit()
