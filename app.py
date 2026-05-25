import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import shutil
import logging
import threading
from datetime import datetime

# ==================== CONFIGURATION ====================
CATEGORIES = {
    # Documents
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".txt": "Documents", ".md": "Documents", ".xlsx": "Documents",
    ".xls": "Documents", ".pptx": "Documents", ".ppt": "Documents",
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images",
    ".gif": "Images", ".bmp": "Images", ".svg": "Images",
    # Code
    ".py": "Code", ".js": "Code", ".html": "Code", ".css": "Code",
    ".java": "Code", ".cpp": "Code", ".c": "Code", ".go": "Code",
    ".rs": "Code", ".php": "Code",
    # Videos
    ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos",
    ".mov": "Videos", ".wmv": "Videos",
    # Audio
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio", ".aac": "Audio",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".tar": "Archives", ".gz": "Archives",
}

class FileOrganizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Automated File Organizer")
        self.root.geometry("900x650")
        self.root.resizable(True, True)

        self.source_path = tk.StringVar()
        self.dry_run = tk.BooleanVar(value=False)
        self.is_running = False

        self.setup_logging()
        self.create_widgets()

    def setup_logging(self):
        logging.basicConfig(
            filename='file_organizer.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Automated File Organizer", 
                        font=("Arial", 18, "bold"))
        title.pack(pady=10)

        # Source Directory
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=20, pady=10)

        tk.Label(frame, text="Source Directory:", font=("Arial", 10, "bold")).pack(anchor="w")
        
        path_frame = tk.Frame(frame)
        path_frame.pack(fill="x", pady=5)
        
        tk.Entry(path_frame, textvariable=self.source_path, width=70).pack(side="left", padx=(0,5))
        tk.Button(path_frame, text="Browse", command=self.browse_directory).pack(side="left")

        # Options
        options_frame = tk.Frame(self.root)
        options_frame.pack(fill="x", padx=20, pady=10)
        
        self.dry_run_check = tk.Checkbutton(options_frame, text="Dry Run (Preview only)", 
                                           variable=self.dry_run, font=("Arial", 10))
        self.dry_run_check.pack(anchor="w")

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        self.start_btn = tk.Button(btn_frame, text="🚀 Start Organizing", 
                                  font=("Arial", 12, "bold"), bg="#4CAF50", fg="white",
                                  command=self.start_organizing)
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = tk.Button(btn_frame, text="Stop", 
                                 font=("Arial", 12), bg="#f44336", fg="white",
                                 command=self.stop_organizing, state="disabled")
        self.stop_btn.pack(side="left", padx=5)

        # Progress
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.pack(fill="x", padx=20, pady=10)

        # Log Area
        tk.Label(self.root, text="Log Output:", font=("Arial", 10, "bold")).pack(anchor="w", padx=20)
        
        self.log_area = scrolledtext.ScrolledText(self.root, height=20, font=("Consolas", 9))
        self.log_area.pack(fill="both", expand=True, padx=20, pady=5)

        # Status Bar
        self.status = tk.Label(self.root, text="Ready", relief="sunken", anchor="w")
        self.status.pack(fill="x", padx=20, pady=5)

    def log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_msg = f"[{timestamp}] {message}\n"
        
        self.log_area.insert(tk.END, log_msg)
        self.log_area.see(tk.END)
        
        if level == "INFO":
            logging.info(message)
        elif level == "ERROR":
            logging.error(message)
            self.root.bell()

    def browse_directory(self):
        directory = filedialog.askdirectory(title="Select Directory to Organize")
        if directory:
            self.source_path.set(directory)

    def start_organizing(self):
        if self.is_running:
            return
        
        source = self.source_path.get().strip()
        if not source or not Path(source).exists():
            messagebox.showerror("Error", "Please select a valid directory!")
            return

        self.is_running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.progress.start()
        self.log("🚀 Starting file organization...", "INFO")

        # Run in thread to keep GUI responsive
        thread = threading.Thread(target=self.organize_files, args=(Path(source),))
        thread.daemon = True
        thread.start()

    def stop_organizing(self):
        self.is_running = False
        self.log("⛔ Stop requested by user...", "INFO")

    def organize_files(self, source: Path):
        try:
            moved_count = 0
            error_count = 0

            for item in source.glob("**/*"):  # Recursive
                if not item.is_file() or not self.is_running:
                    continue

                try:
                    ext = item.suffix.lower()
                    category = CATEGORIES.get(ext, "Other")
                    target_dir = source / category

                    # Create category folder
                    if not target_dir.exists():
                        target_dir.mkdir(exist_ok=True)
                        self.log(f"📁 Created folder: {category}")

                    target_path = target_dir / item.name

                    # Handle duplicate filenames
                    if target_path.exists():
                        counter = 1
                        while target_path.exists():
                            new_name = f"{item.stem}_({counter}){item.suffix}"
                            target_path = target_dir / new_name
                            counter += 1

                    if self.dry_run.get():
                        self.log(f"[DRY RUN] Would move: {item.name} → {category}/")
                    else:
                        shutil.move(str(item), str(target_path))
                        self.log(f"✅ Moved: {item.name} → {category}/")
                    
                    moved_count += 1

                except PermissionError:
                    self.log(f"❌ Permission denied: {item}", "ERROR")
                    error_count += 1
                except Exception as e:
                    self.log(f"❌ Error moving {item.name}: {e}", "ERROR")
                    error_count += 1

            # Final Summary
            summary = f"""
            🎉 Operation Completed!
            Files Moved: {moved_count}
            Errors: {error_count}
            Mode: {'Dry Run' if self.dry_run.get() else 'Actual Move'}
            """
            self.log(summary)
            messagebox.showinfo("Complete", summary)

        except Exception as e:
            self.log(f"Critical Error: {e}", "ERROR")
        finally:
            self.root.after(0, self.finish_operation)

    def finish_operation(self):
        self.is_running = False
        self.progress.stop()
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.log("🏁 Organizer finished.")

# ==================== RUN THE APP ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerGUI(root)
    root.mainloop()