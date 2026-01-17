import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime


DB_NAME = "students.db"


# ---------------- DATABASE FUNCTIONS ---------------- #

def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                roll_number INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                marks REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def add_student_db(roll, name, marks):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM students WHERE roll_number=?", (roll,))
        if cur.fetchone():
            return False, "Roll number already exists"

        cur.execute(
            "INSERT INTO students (roll_number, name, marks) VALUES (?, ?, ?)",
            (roll, name, marks)
        )
    return True, "Student added"


def update_student_db(roll, name, marks):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE students
            SET name=?, marks=?, updated_at=CURRENT_TIMESTAMP
            WHERE roll_number=?
        """, (name, marks, roll))

        if cur.rowcount == 0:
            return False, "Student not found"
    return True, "Student updated"


def delete_student_db(roll):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM students WHERE roll_number=?", (roll,))
        student = cur.fetchone()

        if not student:
            return False, None

        cur.execute("DELETE FROM students WHERE roll_number=?", (roll,))
    return True, student


def get_all_students():
    with get_connection() as conn:
        return conn.execute(
            "SELECT roll_number, name, marks FROM students ORDER BY roll_number"
        ).fetchall()


def get_student_by_roll(roll):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM students WHERE roll_number=?", (roll,)
        ).fetchone()


# ---------------- GUI APPLICATION ---------------- #

class StudentManagementApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("820x620")
        self.root.resizable(False, False)

        init_db()

        self.last_action = None  # For undo
        self.status_var = tk.StringVar(value="Ready")

        self.create_widgets()
        self.refresh_table()

    # ---------- UI ---------- #

    def create_widgets(self):
        title = tk.Label(self.root, text="Student Management System",
                         font=("Arial", 20, "bold"))
        title.pack(pady=10)

        form = tk.LabelFrame(self.root, text="Student Details", padx=10, pady=10)
        form.pack(fill=tk.X, padx=10)

        tk.Label(form, text="Roll No").grid(row=0, column=0)
        tk.Label(form, text="Name").grid(row=1, column=0)
        tk.Label(form, text="Marks").grid(row=2, column=0)

        self.roll_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.marks_var = tk.StringVar()

        tk.Entry(form, textvariable=self.roll_var, width=30).grid(row=0, column=1)
        tk.Entry(form, textvariable=self.name_var, width=30).grid(row=1, column=1)
        tk.Entry(form, textvariable=self.marks_var, width=30).grid(row=2, column=1)

        btns = tk.Frame(self.root)
        btns.pack(pady=10)

        tk.Button(btns, text="Add", width=12, command=self.add_student).grid(row=0, column=0, padx=5)
        tk.Button(btns, text="Update", width=12, command=self.update_student).grid(row=0, column=1, padx=5)
        tk.Button(btns, text="Delete", width=12, command=self.delete_student).grid(row=0, column=2, padx=5)
        tk.Button(btns, text="Search", width=12, command=self.search_student).grid(row=0, column=3, padx=5)
        tk.Button(btns, text="Undo", width=12, command=self.undo_last).grid(row=0, column=4, padx=5)
        tk.Button(btns, text="Export CSV", width=12, command=self.export_csv).grid(row=0, column=5, padx=5)

        table_frame = tk.LabelFrame(self.root, text="All Students")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(table_frame, columns=("Roll", "Name", "Marks"), show="headings")
        self.tree.heading("Roll", text="Roll")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Marks", text="Marks")

        self.tree.pack(fill=tk.BOTH, expand=True)

        status = tk.Label(self.root, textvariable=self.status_var,
                          bd=1, relief=tk.SUNKEN, anchor="w")
        status.pack(fill=tk.X, side=tk.BOTTOM)

    # ---------- CORE LOGIC ---------- #

    def add_student(self):
        try:
            roll = int(self.roll_var.get())
            name = self.name_var.get().strip()
            marks = float(self.marks_var.get())

            if not name or not (0 <= marks <= 100):
                raise ValueError

            success, msg = add_student_db(roll, name, marks)
            if success:
                self.last_action = ("add", roll)
                self.status(msg)
                self.clear_fields()
                self.refresh_table()
            else:
                self.status(msg)

        except ValueError:
            self.status("Invalid input")

    def update_student(self):
        try:
            roll = int(self.roll_var.get())
            name = self.name_var.get().strip()
            marks = float(self.marks_var.get())

            old = get_student_by_roll(roll)
            if not old:
                self.status("Student not found")
                return

            success, msg = update_student_db(roll, name, marks)
            if success:
                self.last_action = ("update", old)
                self.status(msg)
                self.clear_fields()
                self.refresh_table()

        except ValueError:
            self.status("Invalid input")

    def delete_student(self):
        try:
            roll = int(self.roll_var.get())
            confirm = messagebox.askyesno("Confirm", "Delete this student?")
            if not confirm:
                return

            success, student = delete_student_db(roll)
            if success:
                self.last_action = ("delete", student)
                self.status("Student deleted")
                self.clear_fields()
                self.refresh_table()
            else:
                self.status("Student not found")

        except ValueError:
            self.status("Invalid roll number")

    def search_student(self):
        try:
            roll = int(self.roll_var.get())
            student = get_student_by_roll(roll)
            if student:
                self.roll_var.set(student[0])
                self.name_var.set(student[1])
                self.marks_var.set(student[2])
                self.status("Student found")
            else:
                self.status("Student not found")
        except ValueError:
            self.status("Invalid roll number")

    def undo_last(self):
        if not self.last_action:
            self.status("Nothing to undo")
            return

        action, data = self.last_action

        if action == "add":
            delete_student_db(data)

        elif action == "delete":
            roll, name, marks, *_ = data
            add_student_db(roll, name, marks)

        elif action == "update":
            roll, name, marks, *_ = data
            update_student_db(roll, name, marks)

        self.last_action = None
        self.refresh_table()
        self.status("Undo completed")

    def export_csv(self):
        file = filedialog.asksaveasfilename(defaultextension=".csv")
        if not file:
            return

        students = get_all_students()
        with open(file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Roll Number", "Name", "Marks"])
            writer.writerows(students)

        self.status("CSV exported successfully")

    

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for student in get_all_students():
            self.tree.insert("", tk.END, values=student)

    def clear_fields(self):
        self.roll_var.set("")
        self.name_var.set("")
        self.marks_var.set("")

    def status(self, msg):
        self.status_var.set(f"{msg} | {datetime.now().strftime('%H:%M:%S')}")


# Main \|/

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementApp(root)
    root.mainloop()
