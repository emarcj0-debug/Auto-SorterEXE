"""
Auto Sort - GUI Application
A beautiful desktop app to automatically sort files into categorized folders.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from datetime import datetime
from PIL import Image, ImageTk

from auto_sort import AutoSorter, DEFAULT_CATEGORIES, DEFAULT_SUBFOLDER_NAMES, save_config


def get_resource_path(relative_path):
    """Get the absolute path to a resource, works for dev and PyInstaller."""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


# ─── Color Theme ──────────────────────────────────────────────────────────────

COLORS = {
    "bg_dark":      "#1e1e2e",
    "bg_medium":    "#282840",
    "bg_light":     "#313150",
    "accent":       "#7c3aed",
    "accent_hover": "#6d28d9",
    "success":      "#22c55e",
    "danger":       "#ef4444",
    "warning":      "#f59e0b",
    "text":         "#e2e8f0",
    "text_dim":     "#94a3b8",
    "border":       "#3f3f5f",
    "white":        "#ffffff",
}


class AutoSortApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Sort - File Organizer | by emarcj0-debug")
        self.root.geometry("820x680")
        self.root.minsize(700, 550)
        self.root.configure(bg=COLORS["bg_dark"])

        # Set app icon (optional, won't error if missing)
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass

        self.sorter = AutoSorter()
        self.sorter.set_log_callback(self.log_message)
        self.selected_folder = tk.StringVar(value=self.sorter.config.get("watch_folder", ""))
        self.is_watching = False

        self._build_styles()
        self._build_ui()

    # ─── Styles ───────────────────────────────────────────────────────────

    def _build_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Dark.TFrame", background=COLORS["bg_dark"])
        style.configure("Medium.TFrame", background=COLORS["bg_medium"])
        style.configure("Card.TFrame", background=COLORS["bg_light"], relief="flat")

        style.configure("Title.TLabel",
                        background=COLORS["bg_dark"],
                        foreground=COLORS["white"],
                        font=("Segoe UI", 20, "bold"))

        style.configure("Subtitle.TLabel",
                        background=COLORS["bg_dark"],
                        foreground=COLORS["text_dim"],
                        font=("Segoe UI", 10))

        style.configure("Heading.TLabel",
                        background=COLORS["bg_dark"],
                        foreground=COLORS["text"],
                        font=("Segoe UI", 12, "bold"))

        style.configure("Info.TLabel",
                        background=COLORS["bg_dark"],
                        foreground=COLORS["text_dim"],
                        font=("Segoe UI", 9))

        style.configure("Status.TLabel",
                        background=COLORS["bg_dark"],
                        foreground=COLORS["text_dim"],
                        font=("Segoe UI", 9))

        style.configure("FolderPath.TLabel",
                        background=COLORS["bg_light"],
                        foreground=COLORS["text"],
                        font=("Segoe UI", 10))

        # Buttons
        style.configure("Accent.TButton",
                        background=COLORS["accent"],
                        foreground=COLORS["white"],
                        font=("Segoe UI", 10, "bold"),
                        padding=(16, 8),
                        borderwidth=0)
        style.map("Accent.TButton",
                  background=[("active", COLORS["accent_hover"])])

        style.configure("Success.TButton",
                        background=COLORS["success"],
                        foreground=COLORS["white"],
                        font=("Segoe UI", 10, "bold"),
                        padding=(16, 8),
                        borderwidth=0)
        style.map("Success.TButton",
                  background=[("active", "#16a34a")])

        style.configure("Danger.TButton",
                        background=COLORS["danger"],
                        foreground=COLORS["white"],
                        font=("Segoe UI", 10, "bold"),
                        padding=(16, 8),
                        borderwidth=0)
        style.map("Danger.TButton",
                  background=[("active", "#dc2626")])

        style.configure("Secondary.TButton",
                        background=COLORS["bg_light"],
                        foreground=COLORS["text"],
                        font=("Segoe UI", 10),
                        padding=(16, 8),
                        borderwidth=0)
        style.map("Secondary.TButton",
                  background=[("active", COLORS["border"])])

    # ─── UI Layout ────────────────────────────────────────────────────────

    def _build_ui(self):
        main = ttk.Frame(self.root, style="Dark.TFrame")
        main.pack(fill=tk.BOTH, expand=True, padx=20, pady=16)

        # ── Header ──
        header = ttk.Frame(main, style="Dark.TFrame")
        header.pack(fill=tk.X, pady=(0, 16))

        ttk.Label(header, text="📂 Auto Sort", style="Title.TLabel").pack(side=tk.LEFT)
        ttk.Label(header, text="Automatic File Organizer", style="Subtitle.TLabel").pack(side=tk.LEFT, padx=(12, 0), pady=(8, 0))

        self.status_label = ttk.Label(header, text="● Idle", style="Status.TLabel")
        self.status_label.pack(side=tk.RIGHT, pady=(8, 0))

        # ── Separator ──
        sep = tk.Frame(main, bg=COLORS["border"], height=1)
        sep.pack(fill=tk.X, pady=(0, 16))

        # ── Folder Selection ──
        folder_frame = ttk.Frame(main, style="Dark.TFrame")
        folder_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(folder_frame, text="Target Folder", style="Heading.TLabel").pack(anchor=tk.W)
        ttk.Label(folder_frame, text="Select the folder to organize. Files will be sorted into subfolders.", style="Info.TLabel").pack(anchor=tk.W, pady=(2, 6))

        path_row = ttk.Frame(folder_frame, style="Dark.TFrame")
        path_row.pack(fill=tk.X)

        self.folder_entry = tk.Entry(
            path_row,
            textvariable=self.selected_folder,
            font=("Segoe UI", 10),
            bg=COLORS["bg_light"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="flat",
            bd=8
        )
        self.folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=2)

        ttk.Button(path_row, text="Browse...", style="Secondary.TButton",
                   command=self.browse_folder).pack(side=tk.RIGHT, padx=(8, 0))

        # ── Action Buttons ──
        btn_frame = ttk.Frame(main, style="Dark.TFrame")
        btn_frame.pack(fill=tk.X, pady=(0, 12))

        self.sort_btn = ttk.Button(btn_frame, text="⚡ Sort Now", style="Accent.TButton",
                                    command=self.sort_now)
        self.sort_btn.pack(side=tk.LEFT)

        self.watch_btn = ttk.Button(btn_frame, text="👁 Start Watching", style="Success.TButton",
                                     command=self.toggle_watch)
        self.watch_btn.pack(side=tk.LEFT, padx=(8, 0))

        ttk.Button(btn_frame, text="📋 Categories", style="Secondary.TButton",
                   command=self.show_categories).pack(side=tk.LEFT, padx=(8, 0))

        ttk.Button(btn_frame, text="⚙ Preferences", style="Secondary.TButton",
                   command=self.show_preferences).pack(side=tk.LEFT, padx=(8, 0))

        ttk.Button(btn_frame, text="❓ Tutorial", style="Secondary.TButton",
                   command=self.show_tutorial).pack(side=tk.LEFT, padx=(8, 0))

        ttk.Button(btn_frame, text="🗑 Clear Log", style="Secondary.TButton",
                   command=self.clear_log).pack(side=tk.RIGHT)

        # ── Log Area ──
        log_frame = ttk.Frame(main, style="Dark.TFrame")
        log_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(log_frame, text="Activity Log", style="Heading.TLabel").pack(anchor=tk.W, pady=(0, 6))

        self.log_area = scrolledtext.ScrolledText(
            log_frame,
            font=("Consolas", 10),
            bg=COLORS["bg_medium"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="flat",
            bd=10,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.log_area.pack(fill=tk.BOTH, expand=True)

        # Configure log text tags
        self.log_area.tag_configure("success", foreground=COLORS["success"])
        self.log_area.tag_configure("error", foreground=COLORS["danger"])
        self.log_area.tag_configure("info", foreground=COLORS["text_dim"])
        self.log_area.tag_configure("watching", foreground=COLORS["warning"])
        self.log_area.tag_configure("timestamp", foreground=COLORS["text_dim"])

        # ── Footer ──
        footer = ttk.Frame(main, style="Dark.TFrame")
        footer.pack(fill=tk.X, pady=(10, 0))

        deep_mode = "ON" if self.sorter.config.get("deep_sort", False) else "OFF"
        self.footer_label = ttk.Label(footer,
                  text=f"{len(self.sorter.config['categories'])} categories  •  {sum(len(v) for v in self.sorter.config['categories'].values())} file types  •  Deep Sort: {deep_mode}",
                  style="Info.TLabel")
        self.footer_label.pack(side=tk.LEFT)

        # ── Credit Bar (always visible, outside main scrollable area) ──
        credit_bar = tk.Frame(self.root, bg=COLORS["bg_medium"], height=30)
        credit_bar.pack(fill=tk.X, side=tk.BOTTOM)
        credit_bar.pack_propagate(False)

        tk.Label(credit_bar,
                 text="created by emarcj0-debug",
                 font=("Segoe UI", 9, "bold"),
                 bg=COLORS["bg_medium"],
                 fg=COLORS["accent"]).pack(side=tk.RIGHT, padx=14)

        tk.Label(credit_bar,
                 text="Auto Sort v1.0",
                 font=("Segoe UI", 9),
                 bg=COLORS["bg_medium"],
                 fg=COLORS["text_dim"]).pack(side=tk.LEFT, padx=14)

        # Welcome message
        self.log_message("Welcome to Auto Sort! 🎉")
        self.log_message("Select a folder and click 'Sort Now' or 'Start Watching' to begin.")
        self.log_message("💡 Click the '❓ Tutorial' button for a step-by-step guide.")
        self.log_message("─" * 50)

        # Show tutorial on first launch
        if not self.sorter.config.get("tutorial_shown", False):
            self.root.after(500, self._first_time_tutorial)

    # ─── Actions ──────────────────────────────────────────────────────────

    def _first_time_tutorial(self):
        """Show the tutorial automatically on first launch."""
        answer = messagebox.askyesno(
            "Welcome!",
            "It looks like this is your first time using Auto Sort!\n\n"
            "Would you like to see a quick tutorial?"
        )
        if answer:
            self.show_tutorial()
        # Mark tutorial as shown
        self.sorter.config["tutorial_shown"] = True
        save_config(self.sorter.config)

    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select Folder to Organize")
        if folder:
            self.selected_folder.set(folder)

    def sort_now(self):
        folder = self.selected_folder.get().strip()
        if not folder or not os.path.isdir(folder):
            messagebox.showwarning("No Folder", "Please select a valid folder first.")
            return

        self.log_message(f"⚡ Sorting files in: {folder}")

        def do_sort():
            results = self.sorter.sort_now(folder)
            if not results:
                self.log_message("ℹ No files to sort.")
            else:
                self.log_message(f"✅ Done! Sorted {len(results)} file(s).")

        threading.Thread(target=do_sort, daemon=True).start()

    def toggle_watch(self):
        if self.is_watching:
            self.sorter.stop_watching()
            self.is_watching = False
            self.watch_btn.configure(text="👁 Start Watching", style="Success.TButton")
            self.status_label.configure(text="● Idle", foreground=COLORS["text_dim"])
        else:
            folder = self.selected_folder.get().strip()
            if not folder or not os.path.isdir(folder):
                messagebox.showwarning("No Folder", "Please select a valid folder first.")
                return

            self.sorter.start_watching(folder)
            self.is_watching = True
            self.watch_btn.configure(text="⏹ Stop Watching", style="Danger.TButton")
            self.status_label.configure(text="● Watching", foreground=COLORS["success"])

    def show_categories(self):
        """Show a window with all categories and their file extensions."""
        win = tk.Toplevel(self.root)
        win.title("File Categories")
        win.geometry("550x500")
        win.configure(bg=COLORS["bg_dark"])
        win.transient(self.root)

        ttk.Label(win, text="📋 File Categories", style="Title.TLabel").pack(padx=16, pady=(16, 4))
        ttk.Label(win, text="Files are sorted into these folders based on extension:", style="Info.TLabel").pack(padx=16, pady=(0, 12))

        # Scrollable text area
        text = scrolledtext.ScrolledText(
            win,
            font=("Consolas", 10),
            bg=COLORS["bg_medium"],
            fg=COLORS["text"],
            relief="flat",
            bd=10,
            wrap=tk.WORD,
            state=tk.NORMAL
        )
        text.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))

        text.tag_configure("category", foreground=COLORS["accent"], font=("Consolas", 11, "bold"))
        text.tag_configure("extensions", foreground=COLORS["text_dim"])

        deep = self.sorter.config.get("deep_sort", False)
        subfolder_names = self.sorter.config.get("subfolder_names", DEFAULT_SUBFOLDER_NAMES)

        for category, extensions in sorted(self.sorter.config["categories"].items()):
            text.insert(tk.END, f"📁 {category}\n", "category")
            if deep:
                # Group extensions by their subfolder name
                sub_groups = {}
                for ext in extensions:
                    sub = subfolder_names.get(ext, ext.lstrip(".").upper() + " Files")
                    sub_groups.setdefault(sub, []).append(ext)
                for sub, exts in sorted(sub_groups.items()):
                    text.insert(tk.END, f"   └─ {sub}/  ({', '.join(exts)})\n", "extensions")
            else:
                text.insert(tk.END, f"   {', '.join(extensions)}\n", "extensions")
            text.insert(tk.END, "\n")

        text.configure(state=tk.DISABLED)

    def show_preferences(self):
        """Show a preferences window with Deep Sort toggle and preview."""
        win = tk.Toplevel(self.root)
        win.title("Preferences")
        win.geometry("650x580")
        win.configure(bg=COLORS["bg_dark"])
        win.transient(self.root)
        win.resizable(False, False)

        # ── Header ──
        ttk.Label(win, text="⚙ Preferences", style="Title.TLabel").pack(padx=20, pady=(20, 4))
        ttk.Label(win, text="Customize how Auto Sort organizes your files.", style="Info.TLabel").pack(padx=20, pady=(0, 12))

        tk.Frame(win, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=20, pady=(0, 16))

        # ── Deep Sort Section ──
        ds_frame = ttk.Frame(win, style="Dark.TFrame")
        ds_frame.pack(fill=tk.X, padx=20, pady=(0, 8))

        ttk.Label(ds_frame, text="📂 Deep Sort", style="Heading.TLabel").pack(anchor=tk.W)
        ttk.Label(ds_frame, text=(
            "When enabled, files are further organized into subfolders by type.\n"
            "Example: Documents/PDF/, Documents/Word/, Images/PNG/, Images/JPEG/"
        ), style="Info.TLabel").pack(anchor=tk.W, pady=(2, 8))

        # Toggle
        deep_sort_var = tk.BooleanVar(value=self.sorter.config.get("deep_sort", False))

        toggle_frame = ttk.Frame(win, style="Dark.TFrame")
        toggle_frame.pack(fill=tk.X, padx=20, pady=(0, 12))

        def on_toggle():
            is_on = deep_sort_var.get()
            toggle_label.configure(
                text="Deep Sort: ON ✅" if is_on else "Deep Sort: OFF",
                foreground=COLORS["success"] if is_on else COLORS["text_dim"]
            )
            update_preview()

        toggle_btn = tk.Checkbutton(
            toggle_frame,
            variable=deep_sort_var,
            command=on_toggle,
            bg=COLORS["bg_dark"],
            activebackground=COLORS["bg_dark"],
            selectcolor=COLORS["bg_light"],
            bd=0,
            highlightthickness=0
        )
        toggle_btn.pack(side=tk.LEFT)

        is_on = deep_sort_var.get()
        toggle_label = ttk.Label(
            toggle_frame,
            text="Deep Sort: ON ✅" if is_on else "Deep Sort: OFF",
            style="Heading.TLabel",
            foreground=COLORS["success"] if is_on else COLORS["text_dim"]
        )
        toggle_label.pack(side=tk.LEFT, padx=(4, 0))

        # ── Preview ──
        tk.Frame(win, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=20, pady=(4, 12))

        ttk.Label(win, text="Preview — Folder Structure", style="Heading.TLabel").pack(anchor=tk.W, padx=20, pady=(0, 6))

        preview_text = scrolledtext.ScrolledText(
            win,
            font=("Consolas", 10),
            bg=COLORS["bg_medium"],
            fg=COLORS["text"],
            relief="flat",
            bd=10,
            wrap=tk.WORD,
            state=tk.NORMAL,
            height=14
        )
        preview_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 12))

        preview_text.tag_configure("folder", foreground=COLORS["accent"], font=("Consolas", 10, "bold"))
        preview_text.tag_configure("subfolder", foreground=COLORS["warning"])
        preview_text.tag_configure("file", foreground=COLORS["text_dim"])
        preview_text.tag_configure("arrow", foreground=COLORS["border"])

        # Example files for the preview
        example_files = {
            "Documents": [
                ("report.pdf", ".pdf"), ("notes.txt", ".txt"), ("budget.xlsx", ".xlsx"),
                ("slides.pptx", ".pptx"), ("data.csv", ".csv"),
            ],
            "Images": [
                ("photo.jpg", ".jpg"), ("logo.png", ".png"), ("banner.gif", ".gif"),
                ("icon.svg", ".svg"),
            ],
            "Music": [
                ("song.mp3", ".mp3"), ("track.flac", ".flac"), ("voice.wav", ".wav"),
            ],
            "Videos": [
                ("movie.mp4", ".mp4"), ("clip.avi", ".avi"),
            ],
            "Archives": [
                ("backup.zip", ".zip"), ("package.rar", ".rar"),
            ],
        }

        subfolder_names = self.sorter.config.get("subfolder_names", DEFAULT_SUBFOLDER_NAMES)

        def update_preview():
            deep = deep_sort_var.get()
            preview_text.configure(state=tk.NORMAL)
            preview_text.delete(1.0, tk.END)

            preview_text.insert(tk.END, "Your Folder/\n", "folder")

            for category, files in example_files.items():
                preview_text.insert(tk.END, f"  ├── 📁 {category}/\n", "folder")

                if deep:
                    # Group by subfolder
                    sub_groups = {}
                    for fname, ext in files:
                        sub = subfolder_names.get(ext, ext.lstrip(".").upper() + " Files")
                        sub_groups.setdefault(sub, []).append(fname)

                    subs = list(sub_groups.items())
                    for si, (sub, fnames) in enumerate(subs):
                        is_last_sub = (si == len(subs) - 1)
                        branch = "└──" if is_last_sub else "├──"
                        preview_text.insert(tk.END, f"  │     {branch} 📂 {sub}/\n", "subfolder")
                        for fi, fname in enumerate(fnames):
                            is_last_file = (fi == len(fnames) - 1)
                            connector = "    " if is_last_sub else "│   "
                            fbranch = "└──" if is_last_file else "├──"
                            preview_text.insert(tk.END, f"  │     {connector}  {fbranch} {fname}\n", "file")
                else:
                    for fi, (fname, ext) in enumerate(files):
                        is_last = (fi == len(files) - 1)
                        fbranch = "└──" if is_last else "├──"
                        preview_text.insert(tk.END, f"  │     {fbranch} {fname}\n", "file")

            preview_text.configure(state=tk.DISABLED)

        update_preview()

        # ── Save / Cancel ──
        btn_frame = ttk.Frame(win, style="Dark.TFrame")
        btn_frame.pack(fill=tk.X, padx=20, pady=(0, 16))

        def save_prefs():
            self.sorter.config["deep_sort"] = deep_sort_var.get()
            save_config(self.sorter.config)
            # Update footer
            deep_mode = "ON" if deep_sort_var.get() else "OFF"
            self.footer_label.configure(
                text=f"{len(self.sorter.config['categories'])} categories  •  "
                     f"{sum(len(v) for v in self.sorter.config['categories'].values())} file types  •  Deep Sort: {deep_mode}"
            )
            status = "enabled" if deep_sort_var.get() else "disabled"
            self.log_message(f"⚙ Deep Sort {status}.")
            win.destroy()

        ttk.Button(btn_frame, text="💾 Save", style="Accent.TButton",
                   command=save_prefs).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Cancel", style="Secondary.TButton",
                   command=win.destroy).pack(side=tk.LEFT, padx=(8, 0))

    def show_tutorial(self):
        """Show an interactive step-by-step tutorial window."""
        win = tk.Toplevel(self.root)
        win.title("Auto Sort - Tutorial")
        win.geometry("680x620")
        win.configure(bg=COLORS["bg_dark"])
        win.transient(self.root)
        win.resizable(False, False)

        # ── Tutorial Steps Data ──
        steps = [
            {
                "title": "Welcome to Auto Sort! 🎉",
                "text": (
                    "Auto Sort automatically organizes your messy files into "
                    "neatly categorized folders.\n\n"
                    "It supports 15+ categories including Images, Documents, "
                    "Videos, Music, Code, Archives, and more!\n\n"
                    "Let's walk through how to use it in 5 simple steps."
                ),
                "image": None,
            },
            {
                "title": "Step 1: Select a Folder 📁",
                "text": (
                    "Click the \"Browse...\" button on the main screen to pick "
                    "the folder you want to organize.\n\n"
                    "This could be your Downloads folder, Desktop, or any folder "
                    "full of unsorted files.\n\n"
                    "A file picker dialog will open — navigate to your folder "
                    "and click \"Select Folder\"."
                ),
                "image": "Images/select-a-folder.PNG",
            },
            {
                "title": "Step 2: Sort Now ⚡",
                "text": (
                    "Once you've selected a folder, click the \"⚡ Sort Now\" "
                    "button to instantly sort ALL existing files.\n\n"
                    "Auto Sort will:\n"
                    "  •  Scan every file in the folder\n"
                    "  •  Create category subfolders (Images, Documents, etc.)\n"
                    "  •  Move each file to the right folder\n\n"
                    "Check the Activity Log to see what was sorted!"
                ),
                "image": "Images/sort-now.PNG",
            },
            {
                "title": "Step 3: Start Watching 👁",
                "text": (
                    "Want files to be sorted automatically as they arrive?\n\n"
                    "Click \"👁 Start Watching\" and Auto Sort will monitor "
                    "your folder in real-time.\n\n"
                    "Whenever a new file appears (e.g. a download finishes), "
                    "it gets sorted instantly into the right folder!\n\n"
                    "The status will change to \"● Watching\" in green.\n"
                    "Click \"⏹ Stop Watching\" when you're done."
                ),
                "image": "Images/start-watching.PNG",
            },
            {
                "title": "Step 4: Preferences ⚙",
                "text": (
                    "Click \"⚙ Preferences\" to customize how sorting works.\n\n"
                    "🔀 Deep Sort — The most powerful feature!\n"
                    "When enabled, files are further sorted into subfolders "
                    "by their specific type inside each category.\n\n"
                    "For example, with Deep Sort ON:\n"
                    "  📁 Documents/\n"
                    "      └─ 📂 PDF/        → report.pdf, invoice.pdf\n"
                    "      └─ 📂 Word/       → letter.docx, resume.doc\n"
                    "      └─ 📂 Excel/      → budget.xlsx, data.xls\n"
                    "      └─ 📂 CSV/        → export.csv\n\n"
                    "  📁 Images/\n"
                    "      └─ 📂 JPEG/       → photo.jpg\n"
                    "      └─ 📂 PNG/        → screenshot.png\n\n"
                    "Toggle it on in Preferences and hit Save!"
                ),
                "image": None,
            },
            {
                "title": "Step 5: Tips & Extras 💡",
                "text": (
                    "Here are some extra tips:\n\n"
                    "📋 Categories — Click this button to see all file types "
                    "and which folders they go to.\n\n"
                    "⚙ Preferences — Toggle Deep Sort and customize behavior.\n\n"
                    "🗑 Clear Log — Clears the activity log.\n\n"
                    "📁 Duplicate files — If a file with the same name already "
                    "exists, Auto Sort adds a number like \"photo (1).jpg\".\n\n"
                    "📦 Unknown files — Files with unrecognized extensions are "
                    "moved to an \"Other\" folder.\n\n"
                    "That's it! You're ready to go. Enjoy a clean folder! 🚀\n\n"
                    "— created by emarcj0-debug"
                ),
                "image": None,
            },
        ]

        total_steps = len(steps)
        current_step = [0]  # mutable so inner functions can modify

        # ── Keep image references alive ──
        win._tutorial_images = {}

        # ── Preload images ──
        for i, step in enumerate(steps):
            if step["image"]:
                try:
                    img_path = get_resource_path(step["image"])
                    pil_img = Image.open(img_path)
                    # Resize to fit nicely (max 600 wide, keep aspect ratio)
                    max_w = 600
                    if pil_img.width > max_w:
                        ratio = max_w / pil_img.width
                        new_h = int(pil_img.height * ratio)
                        pil_img = pil_img.resize((max_w, new_h), Image.LANCZOS)
                    # Cap height too
                    max_h = 220
                    if pil_img.height > max_h:
                        ratio = max_h / pil_img.height
                        new_w = int(pil_img.width * ratio)
                        pil_img = pil_img.resize((new_w, max_h), Image.LANCZOS)
                    win._tutorial_images[i] = ImageTk.PhotoImage(pil_img)
                except Exception:
                    win._tutorial_images[i] = None
            else:
                win._tutorial_images[i] = None

        # ── Header ──
        hdr = ttk.Frame(win, style="Dark.TFrame")
        hdr.pack(fill=tk.X, padx=24, pady=(20, 0))

        ttk.Label(hdr, text="❓ Tutorial", style="Title.TLabel").pack(side=tk.LEFT)

        step_counter = ttk.Label(hdr, text=f"Step 1 of {total_steps}", style="Subtitle.TLabel")
        step_counter.pack(side=tk.RIGHT, pady=(8, 0))

        # ── Separator ──
        tk.Frame(win, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=24, pady=(14, 0))

        # ── Progress bar (dots) ──
        dots_frame = ttk.Frame(win, style="Dark.TFrame")
        dots_frame.pack(fill=tk.X, padx=24, pady=(12, 0))

        dot_labels = []
        for i in range(total_steps):
            dot = tk.Label(dots_frame, text="●", font=("Segoe UI", 12),
                           bg=COLORS["bg_dark"],
                           fg=COLORS["accent"] if i == 0 else COLORS["border"])
            dot.pack(side=tk.LEFT, padx=4)
            dot_labels.append(dot)

        # ── Content Area ──
        content_frame = ttk.Frame(win, style="Dark.TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=(12, 0))

        title_label = ttk.Label(content_frame, text="", style="Heading.TLabel",
                                font=("Segoe UI", 15, "bold"))
        title_label.pack(anchor=tk.W, pady=(0, 8))

        # Image label
        image_label = tk.Label(content_frame, bg=COLORS["bg_dark"], bd=0)
        image_label.pack(pady=(0, 8))

        # Text
        text_label = tk.Label(
            content_frame,
            text="",
            font=("Segoe UI", 11),
            bg=COLORS["bg_dark"],
            fg=COLORS["text"],
            wraplength=620,
            justify=tk.LEFT,
            anchor="nw"
        )
        text_label.pack(fill=tk.BOTH, expand=True, anchor="nw")

        # ── Navigation Buttons ──
        nav_frame = ttk.Frame(win, style="Dark.TFrame")
        nav_frame.pack(fill=tk.X, padx=24, pady=(12, 20))

        prev_btn = ttk.Button(nav_frame, text="← Previous", style="Secondary.TButton",
                              command=lambda: go_step(-1))
        prev_btn.pack(side=tk.LEFT)

        close_btn = ttk.Button(nav_frame, text="Close", style="Secondary.TButton",
                               command=win.destroy)
        close_btn.pack(side=tk.LEFT, padx=(8, 0))

        next_btn = ttk.Button(nav_frame, text="Next →", style="Accent.TButton",
                              command=lambda: go_step(1))
        next_btn.pack(side=tk.RIGHT)

        def update_view():
            idx = current_step[0]
            s = steps[idx]

            # Update counter
            step_counter.configure(text=f"Step {idx + 1} of {total_steps}")

            # Update dots
            for j, dot in enumerate(dot_labels):
                dot.configure(fg=COLORS["accent"] if j == idx else COLORS["border"])

            # Update title
            title_label.configure(text=s["title"])

            # Update image
            img = win._tutorial_images.get(idx)
            if img:
                image_label.configure(image=img)
                image_label.pack(pady=(0, 8))
            else:
                image_label.configure(image="")
                image_label.pack_forget()

            # Update text
            text_label.configure(text=s["text"])

            # Update button states
            if idx == 0:
                prev_btn.state(["disabled"])
            else:
                prev_btn.state(["!disabled"])

            if idx == total_steps - 1:
                next_btn.configure(text="✅ Got it!")
            else:
                next_btn.configure(text="Next →")

        def go_step(direction):
            new_idx = current_step[0] + direction
            if new_idx < 0:
                return
            if new_idx >= total_steps:
                win.destroy()
                return
            current_step[0] = new_idx
            update_view()

        # Show first step
        update_view()

    def clear_log(self):
        self.log_area.configure(state=tk.NORMAL)
        self.log_area.delete(1.0, tk.END)
        self.log_area.configure(state=tk.DISABLED)

    def log_message(self, message):
        """Thread-safe logging to the text area."""
        def _log():
            self.log_area.configure(state=tk.NORMAL)
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.log_area.insert(tk.END, f"[{timestamp}] ", "timestamp")

            # Color based on message content
            if message.startswith("✔") or message.startswith("✅"):
                tag = "success"
            elif message.startswith("✘"):
                tag = "error"
            elif message.startswith("👁"):
                tag = "watching"
            else:
                tag = "info"

            self.log_area.insert(tk.END, f"{message}\n", tag)
            self.log_area.see(tk.END)
            self.log_area.configure(state=tk.DISABLED)

        self.root.after(0, _log)

    def on_close(self):
        """Clean up when closing the app."""
        if self.is_watching:
            self.sorter.stop_watching()
        self.root.destroy()


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    app = AutoSortApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
