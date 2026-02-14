# Auto Sort - Automatic File Organizer

A desktop application that **automatically sorts files** into organized folders based on file type.

## Features

- 📂 **Auto-Sort Files** — Instantly organize all files in a folder by type
- 👁 **Watch Mode** — Continuously monitors a folder and sorts new files as they appear
- 🎨 **Beautiful Dark UI** — Modern, clean interface built with Tkinter
- 📋 **15+ Categories** — Images, Documents, Videos, Music, Code, Archives, and more
- ⚙️ **Customizable** — Categories and extensions saved in a JSON config file
- 🔄 **Duplicate Handling** — Automatically renames files to avoid overwriting

## Supported File Categories

| Category      | Extensions                                               |
|---------------|----------------------------------------------------------|
| Images        | .jpg, .png, .gif, .bmp, .svg, .webp, .psd, .heic...     |
| Documents     | .pdf, .doc, .docx, .txt, .rtf, .xlsx, .pptx, .csv...    |
| Videos        | .mp4, .avi, .mkv, .mov, .wmv, .flv, .webm...            |
| Music         | .mp3, .wav, .flac, .aac, .ogg, .wma, .m4a...            |
| Archives      | .zip, .rar, .7z, .tar, .gz, .iso...                     |
| Code          | .py, .js, .ts, .html, .css, .java, .cpp, .json...       |
| Executables   | .exe, .msi, .app, .dmg, .deb, .apk...                   |
| Fonts         | .ttf, .otf, .woff, .woff2...                            |
| 3D Models     | .obj, .fbx, .stl, .blend...                             |
| Design        | .ai, .sketch, .fig, .xd, .indd...                       |
| Databases     | .db, .sqlite, .mdb...                                   |
| And more!     | Torrents, Disk Images, Spreadsheets...                   |

## Installation

1. Make sure you have **Python 3.7+** installed
2. Install the required dependency:

```bash
pip install watchdog
```

## Usage

### Run the GUI Application

```bash
python gui.py
```

### How to Use

1. **Click "Browse..."** to select the folder you want to organize
2. **Click "⚡ Sort Now"** to instantly sort all existing files
3. **Click "👁 Start Watching"** to automatically sort new files as they appear
4. **Click "📋 Categories"** to view all supported file categories

### Configuration

The app saves your settings to `auto_sort_config.json`. You can edit this file to:
- Add or remove file categories
- Add new file extensions to existing categories
- Change the "Other" folder name for unknown file types
