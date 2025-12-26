import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime



class DatabaseManager:
    """Handles all database operations"""
    
    def __init__(self, db_name="students.db"):
        self.db_name = db_name
        self.create_table()
    
    def create_table(self):
        """Create students table if it doesn't exist"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                roll_number INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                marks REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_student(self, roll, name, marks):
        """Add a new student to database"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            
            cursor.execute('SELECT * FROM students WHERE roll_number = ?', (roll,))
            if cursor.fetchone():
                return False, "Roll number already exists!"
            
            cursor.execute('''
                INSERT INTO students (roll_number, name, marks)
                VALUES (?, ?, ?)
            ''', (roll, name, marks))
            
            conn.commit()
            conn.close()
            return True, "Student added successfully!"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def get_all_students(self):
        """Retrieve all students from database"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute('SELECT roll_number, name, marks FROM students ORDER BY roll_number')
            students = cursor.fetchall()
            
            conn.close()
            return students
        
        except Exception as e:
            return []
    
    def search_by_roll(self, roll):
        """Search student by roll number"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM students WHERE roll_number = ?', (roll,))
            student = cursor.fetchone()
            
            conn.close()
            return student
        
        except Exception as e:
            return None
    
    def update_student(self, roll, name, marks):
        """Update student information"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE students 
                SET name = ?, marks = ?, updated_at = CURRENT_TIMESTAMP
                WHERE roll_number = ?
            ''', (name, marks, roll))
            
            if cursor.rowcount == 0:
                conn.close()
                return False, "Student not found!"
            
            conn.commit()
            conn.close()
            return True, "Student updated successfully!"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def delete_student(self, roll):
        """Delete student from database"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM students WHERE roll_number = ?', (roll,))
            
            if cursor.rowcount == 0:
                conn.close()
                return False, "Student not found!"
            
            conn.commit()
            conn.close()
            return True, "Student deleted successfully!"
        
        except Exception as e:
            return False, f"Error: {str(e)}"




class Student:
    """Student model with encapsulation"""
    
    def __init__(self, roll, name, marks):
        self._roll = roll  
        self._name = name
        self._marks = marks
    
    
    @property
    def roll(self):
        return self._roll
    
    @property
    def name(self):
        return self._name
    
    @property
    def marks(self):
        return self._marks
    
    
    @name.setter
    def name(self, value):
        if isinstance(value, str) and len(value) > 0:
            self._name = value
        else:
            raise ValueError("Name must be a non-empty string")
    
    @marks.setter
    def marks(self, value):
        if 0 <= value <= 100:
            self._marks = value
        else:
            raise ValueError("Marks must be between 0 and 100")
    
    def __repr__(self):
        return f"Student({self._roll}, {self._name}, {self._marks})"

