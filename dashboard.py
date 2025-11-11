import tkinter as tk
from tkinter import ttk, messagebox
from db_utils import get_connection
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt


def view_dashboard():
    win = tk.Toplevel()
    win.title("📊 Smart Healthcare Dashboard")

    # 🖥 Full screen mode
    win.state('zoomed')  # For Windows full screen
    # For Linux/Mac alternative: win.attributes('-fullscreen', True)
    win.bind("<Escape>", lambda e: win.attributes('-fullscreen', False))

    # Header
    title = tk.Label(
        win, text="📊 Smart Healthcare System Dashboard",
        font=("Helvetica", 28, "bold"), fg="#2c3e50"
    )
    title.pack(pady=30)

    # Data fetching
    conn = None
    try:
        conn = get_connection()

        doctors = pd.read_sql("SELECT COUNT(*) AS c FROM doctors", conn)['c'][0]
        patients = pd.read_sql("SELECT COUNT(*) AS c FROM patients", conn)['c'][0]
        appointments = pd.read_sql("SELECT COUNT(*) AS c FROM appointments", conn)['c'][0]
        revenue = pd.read_sql("SELECT SUM(amount) AS s FROM billing", conn)['s'][0] or 0.0

    except Exception as e:
        messagebox.showerror("Database Error", str(e))
        win.destroy()
        return
    finally:
        if conn:
            conn.close()

    # --------------------------
    # KPI Frame (Top Section)
    # --------------------------
    kpi_frame = tk.Frame(win, bg="white")
    kpi_frame.pack(fill="x", padx=40, pady=20)

    def create_card(parent, title, value, color):
        card = tk.Frame(parent, bg=color, bd=3, relief="ridge", padx=40, pady=30)
        card.pack(side="left", expand=True, fill="both", padx=15, pady=10)
        tk.Label(card, text=title, bg=color, fg="white", font=("Arial", 18, "bold")).pack()
        tk.Label(card, text=value, bg=color, fg="white", font=("Arial", 24, "bold")).pack()

    create_card(kpi_frame, "👨‍⚕️ Doctors", doctors, "#3498db")
    create_card(kpi_frame, "🧍 Patients", patients, "#e67e22")
    create_card(kpi_frame, "📅 Appointments", appointments, "#9b59b6")
    create_card(kpi_frame, "💰 Revenue (₹)", f"{revenue:.2f}", "#27ae60")

    # --------------------------
    # Chart Section
    # --------------------------
    chart_frame = tk.Frame(win, bg="white", bd=5, relief="ridge")
    chart_frame.pack(fill="both", expand=True, padx=40, pady=30)

    # Create Bar Chart
    labels = ["Doctors", "Patients", "Appointments"]
    values = [doctors, patients, appointments]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(labels, values, color=["#3498db", "#e67e22", "#9b59b6"])
    ax.set_title("Healthcare Overview", fontsize=16, fontweight="bold")
    ax.set_ylabel("Count")
    ax.grid(axis="y", linestyle="--", alpha=0.6)

    # Embed Chart in Tkinter
    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    # --------------------------
    # Footer
    # --------------------------
    footer = tk.Label(
        win,
        text="© 2025 Smart Healthcare System | Dashboard View",
        bg="#2c3e50", fg="white", font=("Arial", 11, "italic")
    )
    footer.pack(side="bottom", fill="x")

