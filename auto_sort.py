"""
Auto Sort - Automatic File Organizer
Watches a folder and automatically sorts files into categorized subfolders.
"""

import os
import shutil
import time
import threading
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# ─── File Category Definitions ───────────────────────────────────────────────

DEFAULT_CATEGORIES = {
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp",
        ".tiff", ".tif", ".ico", ".heic", ".heif", ".raw", ".psd"
    ],
    "Documents": [
        ".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls",
        ".xlsx", ".ppt", ".pptx", ".csv", ".tex", ".epub", ".pages"
    ],
    "Videos": [
        ".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm",
        ".m4v", ".mpg", ".mpeg", ".3gp", ".vob"
    ],
    "Music": [
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a",
        ".opus", ".aiff", ".mid", ".midi"
    ],
    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz",
        ".iso", ".cab", ".tgz"
    ],
    "Code": [
        ".py", ".js", ".ts", ".html", ".css", ".java", ".cpp",
        ".c", ".h", ".cs", ".php", ".rb", ".go", ".rs", ".swift",
        ".kt", ".lua", ".r", ".sql", ".json", ".xml", ".yaml",
        ".yml", ".toml", ".ini", ".cfg", ".sh", ".bat", ".ps1"
    ],
    "Executables": [
        ".exe", ".msi", ".app", ".dmg", ".deb", ".rpm", ".apk",
        ".bin", ".run"
    ],
    "Fonts": [
        ".ttf", ".otf", ".woff", ".woff2", ".eot", ".fon"
    ],
    "3D Models": [
        ".obj", ".fbx", ".stl", ".blend", ".3ds", ".dae", ".glb", ".gltf"
    ],
    "Design": [
        ".ai", ".sketch", ".fig", ".xd", ".indd", ".cdr"
    ],
    "Spreadsheets": [
        ".ods", ".numbers", ".tsv"
    ],
    "Databases": [
        ".db", ".sqlite", ".sqlite3", ".mdb", ".accdb"
    ],
    "Disk Images": [
        ".img", ".vmdk", ".vhd", ".vdi"
    ],
    "Torrents": [
        ".torrent"
    ]
}

# ─── Deep Sort Subfolder Names ───────────────────────────────────────────────
# Maps file extensions to human-readable subfolder names for deep sorting.
# Extensions not listed here will use the extension itself (e.g. ".xyz" → "XYZ Files")

