# Python Windows Explorer - Development Plan & Architecture

## Project Overview

**Python Windows Explorer** is a fast, lightweight file explorer application for Windows, built using Python with deep Windows API integration. The application provides an alternative to the default Windows Explorer with enhanced features for power users, including custom editor integration, advanced sorting/grouping, and quick navigation tools.

---

## 1. Technology Stack

### Core Technologies

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **GUI Framework** | PyQt6 | Modern, cross-platform GUI with native look & feel, excellent widgets for file browsing |
| **Windows API** | pywin32 | Comprehensive Windows API bindings for shell integration, registry access, and file operations |
| **File Operations** | pathlib + os | Modern Python path handling and file system operations |
| **Safe Deletion** | send2trash | Move files to Recycle Bin instead of permanent deletion |
| **Testing** | pytest + pytest-qt | Unit testing with Qt-specific testing support |

### Supporting Libraries

- **comtypes**: Alternative COM automation when needed
- **Pillow**: Image handling for future thumbnail support
- **watchdog**: File system monitoring for auto-refresh (future feature)

---

## 2. Application Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
│  (PyQt6 Widgets: MainWindow, FileListView, Dialogs)         │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────────┐
│                    Application Layer                         │
│  - File Manager: File system operations                      │
│  - File Sorter: Sorting & grouping logic                     │
│  - File Launcher: Open files with editors                    │
│  - Settings Manager: Configuration persistence               │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────────┐
│                   Integration Layer                          │
│  - Windows Shell Operations (pywin32)                        │
│  - Registry Access (Context Menu)                            │
│  - Native File Icons & Types                                 │
└──────────────────────────────────────────────────────────────┘
```

### Module Structure

```
src/
├── main.py                    # Application entry point
├── core/                      # Business logic
│   ├── file_manager.py        # File/directory operations
│   ├── sorter.py              # Sorting & grouping
│   └── launcher.py            # File launching with editors
├── ui/                        # User interface
│   ├── main_window.py         # Main application window
│   ├── file_list_view.py      # File list widget
│   └── settings_dialog.py     # Settings UI
├── winapi/                    # Windows integration
│   ├── shell_ops.py           # Shell operations wrapper
│   └── context_menu.py        # Registry-based context menu
└── config/                    # Configuration
    └── settings.py            # Settings management
