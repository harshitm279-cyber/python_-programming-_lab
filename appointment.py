# appointment.py
import tkinter as tk
from tkinter import messagebox, ttk
import datetime
from db_utils import get_connection

# --------------------------
# CRUD Operations
# --------------------------

def add_appointment(doctor_id_entry, patient_id_entry, date_entry, time_entry, tree=None):
    doctor_id = doctor_id_entry.get().strip()
    patient_id = patient_id_entry.get().strip()
    date = date_entry.get().strip()
    time = time_entry.get().strip()

    if not doctor_id or not patient_id or not date or not time:
        messagebox.showerror("Input Error", "All fields are required!")
        return

    try:
        doctor_id = int(doctor_id)
        patient_id = int(patient_id)
        datetime.datetime.strptime(date, "%Y-%m-%d")
        datetime.datetime.strptime(time, "%H:%M")
    except ValueError:
        messagebox.showerror("Input Error", "Invalid format! Use YYYY-MM-DD and HH:MM")
        return

    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO appointments (doctor_id, patient_id, appointment_date, time) VALUES (%s, %s, %s, %s)",
            (doctor_id, patient_id, date, time)
        )
        conn.commit()
        messagebox.showinfo("Success", "Appointment added successfully!")
        if tree:
            load_appointments(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def load_appointments(tree):
    for r in tree.get_children():
        tree.delete(r)
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, doctor_id, patient_id, appointment_date, time FROM appointments ORDER BY appointment_date DESC, time DESC")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def delete_appointment(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select an appointment to delete.")
        return
    appointment_id = tree.item(sel[0])['values'][0]
    if not messagebox.askyesno("Confirm", "Delete selected appointment?"):
        return
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM appointments WHERE id=%s", (appointment_id,))
        conn.commit()
        messagebox.showinfo("Deleted", "Appointment deleted.")
        load_appointments(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def update_appointment(tree, date_entry, time_entry):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select an appointment to update.")
        return
    appointment_id = tree.item(sel[0])['values'][0]
    new_date = date_entry.get().strip()
    new_time = time_entry.get().strip()

    try:
        datetime.datetime.strptime(new_date, "%Y-%m-%d")
        datetime.datetime.strptime(new_time, "%H:%M")
    except ValueError:
        messagebox.showerror("Input Error", "Invalid format! Use YYYY-MM-DD and HH:MM")
        return

    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE appointments SET appointment_date=%s, time=%s WHERE id=%s", 
                       (new_date, new_time, appointment_id))
        conn.commit()
        messagebox.showinfo("Updated", "Appointment updated successfully.")
        load_appointments(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


# --------------------------
# MAIN GUI FUNCTION
# --------------------------

def manage_appointments():
    app_win = tk.Toplevel()
    app_win.title("Manage Appointments")

    # 🖥 Full Screen Mode
    app_win.state('zoomed')  # For Windows
    # app_win.attributes('-fullscreen', True)  # Alternative for Mac/Linux

    # Allow ESC to exit fullscreen (optional)
    app_win.bind("<Escape>", lambda e: app_win.attributes('-fullscreen', False))

    # --------------------------
    # Top Form Area
    # --------------------------
    form_frame = tk.Frame(app_win, pady=10)
    form_frame.pack(fill="x")

    tk.Label(form_frame, text="Doctor ID").grid(row=0, column=0, padx=10, pady=8)
    tk.Label(form_frame, text="Patient ID").grid(row=0, column=2, padx=10, pady=8)
    tk.Label(form_frame, text="Date (YYYY-MM-DD)").grid(row=1, column=0, padx=10, pady=8)
    tk.Label(form_frame, text="Time (HH:MM)").grid(row=1, column=2, padx=10, pady=8)

    did = tk.Entry(form_frame); pid = tk.Entry(form_frame); date_e = tk.Entry(form_frame); time_e = tk.Entry(form_frame)
    did.grid(row=0, column=1, padx=10); pid.grid(row=0, column=3, padx=10)
    date_e.grid(row=1, column=1, padx=10); time_e.grid(row=1, column=3, padx=10)

    # --------------------------
    # Buttons
    # --------------------------
    btn_frame = tk.Frame(app_win)
    btn_frame.pack(pady=10)

    btn_add = tk.Button(btn_frame, text="Add", bg="#2ecc71", fg="white", width=12,
                        command=lambda: add_appointment(did, pid, date_e, time_e, tree))
    btn_update = tk.Button(btn_frame, text="Update", bg="#3498db", fg="white", width=12,
                           command=lambda: update_appointment(tree, date_e, time_e))
    btn_delete = tk.Button(btn_frame, text="Delete", bg="#e74c3c", fg="white", width=12,
                           command=lambda: delete_appointment(tree))
    btn_refresh = tk.Button(btn_frame, text="Refresh", bg="#95a5a6", fg="white", width=12,
                            command=lambda: load_appointments(tree))

    for b in (btn_add, btn_update, btn_delete, btn_refresh):
        b.pack(side="left", padx=10)

    # --------------------------
    # Treeview (Appointments Table)
    # --------------------------
    tree_frame = tk.Frame(app_win)
    tree_frame.pack(fill="both", expand=True, padx=20, pady=10)

    cols = ("ID", "Doctor ID", "Patient ID", "Date", "Time")
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings")

    # Scrollbars
    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscroll=vsb.set, xscroll=hsb.set)
    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")

    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, anchor="center", width=150)
    tree.pack(fill="both", expand=True)

    # Load Data
    load_appointments(tree)