DEFAULT_SUBFOLDER_NAMES = {
    # Documents
    ".pdf":   "PDF",
    ".doc":   "Word",
    ".docx":  "Word",
    ".txt":   "Text",
    ".rtf":   "Rich Text",
    ".odt":   "OpenDocument",
    ".xls":   "Excel",
    ".xlsx":  "Excel",
    ".ppt":   "PowerPoint",
    ".pptx":  "PowerPoint",
    ".csv":   "CSV",
    ".tex":   "LaTeX",
    ".epub":  "eBook",
    ".pages": "Pages",
    # Spreadsheets
    ".ods":     "OpenDocument Spreadsheet",
    ".numbers": "Numbers",
    ".tsv":     "TSV",
    # Images
    ".jpg":  "JPEG",
    ".jpeg": "JPEG",
    ".png":  "PNG",
    ".gif":  "GIF",
    ".bmp":  "Bitmap",
    ".svg":  "SVG",
    ".webp": "WebP",
    ".tiff": "TIFF",
    ".tif":  "TIFF",
    ".ico":  "Icons",
    ".heic": "HEIC",
    ".heif": "HEIC",
    ".raw":  "RAW",
    ".psd":  "Photoshop",
    # Videos
    ".mp4":  "MP4",
    ".avi":  "AVI",
    ".mkv":  "MKV",
    ".mov":  "MOV",
    ".wmv":  "WMV",
    ".flv":  "FLV",
    ".webm": "WebM",
    ".m4v":  "M4V",
    ".mpg":  "MPEG",
    ".mpeg": "MPEG",
    ".3gp":  "3GP",
    ".vob":  "VOB",
    # Music
    ".mp3":  "MP3",
    ".wav":  "WAV",
    ".flac": "FLAC",
    ".aac":  "AAC",
    ".ogg":  "OGG",
    ".wma":  "WMA",
    ".m4a":  "M4A",
    ".opus": "Opus",
    ".aiff": "AIFF",
    ".mid":  "MIDI",
    ".midi": "MIDI",
    # Archives
    ".zip": "ZIP",
    ".rar": "RAR",
    ".7z":  "7-Zip",
    ".tar": "TAR",
    ".gz":  "GZip",
    ".bz2": "BZip2",
    ".xz":  "XZ",
    ".iso": "ISO",
    ".cab": "CAB",
    ".tgz": "TGZ",
    # Code
    ".py":   "Python",
    ".js":   "JavaScript",
    ".ts":   "TypeScript",
    ".html": "HTML",
    ".css":  "CSS",
    ".java": "Java",
    ".cpp":  "C++",
    ".c":    "C",
    ".h":    "C Headers",
    ".cs":   "C#",
    ".php":  "PHP",
    ".rb":   "Ruby",
    ".go":   "Go",
    ".rs":   "Rust",
    ".swift":"Swift",
    ".kt":   "Kotlin",
    ".lua":  "Lua",
    ".r":    "R",
    ".sql":  "SQL",
    ".json": "JSON",
    ".xml":  "XML",
    ".yaml": "YAML",
    ".yml":  "YAML",
    ".toml": "TOML",
    ".ini":  "Config",
    ".cfg":  "Config",
    ".sh":   "Shell Script",
    ".bat":  "Batch Script",
    ".ps1":  "PowerShell",
    # Executables
    ".exe": "EXE",
    ".msi": "MSI Installer",
    ".app": "macOS App",
    ".dmg": "DMG",
    ".deb": "DEB Package",
    ".rpm": "RPM Package",
    ".apk": "Android APK",
    ".bin": "Binary",
    ".run": "Linux Installer",
    # Fonts
    ".ttf":   "TrueType",
    ".otf":   "OpenType",
    ".woff":  "WOFF",
    ".woff2": "WOFF2",
    ".eot":   "EOT",
    ".fon":   "FON",
    # 3D Models
    ".obj":   "OBJ",
    ".fbx":   "FBX",
    ".stl":   "STL",
    ".blend": "Blender",
    ".3ds":   "3DS",
    ".dae":   "Collada",
    ".glb":   "glTF Binary",
    ".gltf":  "glTF",
    # Design
    ".ai":     "Illustrator",
    ".sketch": "Sketch",
    ".fig":    "Figma",
    ".xd":     "Adobe XD",
    ".indd":   "InDesign",
    ".cdr":    "CorelDRAW",
    # Databases
    ".db":      "Database",
    ".sqlite":  "SQLite",
    ".sqlite3": "SQLite",
    ".mdb":     "Access",
    ".accdb":   "Access",
    # Disk Images
    ".img":  "Disk Image",
    ".vmdk": "VMware Disk",
    ".vhd":  "Virtual HD",
    ".vdi":  "VirtualBox Disk",
    # Torrents
    ".torrent": "Torrent",
}

CONFIG_FILE = "auto_sort_config.json"