class StudentManagementGUI:
    """Main GUI application for Student Management System"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        
        
        self.db = DatabaseManager()
        
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create all GUI components"""
        
        
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame, 
            text="Student Management System",
            font=("Arial", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=15)
        
        
        input_frame = tk.LabelFrame(self.root, text="Student Information", font=("Arial", 12, "bold"), padx=10, pady=10)
        input_frame.pack(padx=10, pady=10, fill=tk.X)
        
        
        tk.Label(input_frame, text="Roll Number:").grid(row=0, column=0, sticky="w")
        self.roll_var = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.roll_var, width=25).grid(row=0, column=1, padx=5)
        
        
        tk.Label(input_frame, text="Name:").grid(row=1, column=0, sticky="w")
        self.name_var = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.name_var, width=25).grid(row=1, column=1, padx=5)
        
        
        tk.Label(input_frame, text="Marks:").grid(row=2, column=0, sticky="w")
        self.marks_var = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.marks_var, width=25).grid(row=2, column=1, padx=5)
        
        
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Add Student", command=self.add_student, bg="#27ae60", fg="white", width=12).grid(row=0, column=0, padx=5)
        tk.Button(button_frame, text="Update", command=self.update_student, bg="#f39c12", fg="white", width=12).grid(row=0, column=1, padx=5)
        tk.Button(button_frame, text="Delete", command=self.delete_student, bg="#e74c3c", fg="white", width=12).grid(row=0, column=2, padx=5)
        tk.Button(button_frame, text="Search", command=self.search_student, bg="#3498db", fg="white", width=12).grid(row=0, column=3, padx=5)
        tk.Button(button_frame, text="Refresh", command=self.view_all_students, bg="#95a5a6", fg="white", width=12).grid(row=0, column=4, padx=5)
        
        
        display_frame = tk.LabelFrame(self.root, text="All Students", font=("Arial", 12, "bold"), padx=10, pady=10)
        display_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        
        columns = ("Roll", "Name", "Marks")
        self.tree = ttk.Treeview(display_frame, columns=columns, height=15, show="headings")
        
        
        self.tree.heading("Roll", text="Roll Number")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Marks", text="Marks")
        
        
        self.tree.column("Roll", width=100)
        self.tree.column("Name", width=300)
        self.tree.column("Marks", width=100)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        
        scrollbar = ttk.Scrollbar(display_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.config(yscroll=scrollbar.set)
        
        
        self.view_all_students()
    
    
    
    def add_student(self):
        """Add a new student"""
        try:
            roll = int(self.roll_var.get())
            name = self.name_var.get()
            marks = float(self.marks_var.get())
            
            
            if not name:
                messagebox.showerror("Error", "Name cannot be empty!")
                return
            
            if not (0 <= marks <= 100):
                messagebox.showerror("Error", "Marks must be between 0 and 100!")
                return
            
            
            student = Student(roll, name, marks)
            
            
            success, message = self.db.add_student(roll, name, marks)
            
            if success:
                messagebox.showinfo("Success", message)
                self.clear_fields()
                self.view_all_students()
            else:
                messagebox.showerror("Error", message)
        
        except ValueError:
            messagebox.showerror("Error", "Invalid input! Roll and Marks must be numbers.")
    
    def update_student(self):
        """Update student information"""
        try:
            roll = int(self.roll_var.get())
            name = self.name_var.get()
            marks = float(self.marks_var.get())
            
            if not name:
                messagebox.showerror("Error", "Name cannot be empty!")
                return
            
            success, message = self.db.update_student(roll, name, marks)
            
            if success:
                messagebox.showinfo("Success", message)
                self.clear_fields()
                self.view_all_students()
            else:
                messagebox.showerror("Error", message)
        
        except ValueError:
            messagebox.showerror("Error", "Invalid input!")
    
    def delete_student(self):
        """Delete a student"""
        try:
            roll = int(self.roll_var.get())
            
            
            if messagebox.askyesno("Confirm", "Are you sure you want to delete this student?"):
                success, message = self.db.delete_student(roll)
                
                if success:
                    messagebox.showinfo("Success", message)
                    self.clear_fields()
                    self.view_all_students()
                else:
                    messagebox.showerror("Error", message)
        
        except ValueError:
            messagebox.showerror("Error", "Invalid Roll Number!")
    
    def search_student(self):
        """Search student by roll number"""
        try:
            roll = int(self.roll_var.get())
            
            student = self.db.search_by_roll(roll)
            
            if student:
                roll_num, name, marks, _, _ = student
                self.roll_var.set(roll_num)
                self.name_var.set(name)
                self.marks_var.set(marks)
                messagebox.showinfo("Found", f"Student found!\nName: {name}\nMarks: {marks}")
            else:
                messagebox.showerror("Not Found", "Student not found!")
        
        except ValueError:
            messagebox.showerror("Error", "Invalid Roll Number!")
    
    def view_all_students(self):
        """Display all students in table"""
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        
        students = self.db.get_all_students()
        
        
        for student in students:
            self.tree.insert("", tk.END, values=student)
    
    def clear_fields(self):
        """Clear all input fields"""
        self.roll_var.set("")
        self.name_var.set("")
        self.marks_var.set("")




if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementGUI(root)
    root.mainloop()
