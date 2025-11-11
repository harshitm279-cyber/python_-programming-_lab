# doctor.py
import tkinter as tk
from tkinter import messagebox, ttk
from db_utils import get_connection

def add_doctor(name, spec, contact, email, tree=None):
    if not name or not spec or not contact or not email:
        messagebox.showerror("Error", "All fields are required!")
        return
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO doctors (name, specialization, contact, email) VALUES (%s, %s, %s, %s)",
            (name, spec, contact, email)
        )
        conn.commit()
        messagebox.showinfo("Success", "Doctor added successfully.")
        if tree:
            load_doctors(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def load_doctors(tree):
    for r in tree.get_children():
        tree.delete(r)
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, specialization, contact, email FROM doctors ORDER BY id DESC")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def delete_doctor(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select a doctor to delete.")
        return
    doctor_id = tree.item(sel[0])['values'][0]
    if not messagebox.askyesno("Confirm", "Are you sure you want to delete this doctor?"):
        return
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM doctors WHERE id=%s", (doctor_id,))
        conn.commit()
        messagebox.showinfo("Deleted", "Doctor deleted successfully.")
        load_doctors(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def update_doctor(tree, name, spec, contact, email):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select a doctor to update.")
        return
    doctor_id = tree.item(sel[0])['values'][0]
    if not name or not spec or not contact or not email:
        messagebox.showerror("Error", "All fields are required!")
        return
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE doctors SET name=%s, specialization=%s, contact=%s, email=%s WHERE id=%s",
            (name, spec, contact, email, doctor_id)
        )
        conn.commit()
        messagebox.showinfo("Updated", "Doctor updated successfully.")
        load_doctors(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def manage_doctors():
    win = tk.Toplevel()
    win.title("Manage Doctors")
    
    # ✅ Fullscreen mode
    win.state('zoomed')  # Works on Windows
    # win.attributes('-fullscreen', True)  # For true fullscreen on all OS

    # Header
    header = tk.Label(win, text="🩺 Doctor Management System", font=("Arial", 20, "bold"), fg="white", bg="#2c3e50", pady=10)
    header.pack(fill="x")

    # Input frame
    form_frame = tk.Frame(win, padx=20, pady=10)
    form_frame.pack(fill="x")

    tk.Label(form_frame, text="Name").grid(row=0, column=0, padx=10, pady=6, sticky="e")
    tk.Label(form_frame, text="Specialization").grid(row=0, column=2, padx=10, pady=6, sticky="e")
    tk.Label(form_frame, text="Contact").grid(row=1, column=0, padx=10, pady=6, sticky="e")
    tk.Label(form_frame, text="Email").grid(row=1, column=2, padx=10, pady=6, sticky="e")

    name_e = tk.Entry(form_frame, width=30)
    spec_e = tk.Entry(form_frame, width=30)
    contact_e = tk.Entry(form_frame, width=30)
    email_e = tk.Entry(form_frame, width=30)
    name_e.grid(row=0, column=1, pady=6)
    spec_e.grid(row=0, column=3, pady=6)
    contact_e.grid(row=1, column=1, pady=6)
    email_e.grid(row=1, column=3, pady=6)

    # Buttons
    btn_frame = tk.Frame(win, pady=10)
    btn_frame.pack(fill="x")
    tk.Button(btn_frame, text="Add", bg="#27ae60", fg="white", width=15,
              command=lambda: add_doctor(name_e.get(), spec_e.get(), contact_e.get(), email_e.get(), tree)).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Update", bg="#2980b9", fg="white", width=15,
              command=lambda: update_doctor(tree, name_e.get(), spec_e.get(), contact_e.get(), email_e.get())).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Delete", bg="#c0392b", fg="white", width=15,
              command=lambda: delete_doctor(tree)).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Refresh", bg="#7f8c8d", fg="white", width=15,
              command=lambda: load_doctors(tree)).pack(side="left", padx=10)

    # Treeview
    tree_frame = tk.Frame(win, padx=20, pady=10)
    tree_frame.pack(fill="both", expand=True)

    cols = ("ID", "Name", "Specialization", "Contact", "Email")
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, anchor="center", width=200)
    tree.pack(fill="both", expand=True)

    # Scrollbars
    y_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=y_scroll.set)
    y_scroll.pack(side="right", fill="y")

    load_doctors(tree)

    # Footer
    tk.Label(win, text="© 2025 HealthCare Management System", bg="#2c3e50", fg="white", font=("Arial", 10), pady=5).pack(fill="x", side="bottom")