def get_config_path():
    """Get the path to the config file (next to the script)."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), CONFIG_FILE)


def load_config():
    """Load configuration from JSON file."""
    config_path = get_config_path()
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            return json.load(f)
    return {
        "categories": DEFAULT_CATEGORIES,
        "watch_folder": "",
        "sort_unknown": True,
        "unknown_folder": "Other",
        "deep_sort": False,
        "subfolder_names": DEFAULT_SUBFOLDER_NAMES
    }


def save_config(config):
    """Save configuration to JSON file."""
    config_path = get_config_path()
    with open(config_path, "w") as f:
        json.dump(config, f, indent=4)


def get_category(filename, categories, sort_unknown=True, unknown_folder="Other"):
    """Determine which category a file belongs to based on its extension."""
    ext = Path(filename).suffix.lower()
    if not ext:
        return None

    for category, extensions in categories.items():
        if ext in extensions:
            return category

    if sort_unknown:
        return unknown_folder
    return None


def get_subfolder_name(filename, subfolder_names):
    """Get a human-readable subfolder name for deep sorting based on extension."""
    ext = Path(filename).suffix.lower()
    if ext in subfolder_names:
        return subfolder_names[ext]
    # Fallback: use extension without dot, uppercase (e.g. ".xyz" → "XYZ Files")
    if ext:
        return ext.lstrip(".").upper() + " Files"
    return None


def sort_file(filepath, dest_folder, categories, sort_unknown=True, unknown_folder="Other",
              deep_sort=False, subfolder_names=None, log_callback=None):
    """Sort a single file into the appropriate category folder.
    If deep_sort is True, creates an additional subfolder by file type inside the category.
    """
    if not os.path.isfile(filepath):
        return

    filename = os.path.basename(filepath)

    # Skip hidden files and the config file
    if filename.startswith(".") or filename == CONFIG_FILE:
        return

    category = get_category(filename, categories, sort_unknown, unknown_folder)
    if category is None:
        return

    category_path = os.path.join(dest_folder, category)

    # Deep sort: add a subfolder by file type inside the category
    if deep_sort:
        sub = get_subfolder_name(filename, subfolder_names or DEFAULT_SUBFOLDER_NAMES)
        if sub:
            category_path = os.path.join(category_path, sub)

    os.makedirs(category_path, exist_ok=True)

    dest_path = os.path.join(category_path, filename)

    # Handle duplicate filenames
    if os.path.exists(dest_path):
        name, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(dest_path):
            dest_path = os.path.join(category_path, f"{name} ({counter}){ext}")
            counter += 1

    try:
        shutil.move(filepath, dest_path)
        if deep_sort:
            sub = get_subfolder_name(filename, subfolder_names or DEFAULT_SUBFOLDER_NAMES)
            msg = f"✔ Moved: {filename} → {category}/{sub}/"
        else:
            msg = f"✔ Moved: {filename} → {category}/"
        if log_callback:
            log_callback(msg)
        return msg
    except Exception as e:
        msg = f"✘ Error moving {filename}: {e}"
        if log_callback:
            log_callback(msg)
        return msg


def sort_existing_files(folder, categories, sort_unknown=True, unknown_folder="Other",
                        deep_sort=False, subfolder_names=None, log_callback=None):
    """Sort all existing files in the folder."""
    if not os.path.isdir(folder):
        return []

    results = []
    for item in os.listdir(folder):
        item_path = os.path.join(folder, item)
        if os.path.isfile(item_path):
            result = sort_file(item_path, folder, categories, sort_unknown, unknown_folder,
                               deep_sort, subfolder_names, log_callback)
            if result:
                results.append(result)
    return results


class FileSortHandler(FileSystemEventHandler):
    """Watches for new files and sorts them automatically."""

    def __init__(self, folder, categories, sort_unknown=True, unknown_folder="Other",
                 deep_sort=False, subfolder_names=None, log_callback=None):
        self.folder = folder
        self.categories = categories
        self.sort_unknown = sort_unknown
        self.unknown_folder = unknown_folder
        self.deep_sort = deep_sort
        self.subfolder_names = subfolder_names or DEFAULT_SUBFOLDER_NAMES
        self.log_callback = log_callback

    def on_created(self, event):
        if event.is_directory:
            return
        # Small delay to ensure file is fully written
        time.sleep(0.5)
        sort_file(
            event.src_path,
            self.folder,
            self.categories,
            self.sort_unknown,
            self.unknown_folder,
            self.deep_sort,
            self.subfolder_names,
            self.log_callback
        )

    def on_moved(self, event):
        if event.is_directory:
            return
        # Check if the destination is in the root watch folder (not a subfolder)
        dest_dir = os.path.dirname(event.dest_path)
        if os.path.normpath(dest_dir) == os.path.normpath(self.folder):
            time.sleep(0.5)
            sort_file(
                event.dest_path,
                self.folder,
                self.categories,
                self.sort_unknown,
                self.unknown_folder,
                self.deep_sort,
                self.subfolder_names,
                self.log_callback
            )


class AutoSorter:
    """Main auto-sorter controller."""

    def __init__(self):
        self.observer = None
        self.running = False
        self.config = load_config()
        self.log_callback = None

    def set_log_callback(self, callback):
        self.log_callback = callback

    def start_watching(self, folder):
        """Start watching a folder for new files."""
        if self.running:
            self.stop_watching()

        self.config["watch_folder"] = folder
        save_config(self.config)

        handler = FileSortHandler(
            folder,
            self.config["categories"],
            self.config.get("sort_unknown", True),
            self.config.get("unknown_folder", "Other"),
            self.config.get("deep_sort", False),
            self.config.get("subfolder_names", DEFAULT_SUBFOLDER_NAMES),
            self.log_callback
        )

        self.observer = Observer()
        self.observer.schedule(handler, folder, recursive=False)
        self.observer.start()
        self.running = True

        mode = "Deep Sort" if self.config.get("deep_sort", False) else "Normal"
        if self.log_callback:
            self.log_callback(f"👁 Watching: {folder} ({mode} mode)")

    def stop_watching(self):
        """Stop watching the folder."""
        if self.observer and self.running:
            self.observer.stop()
            self.observer.join()
            self.running = False
            if self.log_callback:
                self.log_callback("⏹ Stopped watching.")

    def sort_now(self, folder):
        """Sort all existing files in the folder immediately."""
        return sort_existing_files(
            folder,
            self.config["categories"],
            self.config.get("sort_unknown", True),
            self.config.get("unknown_folder", "Other"),
            self.config.get("deep_sort", False),
            self.config.get("subfolder_names", DEFAULT_SUBFOLDER_NAMES),
            self.log_callback
        )
