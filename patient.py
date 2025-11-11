# patient.py
import tkinter as tk
from tkinter import messagebox, ttk
from db_utils import get_connection

def add_patient(name, age, gender, phone, tree=None):
    if not name or not age or not gender or not phone:
        messagebox.showerror("Error", "All fields are required!")
        return
    try:
        age_i = int(age)
    except ValueError:
        messagebox.showerror("Error", "Age must be an integer.")
        return

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patients (name, age, gender, phone) VALUES (%s, %s, %s, %s)",
            (name, age_i, gender.capitalize(), phone)
        )
        conn.commit()
        messagebox.showinfo("Success", "Patient added successfully.")
        if tree:
            load_patients(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def load_patients(tree):
    for r in tree.get_children():
        tree.delete(r)
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, age, gender, phone FROM patients ORDER BY id DESC")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def delete_patient(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select a patient to delete.")
        return
    pid = tree.item(sel[0])['values'][0]
    if not messagebox.askyesno("Confirm", "Are you sure you want to delete this patient?"):
        return
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM patients WHERE id=%s", (pid,))
        conn.commit()
        messagebox.showinfo("Deleted", "Patient deleted successfully.")
        load_patients(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def update_patient(tree, name, age, gender, phone):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select a patient to update.")
        return
    pid = tree.item(sel[0])['values'][0]
    if not name or not age or not gender or not phone:
        messagebox.showerror("Error", "All fields are required!")
        return
    try:
        age_i = int(age)
    except ValueError:
        messagebox.showerror("Error", "Age must be an integer.")
        return

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE patients SET name=%s, age=%s, gender=%s, phone=%s WHERE id=%s",
            (name, age_i, gender.capitalize(), phone, pid)
        )
        conn.commit()
        messagebox.showinfo("Updated", "Patient details updated successfully.")
        load_patients(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def manage_patients():
    win = tk.Toplevel()
    win.title("Manage Patients")

    # ✅ Fullscreen mode
    win.state('zoomed')  # Windows fullscreen
    # win.attributes('-fullscreen', True)  # Uncomment for macOS/Linux fullscreen

    # Header
    header = tk.Label(
        win, text="🏥 Patient Management System",
        font=("Arial", 20, "bold"),
        bg="#2c3e50", fg="white", pady=10
    )
    header.pack(fill="x")

    # Form Frame
    form_frame = tk.Frame(win, padx=20, pady=10)
    form_frame.pack(fill="x")

    tk.Label(form_frame, text="Name").grid(row=0, column=0, padx=10, pady=6, sticky="e")
    tk.Label(form_frame, text="Age").grid(row=0, column=2, padx=10, pady=6, sticky="e")
    tk.Label(form_frame, text="Gender").grid(row=1, column=0, padx=10, pady=6, sticky="e")
    tk.Label(form_frame, text="Phone").grid(row=1, column=2, padx=10, pady=6, sticky="e")

    n_e = tk.Entry(form_frame, width=30)
    a_e = tk.Entry(form_frame, width=30)
    g_e = tk.Entry(form_frame, width=30)
    p_e = tk.Entry(form_frame, width=30)
    n_e.grid(row=0, column=1, pady=6)
    a_e.grid(row=0, column=3, pady=6)
    g_e.grid(row=1, column=1, pady=6)
    p_e.grid(row=1, column=3, pady=6)

    # Button Frame
    btn_frame = tk.Frame(win, pady=10)
    btn_frame.pack(fill="x")

    tk.Button(btn_frame, text="Add", bg="#27ae60", fg="white", width=15,
              command=lambda: add_patient(n_e.get(), a_e.get(), g_e.get(), p_e.get(), tree)).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Update", bg="#2980b9", fg="white", width=15,
              command=lambda: update_patient(tree, n_e.get(), a_e.get(), g_e.get(), p_e.get())).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Delete", bg="#c0392b", fg="white", width=15,
              command=lambda: delete_patient(tree)).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Refresh", bg="#7f8c8d", fg="white", width=15,
              command=lambda: load_patients(tree)).pack(side="left", padx=10)

    # Table Frame
    tree_frame = tk.Frame(win, padx=20, pady=10)
    tree_frame.pack(fill="both", expand=True)

    cols = ("ID", "Name", "Age", "Gender", "Phone")
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, anchor="center", width=200)
    tree.pack(fill="both", expand=True)

    # Scrollbar
    y_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=y_scroll.set)
    y_scroll.pack(side="right", fill="y")

    load_patients(tree)

    # Footer
    footer = tk.Label(
        win, text="© 2025 HealthCare Management System",
        bg="#2c3e50", fg="white", font=("Arial", 10), pady=5
    )
    footer.pack(fill="x", side="bottom")
