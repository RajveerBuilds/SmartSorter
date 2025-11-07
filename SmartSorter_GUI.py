import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageEnhance
import threading
import time
import os

def show_splash(icon_path, logo_path):
    splash = tk.Tk()
    splash.overrideredirect(True)
    splash.geometry("420x290+500+300")
    splash.configure(bg="#1e1e1e")

    # Apply icon if it exists
    if os.path.exists(icon_path):
        try:
            splash.iconbitmap(icon_path)
        except:
            pass

    # Add canvas background
    canvas = tk.Canvas(splash, width=420, height=290, bg="#1e1e1e", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    # Glow background (soft white ring)
    x, y, r = 210, 120, 80
    for i in range(10):
        alpha = 255 - i * 22
        color = f"#{alpha:02x}{alpha:02x}{alpha:02x}"
        canvas.create_oval(x - r - i * 3, y - r - i * 3, x + r + i * 3, y + r + i * 3,
                           fill=color, outline=color)

    # Try loading the PNG logo
    if os.path.exists(logo_path):
        try:
            image = Image.open(logo_path).convert("RGBA")
            image = image.resize((130, 130), Image.LANCZOS)
            enhancer = ImageEnhance.Brightness(image)
            image = enhancer.enhance(1.7)  # brighten transparent black logo
            logo = ImageTk.PhotoImage(image)
            canvas.create_image(210, 120, image=logo)
            splash.logo_ref = logo  # prevent garbage collection
        except Exception as e:
            print("Logo load error:", e)
            canvas.create_text(210, 120, text="🧠", fill="#00FFAA", font=("Segoe UI", 44, "bold"))
    else:
        canvas.create_text(210, 120, text="🧠", fill="#00FFAA", font=("Segoe UI", 44, "bold"))

    # App name
    canvas.create_text(210, 215, text="Smart File Sorter",
                       fill="#00FFAA", font=("Segoe UI", 20, "bold"))

    # Loading bar + text
    progress = ttk.Progressbar(splash, length=300, mode='indeterminate')
    progress.place(relx=0.5, rely=0.9, anchor="center")
    tk.Label(splash, text="Loading workspace...",
             bg="#1e1e1e", fg="gray", font=("Segoe UI", 9)).place(relx=0.5, rely=0.95, anchor="center")

    # Start animation and fade-in
    progress.start(15)
    for i in range(0, 11):
        splash.attributes("-alpha", i / 10)
        splash.update()
        time.sleep(0.04)

    # Close with fade-out (no winfo error)
    def close_after_delay():
        time.sleep(2.5)
        try:
            for i in range(10, -1, -1):
                splash.attributes("-alpha", i / 10)
                splash.update()
                time.sleep(0.04)
            splash.destroy()
        except:
            pass  # ignore winfo errors safely

    threading.Thread(target=close_after_delay, daemon=True).start()
    splash.mainloop()

# ---------------- FILE SORTING LOGIC ---------------- #
def sort_files(folder_path, status_label):
    if not os.path.exists(folder_path):
        messagebox.showerror("Error", "Invalid folder path!")
        return

    file_types = {
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"],
        "Documents": [".pdf", ".docx", ".txt", ".xlsx", ".pptx", ".odt"],
        "Videos": [".mp4", ".mov", ".avi", ".mkv", ".flv"],
        "Audio": [".mp3", ".wav", ".aac", ".flac"],
        "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
        "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".cs", ".rb"]
    }

    sorted_count = 0
    log_entries = []
    log_file = os.path.join(folder_path, "undo_log.txt")

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isdir(file_path):
            continue

        _, ext = os.path.splitext(filename)
        ext = ext.lower()
        moved = False

        for category, extensions in file_types.items():
            if ext in extensions:
                category_folder = os.path.join(folder_path, category)
                os.makedirs(category_folder, exist_ok=True)
                dest_path = os.path.join(category_folder, filename)
                shutil.move(file_path, dest_path)
                log_entries.append(f"{file_path} -> {dest_path}\n")
                moved = True
                sorted_count += 1
                break

        if not moved:
            others_folder = os.path.join(folder_path, "Others")
            os.makedirs(others_folder, exist_ok=True)
            dest_path = os.path.join(others_folder, filename)
            shutil.move(file_path, dest_path)
            log_entries.append(f"{file_path} -> {dest_path}\n")
            sorted_count += 1

    with open(log_file, 'w') as f:
        f.writelines(log_entries)

    status_label.config(text=f"✅ Sorted {sorted_count} files successfully!")

def undo_sort(folder_path, status_label):
    log_file = os.path.join(folder_path, "undo_log.txt")
    if not os.path.exists(log_file):
        messagebox.showwarning("Undo", "No previous organization found!")
        return

    with open(log_file, 'r') as f:
        lines = f.readlines()

    for line in lines:
        src, dst = line.strip().split(' -> ')
        if os.path.exists(dst):
            shutil.move(dst, src)

    os.remove(log_file)
    status_label.config(text="↩ Folder restored to original state.")

# ---------------- MAIN GUI ---------------- #
def main():
    icon_path = r"C:\Users\sarit\SmartSorter.py\smart_sorter.ico"
    logo_path = r"C:\Users\sarit\SmartSorter.py\logo.png"  
    show_splash(icon_path, logo_path)

    root = tk.Tk()
    root.iconbitmap(icon_path)
    root.title("Smart File Sorter 🧠")
    root.geometry("520x300")
    root.resizable(False, False)
    root.configure(bg="#1e1e1e")

    tk.Label(root, text="Smart File Sorter", font=("Segoe UI", 18, "bold"),
             fg="#00FFAA", bg="#1e1e1e").pack(pady=10)

    tk.Label(root, text="Select a folder to organize:",
             font=("Segoe UI", 10), bg="#1e1e1e", fg="white").pack()

    path_var = tk.StringVar()

    def browse_folder():
        folder = filedialog.askdirectory()
        if folder:
            path_var.set(folder)

    entry = tk.Entry(root, textvariable=path_var, width=50)
    entry.pack(pady=5)

    tk.Button(root, text="Browse", command=browse_folder, bg="#00FFAA").pack(pady=5)

    status_label = tk.Label(root, text="Ready.", bg="#1e1e1e", fg="gray")
    status_label.pack(pady=5)

    button_frame = tk.Frame(root, bg="#1e1e1e")
    button_frame.pack(pady=10)

    tk.Button(button_frame, text="Sort Files",
              command=lambda: sort_files(path_var.get(), status_label),
              bg="#00FFAA").grid(row=0, column=0, padx=10)

    tk.Button(button_frame, text="Undo",
              command=lambda: undo_sort(path_var.get(), status_label),
              bg="#FF4444", fg="white").grid(row=0, column=1, padx=10)

    tk.Label(root, text="v1.2  |  Made by Rajveer Jaiswal",
             bg="#1e1e1e", fg="gray", font=("Segoe UI", 8)).pack(side="bottom", pady=5)

    root.mainloop()

if __name__ == "__main__":
    main()