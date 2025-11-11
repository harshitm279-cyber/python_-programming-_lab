import tkinter as tk
from tkinter import messagebox, ttk
from db_utils import get_connection


def add_bill(pid, amt, tree=None):
    if not pid or not amt:
        messagebox.showerror("Error", "Patient ID and Amount required!")
        return
    try:
        pid_i = int(pid)
        amt_f = float(amt)
    except ValueError:
        messagebox.showerror("Error", "Patient ID must be int and Amount numeric.")
        return


    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO billing (patient_id, amount) VALUES (%s, %s)", (pid_i, amt_f))
        conn.commit()
        messagebox.showinfo("Success", "Bill added successfully.")
        if tree:
            load_bills(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def load_bills(tree):
    for r in tree.get_children():
        tree.delete(r)
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, patient_id, amount FROM billing ORDER BY id DESC")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def delete_bill(tree):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select a bill to delete.")
        return
    bid = tree.item(sel[0])['values'][0]
    if not messagebox.askyesno("Confirm", "Delete selected bill?"):
        return

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM billing WHERE id=%s", (bid,))
        conn.commit()
        messagebox.showinfo("Deleted", "Bill deleted successfully.")
        load_bills(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def update_bill(tree, amt):
    sel = tree.selection()
    if not sel:
        messagebox.showerror("Error", "Select a bill to update.")
        return
    bid = tree.item(sel[0])['values'][0]
    if not amt:
        messagebox.showerror("Error", "Enter new amount.")
        return
    try:
        amt_f = float(amt)
    except ValueError:
        messagebox.showerror("Error", "Amount must be numeric.")
        return

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE billing SET amount=%s WHERE id=%s", (amt_f, bid))
        conn.commit()
        messagebox.showinfo("Updated", "Bill updated successfully.")
        load_bills(tree)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def manage_bills():
    win = tk.Toplevel()
    win.title("Manage Billing")

    # 🖥 Full screen mode
    win.state('zoomed')  # For Windows
    # For Linux/Mac use: win.attributes('-fullscreen', True)

    # Press ESC to exit fullscreen
    win.bind("<Escape>", lambda e: win.attributes('-fullscreen', False))

    # Header Label
    header = tk.Label(win, text="💰 Billing Management System",
                      font=("Helvetica", 24, "bold"),
                      fg="#2c3e50")
    header.pack(pady=20)

    # Main Frame
    frame = tk.Frame(win, bg="white", padx=20, pady=20, relief="ridge", bd=5)
    frame.pack(fill="both", expand=True, padx=60, pady=30)

    # Labels and Entries
    tk.Label(frame, text="Patient ID:", font=("Arial", 12, "bold"), bg="white").grid(row=0, column=0, padx=10, pady=10, sticky="e")
    tk.Label(frame, text="Amount:", font=("Arial", 12, "bold"), bg="white").grid(row=0, column=2, padx=10, pady=10, sticky="e")

    pid_e = tk.Entry(frame, font=("Arial", 11))
    amt_e = tk.Entry(frame, font=("Arial", 11))
    pid_e.grid(row=0, column=1, padx=10, pady=10)
    amt_e.grid(row=0, column=3, padx=10, pady=10)

    # Buttons
    btn_frame = tk.Frame(frame, bg="white")
    btn_frame.grid(row=1, column=0, columnspan=4, pady=10)

    tk.Button(btn_frame, text="Add", bg="#27ae60", fg="white", width=14, font=("Arial", 11, "bold"),
              command=lambda: add_bill(pid_e.get(), amt_e.get(), tree)).pack(side="left", padx=8)

    tk.Button(btn_frame, text="Update", bg="#3498db", fg="white", width=14, font=("Arial", 11, "bold"),
              command=lambda: update_bill(tree, amt_e.get())).pack(side="left", padx=8)

    tk.Button(btn_frame, text="Delete", bg="#e74c3c", fg="white", width=14, font=("Arial", 11, "bold"),
              command=lambda: delete_bill(tree)).pack(side="left", padx=8)

    tk.Button(btn_frame, text="Refresh", bg="#95a5a6", fg="white", width=14, font=("Arial", 11, "bold"),
              command=lambda: load_bills(tree)).pack(side="left", padx=8)

    # Treeview
    cols = ("ID", "Patient ID", "Amount")
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, anchor="center", width=250)
    tree.grid(row=2, column=0, columnspan=4, padx=10, pady=20, sticky="nsew")

    frame.grid_rowconfigure(2, weight=1)
    frame.grid_columnconfigure(3, weight=1)

    load_bills(tree)
