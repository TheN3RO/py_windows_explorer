# Quick Start Guide

## Installation

1. **Clone and setup**:
```bash
cd c:\gitRepos\py_windows_explorer
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. **Post-install pywin32**:
```bash
python venv\Scripts\pywin32_postinstall.py -install
```

## Running the Application

```bash
python src\main.py
```

Or open a specific folder:
```bash
python src\main.py "C:\Users\YourName\Documents"
```

## First Steps

1. **Navigate**: Use address bar or double-click folders
2. **Add Editors**: Tools → Settings → Editors tab → Add Editor
   - Example: Notepad++ at `C:\Program Files\Notepad++\notepad++.exe`
   - Extensions: `.txt, .py, .json`
3. **Install Context Menu**: Tools → Install Context Menu
4. **Configure Display**: View menu → Show Hidden Files / Show System Files

## Features to Try

- **Sorting**: Use the "Sort" dropdown to sort by name, size, date, etc.
- **Grouping**: Use the "Group" dropdown to group by type, extension, date, size
- **Search**: Type in the search box to filter files by name
- **Context Menu**: Right-click files/folders for quick actions
- **Open With**: Right-click → Open With → Select custom editor

## Keyboard Shortcuts

- `Ctrl+O` - Open location dialog
- `F5` - Refresh current directory
- `Backspace` - Go to parent directory
- `Enter` - Open selected item
- `Ctrl+,` - Settings
- `Ctrl+Q` - Exit

## Troubleshooting

### "Module not found" errors
Run the post-install script:
```bash
python venv\Scripts\pywin32_postinstall.py -install
```

### Context menu not appearing
Try running as administrator when installing the context menu, or use the non-admin option (current user only).

### Application won't start
Verify all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Next Steps

- Read [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) for detailed architecture
- Run tests: `pytest tests/`
- Build executable: See README.md for PyInstaller instructions