```

---

## 3. Core Components Design

### 3.1 File System Manager (`file_manager.py`)

**Purpose**: Handle all file system operations, metadata extraction, and navigation.

**Key Classes**:

- **`FileSystemItem`**: Represents a file or directory with properties
  - Properties: name, path, size, modified time, created time, extension, is_hidden, is_system
  - Methods: `get_properties()` - returns all properties as dict

- **`FileManager`**: Manages file system operations
  - Methods:
    - `set_path(path)` - Navigate to directory
    - `get_items()` - List all items in current directory
    - `get_files()` / `get_directories()` - Filter by type
    - `navigate_up()` - Go to parent directory
    - `get_drives()` - List available drives
    - `search_items(pattern)` - Search with wildcards

**Design Decisions**:
- Use `pathlib.Path` for modern, OS-agnostic path handling
- Cache stat info to avoid repeated system calls
- Handle permission errors gracefully (return empty lists/False)
- Support filtering hidden/system files via settings

---

### 3.2 Sorting & Grouping Engine (`sorter.py`)

**Purpose**: Provide flexible sorting and grouping of file system items.

**Key Enums**:
- `SortCriteria`: NAME, SIZE, MODIFIED_DATE, CREATED_DATE, EXTENSION, TYPE
- `SortOrder`: ASCENDING, DESCENDING
- `GroupCriteria`: NONE, TYPE, EXTENSION, MODIFIED_DATE, SIZE

**Key Classes**:

- **`FileSorter`**: Static methods for sorting and grouping
  - `sort_items(items, criteria, order, folders_first)` - Sort items
  - `group_items(items, criteria)` - Group items, returns dict of groups

- **`FileFilter`**: Static methods for filtering
  - `filter_by_extension(items, extensions)`
  - `filter_by_name(items, pattern)`
  - `filter_by_size(items, min_size, max_size)`

**Design Decisions**:
- Always allow "folders first" sorting option (user preference)
- Grouping returns dict with group name → list of items
- Date grouping uses human-readable categories (Today, Yesterday, Last 7 days, etc.)
- Size grouping uses logarithmic categories (Tiny, Small, Medium, Large, Very Large)

---

### 3.3 Configuration System (`settings.py`)

**Purpose**: Manage application settings and user preferences with persistence.

**Key Class**: **`Settings`**

**Stored Settings**:
```json
{
  "editors": {
    "Notepad++": "C:\\Program Files\\Notepad++\\notepad++.exe",
    "VS Code": "C:\\Users\\...\\Code.exe"
  },
  "editor_associations": {
    "Notepad++": [".txt", ".py", ".js"],
    "VS Code": ["*"]
  },
  "show_hidden_files": false,
  "show_system_files": false,
  "sort_criteria": "name",
  "sort_order": "asc",
  "folders_first": true,
  "group_criteria": "none",
  "window_geometry": {
    "width": 1200,
    "height": 800,
    "x": 100,
    "y": 100
  },
  "last_path": "C:\\Users\\Documents"
}
```

**Storage Location**: `%LOCALAPPDATA%\PyWindowsExplorer\config.json`

**Design Decisions**:
- Use JSON for human-readable config file
- Merge with defaults on load to handle missing keys
- Auto-save window geometry on close
- Support wildcard (*) for "all files" editor associations

---

### 3.4 File Launcher (`launcher.py`)

**Purpose**: Launch files with custom or default applications.

**Key Class**: **`FileLauncher`**

**Methods**:
- `open_file(file_path, editor_name=None)` - Open file with editor or default app
- `open_directory(dir_path)` - Open directory in Explorer
- `open_in_terminal(dir_path)` - Open directory in Terminal/CMD
- `get_available_editors_for_file(file_path)` - Get matching editors
- `execute_command(command, working_dir)` - Execute shell command

**Implementation Details**:
- Use `os.startfile()` for default application opening (Windows-specific)
- Use `subprocess.Popen()` for custom editors
- Try Windows Terminal (`wt.exe`) first, fallback to `cmd.exe`
- Match file extensions to editor associations

---

### 3.5 Windows Shell Operations (`shell_ops.py`)

**Purpose**: Wrap Windows API operations using pywin32.

**Key Class**: **`ShellOperations`** (static methods)

**Core Operations**:
- `get_file_icon(file_path, large=False)` - Get system icon handle
- `get_file_type_name(file_path)` - Get Windows file type description
- `open_properties_dialog(file_path)` - Show Windows properties dialog
- `send_to_recycle_bin(path)` - Move to Recycle Bin (via send2trash)
- `copy_to_clipboard(text)` / `get_clipboard_text()` - Clipboard operations
- `create_shortcut(target, shortcut_path, description)` - Create .lnk file
- `get_drive_info(drive_letter)` - Get drive type, space, etc.
- `show_in_explorer(path)` - Show and select file in Explorer

**Windows API Usage**:
- `SHGetFileInfo` for icons and file type names
- `ShellExecuteEx` with 'properties' verb for properties dialog
- `win32clipboard` for clipboard operations
- `GetDriveType`, `GetVolumeInformation`, `GetDiskFreeSpaceEx` for drive info

---

### 3.6 Context Menu Integration (`context_menu.py`)

**Purpose**: Register the application in Windows Explorer context menus via registry.

**Key Class**: **`ContextMenuIntegration`** (static methods)

**Registry Locations**:

For **current user** (no admin required):
```
HKEY_CURRENT_USER\Software\Classes\Directory\shell\PyWindowsExplorer
HKEY_CURRENT_USER\Software\Classes\Directory\Background\shell\PyWindowsExplorer
HKEY_CURRENT_USER\Software\Classes\Drive\shell\PyWindowsExplorer
```

For **all users** (admin required):
```
HKEY_CLASSES_ROOT\Directory\shell\PyWindowsExplorer
HKEY_CLASSES_ROOT\Directory\Background\shell\PyWindowsExplorer
HKEY_CLASSES_ROOT\Drive\shell\PyWindowsExplorer
```

**Registry Structure**:
```
PyWindowsExplorer
├── (Default) = "Open with Python Explorer"
├── Icon = "C:\path\to\py_explorer.exe"
└── command
    └── (Default) = "C:\path\to\py_explorer.exe" "%1"
