# Python Windows Explorer

A fast, lightweight file explorer for Windows built with Python, PyQt6, and WinAPI integration.

## Features

- **Fast File Browsing**: Navigate directories quickly with an intuitive interface
- **Custom Editor Integration**: Open files with your preferred editors defined in settings
- **Flexible Sorting & Grouping**: Sort and group files by name, size, date, type, or extension
- **Windows Context Menu**: Right-click on folders to open them directly in the application
- **Native Windows Integration**: Uses Windows shell operations for icons, file types, and recycle bin
- **Hidden & System Files**: Toggle visibility of hidden and system files
- **Quick Actions**: Open in Explorer, open in Terminal, and more

## Installation

### Prerequisites

- Python 3.10 or higher
- Windows OS

### Setup

1. Clone the repository:
```bash
git clone https://github.com/TheN3RO/py_windows_explorer.git
cd py_windows_explorer
```

2. Create and activate a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Post-Installation (pywin32)

After installing pywin32, run the post-install script:
```bash
python venv\Scripts\pywin32_postinstall.py -install
```

## Usage

### Running the Application

```bash
python src\main.py
```

Or open a specific directory:
```bash
python src\main.py "C:\Users\YourName\Documents"
```

### Installing Context Menu Integration

1. Run the application
2. Go to **Tools → Install Context Menu**
3. Right-click any folder in Windows Explorer and select "Open with Python Explorer"

### Adding Custom Editors

1. Open **Tools → Settings**
2. Go to the **Editors** tab
3. Click **Add Editor...**
4. Enter editor name, executable path, and supported file extensions
5. Click **OK** to save

Example editors:
- **Notepad++**: `C:\Program Files\Notepad++\notepad++.exe` (Extensions: `.txt, .py, .js, .json`)
- **VS Code**: `C:\Users\YourName\AppData\Local\Programs\Microsoft VS Code\Code.exe` (Extensions: `*`)
- **Sublime Text**: `C:\Program Files\Sublime Text\sublime_text.exe` (Extensions: `*`)

## Keyboard Shortcuts

- **Ctrl+O**: Open location dialog
- **Ctrl+Q**: Exit application
- **Ctrl+,**: Open settings
- **F5**: Refresh current directory
- **Enter**: Open selected item
- **Backspace**: Go to parent directory

## Project Structure

```
py_windows_explorer/
├── src/
│   ├── core/                 # Core file system logic
│   │   ├── file_manager.py   # File operations and metadata
│   │   ├── sorter.py         # Sorting and grouping
│   │   └── launcher.py       # File launching with editors
│   ├── ui/                   # User interface
│   │   ├── main_window.py    # Main application window
│   │   ├── file_list_view.py # File list display
│   │   └── settings_dialog.py # Settings UI
│   ├── winapi/               # Windows API integration
│   │   ├── shell_ops.py      # Shell operations
│   │   └── context_menu.py   # Context menu registration
│   ├── config/               # Configuration
│   │   └── settings.py       # Settings management
│   └── main.py               # Application entry point
├── tests/                    # Unit tests
├── requirements.txt          # Python dependencies
├── pyproject.toml           # Project configuration
└── README.md                # This file
```

## Configuration

Settings are stored in: `%LOCALAPPDATA%\PyWindowsExplorer\config.json`

You can manually edit this file to change:
- Window geometry
- Sort preferences
- Editor configurations
- Display options

## Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/
```

### Linting

```bash
pylint src/
```

## Building Executable

To create a standalone .exe file:

1. Install PyInstaller:
```bash
pip install pyinstaller
```

2. Build the executable:
```bash
pyinstaller --name="PyWindowsExplorer" --windowed --onefile src\main.py
```

The executable will be in the `dist/` folder.

## Technologies

- **PyQt6**: Modern GUI framework
- **pywin32**: Windows API integration
- **send2trash**: Safe file deletion to Recycle Bin
- **watchdog**: File system monitoring (future feature)
- **Pillow**: Image handling for thumbnails

## Roadmap

- [ ] Navigation history (back/forward buttons)
- [ ] File search functionality
- [ ] Thumbnail previews for images
- [ ] Multiple tabs
- [ ] Drag and drop support
- [ ] Copy/paste/cut operations
- [ ] File system monitoring (auto-refresh)
- [ ] Bookmarks/favorites
- [ ] Dual-pane view
- [ ] Themes support

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**TheN3RO**

## Acknowledgments

- Inspired by traditional file managers like Total Commander, WinRAR, and Windows Explorer
- Built with modern Python tools and best practices

