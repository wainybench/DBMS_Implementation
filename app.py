import json
import sqlite3
import sys
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DB = ROOT / "college.db"
FIELDS = {
    "students": ("roll_no", "name"),
    "courses": ("code", "title", "credits"),
    "enrollments": ("student_id", "course_id"),
}
# Reuse the first three lab queries for the register and reports.
REGISTER, TOTALS, WORKLOAD = (ROOT / "queries.sql").read_text("utf-8-sig").split(";")[:3]
READ = {
    "students": "SELECT * FROM students ORDER BY roll_no",
    "courses": "SELECT * FROM courses ORDER BY code",
    "enrollments": REGISTER.replace("e.id,", "e.id, e.student_id, e.course_id,", 1),
    "course-totals": TOTALS,
    "workload": WORKLOAD,
    "summary": """SELECT (SELECT COUNT(*) FROM students) AS students,
                         (SELECT COUNT(*) FROM courses) AS courses,
                         (SELECT COUNT(*) FROM enrollments) AS enrollments""",
}


def connect():
    db = sqlite3.connect(DB)
    db.execute("PRAGMA foreign_keys = ON")
    db.row_factory = sqlite3.Row
    return db


def constraint_message(error, method):
    message = str(error)
    if "FOREIGN KEY" in message:
        if method == "DELETE":
            return "Remove linked enrollments before deleting this record."
        return "Select an existing student and course."
    if "UNIQUE" in message:
        if "students.roll_no" in message:
            return "That roll number is already registered."
        if "courses.code" in message:
            return "That course code already exists."
        return "This student is already enrolled in that course."
    if "credits" in message:
        return "Credits must be a whole number from 1 to 6."
    return "Check that all required fields have valid values."


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, data):
        html = isinstance(data, bytes)
        body = data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if html else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def values(self, fields):
        length = int(self.headers.get("Content-Length", 0))
        if not 0 < length <= 16384:
            raise ValueError("Send a small JSON object.")
        data = json.loads(self.rfile.read(length))
        if not isinstance(data, dict) or set(data) != set(fields):
            raise ValueError("Required fields are " + ", ".join(fields))
        values = []
        for field in fields:
            value = data[field]
            if field in ("credits", "student_id", "course_id"):
                if type(value) is not int or not 0 < value < 2**63:
                    raise ValueError(field.replace("_", " ").capitalize() + " must be a positive integer.")
            elif not isinstance(value, str) or not value.strip():
                raise ValueError("Fill in all text fields.")
            else:
                value = value.strip()
            values.append(value)
        return values

    def route(self):
        path = urlsplit(self.path).path
        method = self.command
        if path == "/" and method == "GET":
            return self.respond(200, (ROOT / "index.html").read_bytes())
        parts = path.strip("/").split("/")
        if len(parts) not in (2, 3) or parts[0] != "api" or parts[1] not in READ:
            return self.respond(404, {"error": "Unknown endpoint."})
        table = parts[1]
        key = parts[2] if len(parts) == 3 else None
        if key is not None and (not key.isdecimal() or len(key) > 18):
            return self.respond(400, {"error": "Invalid record ID."})
        try:
            with closing(connect()) as db, db:
                if method == "GET" and key is None:
                    rows = [dict(row) for row in db.execute(READ[table])]
                    return self.respond(200, rows[0] if table == "summary" else rows)
                if table not in FIELDS or (method == "POST") != (key is None):
                    return self.respond(405, {"error": "Method unavailable for this URL."})
                # Only fixed table and column names enter SQL. Values use parameters.
                fields = FIELDS[table]
                if method == "POST":
                    marks = ", ".join("?" for field in fields)
                    sql = f"INSERT INTO {table} ({', '.join(fields)}) VALUES ({marks})"
                    key = db.execute(sql, self.values(fields)).lastrowid
                else:
                    if method == "PUT":
                        assignments = ", ".join(f"{field} = ?" for field in fields)
                        sql = f"UPDATE {table} SET {assignments} WHERE id = ?"
                        cursor = db.execute(sql, self.values(fields) + [key])
                    else:
                        cursor = db.execute(f"DELETE FROM {table} WHERE id = ?", (key,))
                    if not cursor.rowcount:
                        return self.respond(404, {"error": "Record no longer exists."})
            self.respond(201 if method == "POST" else 200, {"id": int(key)})
        except sqlite3.IntegrityError as error:
            self.respond(409, {"error": constraint_message(error, method)})
        except ValueError as error:
            self.respond(400, {"error": str(error)})
        except sqlite3.OperationalError:
            self.respond(503, {"error": "Database unavailable. Check initialization and retry."})

    do_GET = do_POST = do_PUT = do_DELETE = route


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "serve"
    if action in ("schema", "seed"):
        with closing(connect()) as db:
            db.executescript((ROOT / (action + ".sql")).read_text("utf-8-sig"))
        print(action, "loaded")
    elif action == "serve" and DB.exists():
        with ThreadingHTTPServer(("127.0.0.1", 8000), Handler) as server:
            print("Open http://127.0.0.1:8000")
            server.serve_forever()
    else:
        sys.exit("Run python app.py schema, then python app.py seed, then python app.py")