```

**Methods**:
- `register_directory_context_menu(admin=False)` - Add context menu
- `unregister_directory_context_menu(admin=False)` - Remove context menu
- `is_registered(admin=False)` - Check if registered
- `register_drive_context_menu(admin=False)` - Add for drives

**Design Decisions**:
- Support both admin (system-wide) and non-admin (user-only) registration
- Register for directories, directory backgrounds, and drives
- Use `%1` for right-clicked folder path, `%V` for background click
- Handle both script mode (python.exe + script) and compiled mode (.exe)

---

## 4. User Interface Design

### 4.1 Main Window (`main_window.py`)

**Layout Structure**:
```
┌─────────────────────────────────────────────────────────────┐
│ Menu Bar: File | View | Tools | Help                        │
├─────────────────────────────────────────────────────────────┤
│ Toolbar: [Quick actions]                                    │
├─────────────────────────────────────────────────────────────┤
│ Address Bar: [←] [↑] [_____________Path______________] [Go] │
├─────────────────────────────────────────────────────────────┤
│ Controls: Search: [____] Sort: [▼] Group: [▼]              │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────┐ │
│ │   File List View (QTreeWidget)                          │ │
│ │   Name            │ Size  │ Type    │ Modified          │ │
│ │   ────────────────────────────────────────────────────  │ │
│ │ 📁 Documents      │       │ Folder  │ 2025-12-20 10:00 │ │
│ │ 📁 Pictures       │       │ Folder  │ 2025-12-19 15:30 │ │
│ │ 📄 report.pdf     │ 2.3MB │ PDF     │ 2025-12-18 09:15 │ │
│ │ 📄 notes.txt      │ 15KB  │ TXT     │ 2025-12-20 11:45 │ │
│ └─────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│ Status Bar: 156 items                                       │
└─────────────────────────────────────────────────────────────┘
```

**Key Features**:
- **Menu Bar**: File, View, Tools, Help menus
- **Address Bar**: Back/Up buttons, editable path, Go button
- **Search/Filter Bar**: Real-time name filtering
- **Sort/Group Controls**: Dropdown combos for quick changes
- **File List**: Sortable columns, icons, multiple selection
- **Status Bar**: Item count, selected item info

**Keyboard Shortcuts**:
- `Ctrl+O`: Open location
- `Ctrl+Q`: Exit
- `Ctrl+,`: Settings
- `F5`: Refresh
- `Enter`: Open selected
- `Backspace`: Up directory

---

### 4.2 File List View (`file_list_view.py`)

**Implementation**: Custom `QTreeWidget` subclass

**Features**:
- **Columns**: Name (with icon), Size, Type, Modified Date
- **Sorting**: Click column headers to sort
- **Grouping**: Collapsible groups when grouping is enabled
- **Icons**: System file icons via `QFileIconProvider`
- **Context Menu**: Right-click for actions
- **Multiple Selection**: Ctrl/Shift selection support

**Signals**:
- `item_double_clicked(Path)` - Emitted on double-click
- `item_selected(Path)` - Emitted on selection change
- `context_menu_requested(Path, QPoint)` - Emitted on right-click

**Methods**:
- `set_path(path)` - Change directory
- `refresh()` - Reload items
- `sort_by_criteria(criteria, order)` - Apply sorting
- `group_by_criteria(criteria)` - Apply grouping
- `filter_by_name(pattern)` - Filter display
- `get_selected_paths()` - Get selected items

---

### 4.3 Settings Dialog (`settings_dialog.py`)

**Tabs**:

1. **General Tab**
   - File operation preferences
   - Confirmation dialogs

2. **Editors Tab**
   - List of custom editors
   - Add/Edit/Remove buttons
   - Editor configuration:
     - Name (e.g., "Notepad++")
     - Executable path (browse button)
     - File extensions (comma-separated)

3. **Display Tab**
   - Show hidden files (checkbox)
   - Show system files (checkbox)
   - Always show folders first (checkbox)

**Editor Dialog** (sub-dialog):
- Name field
- Executable path field + Browse button
- Extensions field (e.g., ".txt, .py, .js" or "*" for all)
- OK/Cancel buttons
- Validation: name required, path must exist

---

## 5. Windows Integration Features

### 5.1 Context Menu Registration

**User Flow**:
1. User runs application
2. Goes to Tools → Install Context Menu
3. Application writes registry keys
4. User can now right-click folders and select "Open with Python Explorer"

**Registration Types**:
- **Directory**: Right-click on folder
- **Directory Background**: Right-click in empty folder space
- **Drive**: Right-click on drive letter

**Command Line Integration**:
- Application accepts directory path as first argument
- `py_explorer.exe "C:\Users\Documents"` opens that directory

---

### 5.2 File Operations

**Supported Operations**:
- **Open**: Double-click or context menu
- **Open With**: Select custom editor from context menu
- **Properties**: Show Windows properties dialog
- **Delete**: Move to Recycle Bin (with confirmation)
- **Show in Explorer**: Open and select in Windows Explorer
- **Open in Terminal**: Open CMD/Windows Terminal at location

**Future Operations** (roadmap):
- Copy/Cut/Paste
- Rename (F2)
- Create new file/folder
- Drag and drop

---

## 6. Implementation Phases

### Phase 1: Core Functionality ✅ (Completed)
- [x] Project structure setup
- [x] File system manager
- [x] Sorting and grouping engine
- [x] Settings system
- [x] File launcher
- [x] Main window UI
- [x] File list view
- [x] Settings dialog
- [x] Windows shell operations
- [x] Context menu registration

### Phase 2: Testing & Refinement (Next Steps)
- [ ] Unit tests for all core modules
- [ ] Integration tests
- [ ] UI testing with pytest-qt
- [ ] Bug fixes and edge case handling
- [ ] Performance optimization for large directories

### Phase 3: Polish & Distribution
- [ ] Application icon
- [ ] Windows installer
- [ ] PyInstaller build configuration
- [ ] Documentation
- [ ] User guide
- [ ] Video tutorial

### Phase 4: Advanced Features (Roadmap)
- [ ] Navigation history (back/forward)
- [ ] Thumbnail previews for images
- [ ] Multiple tabs
- [ ] File system monitoring (auto-refresh)
- [ ] Bookmarks/favorites
- [ ] Dual-pane view
- [ ] Advanced search
- [ ] Themes support

---

## 7. Technical Considerations

### 7.1 Performance

**Large Directory Handling**:
- Current implementation loads all items at once
- For directories with >10,000 items, consider:
  - Lazy loading with `QAbstractItemModel`
  - Virtual scrolling
  - Background threading with `QThread`
  - Progress indicator for slow operations

**Optimization Strategies**:
- Cache file icons (icon provider already caches)
- Batch file stat operations
- Debounce search/filter operations
- Use `iterdir()` instead of `glob()` when possible

---

### 7.2 Error Handling

**Permission Errors**:
- Gracefully skip inaccessible files/directories
- Show error message for critical operations
- Log errors for debugging

**Path Validation**:
- Validate paths before navigation
- Handle special characters
- Support UNC paths (`\\server\share`)
- Handle long paths (>260 chars on Windows)

---

### 7.3 Security

**Registry Operations**:
- Require user confirmation before registry changes
- Provide uninstall option
- Clear messaging about admin vs. user registration

**File Operations**:
- Use Recycle Bin by default (send2trash)
- Confirm destructive operations
- Sandbox custom editor execution

---

## 8. Distribution & Deployment

### 8.1 Development Environment

```bash
# Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python venv\Scripts\pywin32_postinstall.py -install

