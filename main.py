# main.py
import tkinter as tk
from PIL import Image, ImageTk
from appointment import manage_appointments
from doctor import manage_doctors
from patient import manage_patients
from billing import manage_bills
from dashboard import view_dashboard


def create_button(parent, text, command, color):
    btn = tk.Button(parent, text=text, command=command, width=28, height=2,
                    bg=color, fg="white", font=("Arial", 11, "bold"), bd=2, relief="raised")
    btn.default_bg = color

    def on_enter(e): e.widget['background'] = '#0066cc'
    def on_leave(e): e.widget['background'] = e.widget.default_bg

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    btn.pack(pady=8)
    return btn


# -----------------------------
# 🏥 MAIN WINDOW CONFIGURATION
# -----------------------------
root = tk.Tk()
root.title("Smart Healthcare System")

# Enable Full Screen
root.state('zoomed')   # For Windows (fills entire screen)
# For Linux/Mac alternative: root.attributes('-fullscreen', True)

# Try to get screen size dynamically
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# Optional background image (resized to full screen)
try:
    bg_image = Image.open("hospital.jpg")
    bg_image = bg_image.resize((screen_width, screen_height), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)
    bg_label = tk.Label(root, image=bg_photo)
    bg_label.place(relwidth=1, relheight=1)
except Exception:
    root.configure(bg="#f0f0f0")

# -----------------------------
# 🧩 CENTRAL CONTENT FRAME
# -----------------------------
frame = tk.Frame(root, bg="white", bd=5, relief="ridge")
frame.place(relx=0.5, rely=0.5, anchor="center")

title_label = tk.Label(frame, text="🏥 Smart Healthcare System",
                       font=("Helvetica", 24, "bold"),
                       fg="#004d99", bg="white")
title_label.pack(pady=30)

create_button(frame, "🗓 Manage Appointments", manage_appointments, "#007bff")
create_button(frame, "👨‍⚕️ Manage Doctors", manage_doctors, "#8e44ad")
create_button(frame, "👩‍🦰 Manage Patients", manage_patients, "#e67e22")
create_button(frame, "💰 Manage Billing", manage_bills, "#7f8c8d")
create_button(frame, "📊 View Dashboard", view_dashboard, "#27ae60")

footer = tk.Label(root, text="© 2025 Smart Healthcare System",
                  font=("Arial", 11, "italic"),
                  fg="white", bg="#004d99")
footer.pack(side="bottom", fill="x")

# Optional: Press ESC to exit fullscreen (handy during demo)
def exit_fullscreen(event):
    root.attributes('-fullscreen', False)

root.bind("<Escape>", exit_fullscreen)

root.mainloop()
