import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

# ---------------- DATABASE ----------------

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    course TEXT NOT NULL,
    email TEXT NOT NULL
)
""")

conn.commit()


# ---------------- FUNCTIONS ----------------

def clear_fields():
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    course_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)


def add_student():
    name = name_entry.get()
    age = age_entry.get()
    course = course_entry.get()
    email = email_entry.get()

    if name == "" or age == "" or course == "" or email == "":
        messagebox.showwarning("Warning", "Please fill all fields")
        return

    try:
        age = int(age)
    except ValueError:
        messagebox.showerror("Error", "Age must be a number")
        return

    cursor.execute(
        "INSERT INTO students (name, age, course, email) VALUES (?, ?, ?, ?)",
        (name, age, course, email)
    )

    conn.commit()

    messagebox.showinfo("Success", "Student added successfully")

    clear_fields()
    display_students()


def display_students():
    for row in student_table.get_children():
        student_table.delete(row)

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    for student in students:
        student_table.insert("", tk.END, values=student)


def delete_student():
    selected = student_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a student")
        return

    student = student_table.item(selected[0])
    student_id = student["values"][0]

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()

    messagebox.showinfo("Success", "Student deleted")

    display_students()


def search_student():
    search_value = search_entry.get()

    for row in student_table.get_children():
        student_table.delete(row)

    cursor.execute(
        """
        SELECT * FROM students
        WHERE name LIKE ?
        OR course LIKE ?
        OR email LIKE ?
        """,
        (
            "%" + search_value + "%",
            "%" + search_value + "%",
            "%" + search_value + "%"
        )
    )

    students = cursor.fetchall()

    for student in students:
        student_table.insert("", tk.END, values=student)


def update_student():
    selected = student_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a student")
        return

    student = student_table.item(selected[0])
    student_id = student["values"][0]

    name = name_entry.get()
    age = age_entry.get()
    course = course_entry.get()
    email = email_entry.get()

    if name == "" or age == "" or course == "" or email == "":
        messagebox.showwarning("Warning", "Fill all fields")
        return

    try:
        age = int(age)
    except ValueError:
        messagebox.showerror("Error", "Age must be a number")
        return

    cursor.execute(
        """
        UPDATE students
        SET name = ?, age = ?, course = ?, email = ?
        WHERE id = ?
        """,
        (name, age, course, email, student_id)
    )

    conn.commit()

    messagebox.showinfo("Success", "Student updated")

    clear_fields()
    display_students()


def select_student(event):
    selected = student_table.selection()

    if not selected:
        return

    student = student_table.item(selected[0])
    values = student["values"]

    name_entry.delete(0, tk.END)
    name_entry.insert(0, values[1])

    age_entry.delete(0, tk.END)
    age_entry.insert(0, values[2])

    course_entry.delete(0, tk.END)
    course_entry.insert(0, values[3])

    email_entry.delete(0, tk.END)
    email_entry.insert(0, values[4])


# ---------------- GUI ----------------

root = tk.Tk()
root.title("Student Management System")
root.geometry("850x600")

title = tk.Label(
    root,
    text="Student Management System",
    font=("Arial", 22, "bold")
)
title.pack(pady=15)


# Form

form_frame = tk.Frame(root)
form_frame.pack(pady=10)

tk.Label(form_frame, text="Name").grid(row=0, column=0, padx=10, pady=5)
name_entry = tk.Entry(form_frame, width=30)
name_entry.grid(row=0, column=1, padx=10, pady=5)

tk.Label(form_frame, text="Age").grid(row=1, column=0, padx=10, pady=5)
age_entry = tk.Entry(form_frame, width=30)
age_entry.grid(row=1, column=1, padx=10, pady=5)

tk.Label(form_frame, text="Course").grid(row=2, column=0, padx=10, pady=5)
course_entry = tk.Entry(form_frame, width=30)
course_entry.grid(row=2, column=1, padx=10, pady=5)

tk.Label(form_frame, text="Email").grid(row=3, column=0, padx=10, pady=5)
email_entry = tk.Entry(form_frame, width=30)
email_entry.grid(row=3, column=1, padx=10, pady=5)


# Buttons

button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Add Student",
    command=add_student,
    width=15
).grid(row=0, column=0, padx=5)

tk.Button(
    button_frame,
    text="Update",
    command=update_student,
    width=15
).grid(row=0, column=1, padx=5)

tk.Button(
    button_frame,
    text="Delete",
    command=delete_student,
    width=15
).grid(row=0, column=2, padx=5)

tk.Button(
    button_frame,
    text="Clear",
    command=clear_fields,
    width=15
).grid(row=0, column=3, padx=5)


# Search

search_frame = tk.Frame(root)
search_frame.pack(pady=10)

tk.Label(
    search_frame,
    text="Search:"
).grid(row=0, column=0, padx=5)

search_entry = tk.Entry(
    search_frame,
    width=35
)
search_entry.grid(row=0, column=1, padx=5)

tk.Button(
    search_frame,
    text="Search",
    command=search_student,
    width=12
).grid(row=0, column=2, padx=5)

tk.Button(
    search_frame,
    text="Show All",
    command=display_students,
    width=12
).grid(row=0, column=3, padx=5)


# Table

table_frame = tk.Frame(root)
table_frame.pack(pady=15)

columns = (
    "ID",
    "Name",
    "Age",
    "Course",
    "Email"
)

student_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=12
)

for column in columns:
    student_table.heading(column, text=column)
    student_table.column(column, width=140)

student_table.pack()

student_table.bind(
    "<ButtonRelease-1>",
    select_student
)


# Display existing students

display_students()

root.mainloop()

conn.close()