# Run
python src\main.py

# Test
pytest tests/

# Format
black src/
```

---

### 8.2 Building Executable

**PyInstaller Configuration**:

```bash
pyinstaller --name="PyWindowsExplorer" \
            --windowed \
            --onefile \
            --icon=assets/icon.ico \
            --add-data="assets;assets" \
            src\main.py
```

**Considerations**:
- Include icon resources
- Bundle PyQt6 dependencies
- Test on clean Windows VM
- Sign executable for SmartScreen

---

### 8.3 Installation Options

1. **Portable EXE**
   - Single executable
   - Settings stored in `%LOCALAPPDATA%`
   - No installation required

2. **Windows Installer (MSI/EXE)**
   - Use Inno Setup or WiX
   - Optional context menu installation
   - Start menu shortcut
   - Uninstaller

3. **Python Package**
   - Publish to PyPI
   - Install via `pip install py-windows-explorer`
   - Requires Python 3.10+

---

## 9. Roadmap Features

### Navigation History
- Back/forward button functionality
- Store navigation stack
- Max history size (e.g., 50 items)

### Thumbnail Previews
- Image thumbnails in list view
- Video thumbnails (first frame)
- Document previews (PDF, Office)

### Multiple Tabs
- Tab bar for multiple directories
- Keyboard shortcuts (Ctrl+T, Ctrl+W)
- Tab drag-and-drop reordering

### File Monitoring
- Watch current directory with `watchdog`
- Auto-refresh on changes
- Notification of external changes

### Advanced Search
- Recursive directory search
- Content search
- Regex support
- Save search criteria

### Themes
- Light/dark themes
- Custom color schemes
- Icon pack support

---

## 10. Conclusion

The Python Windows Explorer application is now fully implemented with:

✅ **Core Features**: File browsing, sorting, grouping, filtering  
✅ **Custom Editors**: User-configurable editor associations  
✅ **Windows Integration**: Context menu, shell operations, native icons  
✅ **Settings Persistence**: JSON-based configuration  
✅ **Modern UI**: PyQt6 with intuitive layout  

**Next Steps**:
1. Install dependencies: `pip install -r requirements.txt`
2. Run post-install: `python venv\Scripts\pywin32_postinstall.py -install`
3. Launch application: `python src\main.py`
4. Install context menu via Tools menu
5. Configure custom editors in Settings

**Testing**: Run `pytest tests/` to verify core functionality.

**Building**: Use PyInstaller to create standalone executable.

The architecture is modular and extensible, allowing easy addition of new features from the roadmap. The codebase follows Python best practices with clear separation of concerns and comprehensive documentation.
