"""
Preview widget for displaying text/code file contents with syntax highlighting,
images, and PDF documents.
"""
from pathlib import Path
from typing import Optional, TYPE_CHECKING, Dict
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, 
    QScrollArea, QStackedWidget, QPushButton, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QImage

if TYPE_CHECKING:
    from src.config.themes import Themes

try:
    from pygments import highlight
    from pygments.lexers import get_lexer_for_filename, TextLexer
    from pygments.formatters import HtmlFormatter
    from pygments.util import ClassNotFound
    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


# Default list of previewable text/code file extensions
PREVIEWABLE_EXTENSIONS = {
    # Programming languages
    'py', 'pyw', 'pyx', 'pxd', 'pxi',  # Python
    'js', 'jsx', 'mjs', 'cjs',  # JavaScript
    'ts', 'tsx',  # TypeScript
    'c', 'h', 'cpp', 'hpp', 'cc', 'cxx', 'hxx',  # C/C++
    'cs',  # C#
    'java',  # Java
    'kt', 'kts',  # Kotlin
    'swift',  # Swift
    'go',  # Go
    'rs',  # Rust
    'rb', 'erb',  # Ruby
    'php', 'phtml',  # PHP
    'pl', 'pm', 'pod',  # Perl
    'lua',  # Lua
    'r', 'rmd',  # R
    'scala',  # Scala
    'groovy',  # Groovy
    'dart',  # Dart
    'elm',  # Elm
    'ex', 'exs',  # Elixir
    'erl', 'hrl',  # Erlang
    'hs', 'lhs',  # Haskell
    'clj', 'cljs', 'cljc',  # Clojure
    'fs', 'fsx', 'fsi',  # F#
    'ml', 'mli',  # OCaml
    'v', 'vh', 'sv', 'svh',  # Verilog/SystemVerilog
    'vhd', 'vhdl',  # VHDL
    
    # Shell scripts
    'sh', 'bash', 'zsh', 'fish',
    'bat', 'cmd', 'ps1', 'psm1',  # Windows
    
    # Web
    'html', 'htm', 'xhtml',
    'css', 'scss', 'sass', 'less',
    'vue', 'svelte',
    
    # Data/Config formats
    'json', 'json5', 'jsonc',
    'xml', 'xsl', 'xslt', 'xsd',
    'yaml', 'yml',
    'toml',
    'ini', 'cfg', 'conf',
    'properties',
    'env',
    
    # Documentation/Text
    'txt', 'text',
    'md', 'markdown', 'mdown', 'mkd',
    'rst', 'rest',
    'adoc', 'asciidoc',
    'tex', 'latex',
    'org',
    
    # Build/Project files
    'makefile', 'make', 'mk',
    'cmake',
    'gradle',
    'dockerfile',
    'vagrantfile',
    
    # Data
    'csv', 'tsv',
    'sql',
    'graphql', 'gql',
    
    # Other
    'log',
    'diff', 'patch',
    'gitignore', 'gitattributes', 'gitmodules',
    'editorconfig',
    'prettierrc', 'eslintrc', 'babelrc',
}

# Image file extensions
IMAGE_EXTENSIONS = {
    'png', 'jpg', 'jpeg', 'gif', 'bmp', 'ico', 'webp',
    'tiff', 'tif', 'svg', 'ppm', 'pgm', 'pbm', 'xbm', 'xpm'
}

# Document file extensions (PDF only for now)
DOCUMENT_EXTENSIONS = {
    'pdf',
}


class PreviewWidget(QWidget):
    """Widget for previewing text/code files, images, and PDF documents."""
    
    # Default max file size for preview (1 MB)
    DEFAULT_MAX_PREVIEW_SIZE = 1024 * 1024  # 1 MB in bytes
    
    def __init__(self, max_preview_size: int = None, show_line_numbers: bool = True, 
                 themes: Optional['Themes'] = None, enabled_types: Dict[str, bool] = None, 
                 disabled_extensions: list = None, parent=None):
        super().__init__(parent)
        self.max_preview_size = max_preview_size or self.DEFAULT_MAX_PREVIEW_SIZE
        self.show_line_numbers = show_line_numbers
        self.themes = themes
        self.enabled_types = enabled_types or {"text_code": True, "images": True, "documents": True}
        self.disabled_extensions = disabled_extensions or []
        self.current_file: Optional[Path] = None
        
        # PDF state
        self.pdf_document = None
        self.pdf_current_page = 0
        self.pdf_total_pages = 0
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup the preview UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Header label showing filename
        self.header_label = QLabel("Preview")
        self.header_label.setObjectName("previewHeader")
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.header_label.setMaximumHeight(25)
        layout.addWidget(self.header_label)
        
        # Stacked widget for different preview types
        self.stacked_widget = QStackedWidget()
        
        # Page 0: Text display area with syntax highlighting
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setObjectName("previewContent")
        self.text_display.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        
        # Set monospace font
        font = QFont("Consolas", 10)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.text_display.setFont(font)
        self.stacked_widget.addWidget(self.text_display)  # Index 0
        
        # Page 1: Image display with scroll area
        self.image_scroll = QScrollArea()
        self.image_scroll.setWidgetResizable(True)
        self.image_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setScaledContents(False)
        self.image_scroll.setWidget(self.image_label)
        self.stacked_widget.addWidget(self.image_scroll)  # Index 1
        
        # Page 2: PDF display with navigation
        self.pdf_container = QWidget()
        pdf_layout = QVBoxLayout(self.pdf_container)
        pdf_layout.setContentsMargins(0, 0, 0, 0)
        pdf_layout.setSpacing(5)
        
        # PDF page display
        self.pdf_scroll = QScrollArea()
        self.pdf_scroll.setWidgetResizable(True)
        self.pdf_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_label = QLabel()
        self.pdf_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_label.setScaledContents(False)
        self.pdf_scroll.setWidget(self.pdf_label)
        pdf_layout.addWidget(self.pdf_scroll)
        
        # PDF navigation controls
        self.pdf_nav_widget = QWidget()
        nav_layout = QHBoxLayout(self.pdf_nav_widget)
        nav_layout.setContentsMargins(5, 0, 5, 0)
        nav_layout.setSpacing(5)
        
        self.btn_pdf_first = QPushButton("⏮")
        self.btn_pdf_first.setMaximumWidth(30)
        self.btn_pdf_first.setToolTip("First page")
        self.btn_pdf_first.clicked.connect(self._pdf_first_page)
        nav_layout.addWidget(self.btn_pdf_first)
        
        self.btn_pdf_prev = QPushButton("◀")
        self.btn_pdf_prev.setMaximumWidth(30)
        self.btn_pdf_prev.setToolTip("Previous page")
        self.btn_pdf_prev.clicked.connect(self._pdf_prev_page)
        nav_layout.addWidget(self.btn_pdf_prev)
        
        self.pdf_page_spin = QSpinBox()
        self.pdf_page_spin.setMinimum(1)
        self.pdf_page_spin.setMaximum(1)
        self.pdf_page_spin.setMaximumWidth(60)
        self.pdf_page_spin.valueChanged.connect(self._pdf_go_to_page)
        nav_layout.addWidget(self.pdf_page_spin)
        
        self.pdf_page_label = QLabel("/ 1")
        nav_layout.addWidget(self.pdf_page_label)
        
        self.btn_pdf_next = QPushButton("▶")
        self.btn_pdf_next.setMaximumWidth(30)
        self.btn_pdf_next.setToolTip("Next page")
        self.btn_pdf_next.clicked.connect(self._pdf_next_page)
        nav_layout.addWidget(self.btn_pdf_next)
        
        self.btn_pdf_last = QPushButton("⏭")
        self.btn_pdf_last.setMaximumWidth(30)
        self.btn_pdf_last.setToolTip("Last page")
        self.btn_pdf_last.clicked.connect(self._pdf_last_page)
        nav_layout.addWidget(self.btn_pdf_last)
        
        nav_layout.addStretch()
        pdf_layout.addWidget(self.pdf_nav_widget)
        
        self.stacked_widget.addWidget(self.pdf_container)  # Index 2
        
        layout.addWidget(self.stacked_widget)
        
        # Set minimum width for preview panel
        self.setMinimumWidth(200)
    
    def set_max_preview_size(self, size_bytes: int) -> None:
        """Set the maximum file size for preview.
        
        Args:
            size_bytes: Maximum file size in bytes
        """
        self.max_preview_size = size_bytes
    
    def set_show_line_numbers(self, show: bool) -> None:
        """Set whether to show line numbers.
        
        Args:
            show: True to show line numbers, False to hide
        """
        self.show_line_numbers = show
        # Refresh current file if one is loaded
        if self.current_file:
            self.preview_file(self.current_file)
    
    def set_enabled_types(self, enabled_types: Dict[str, bool]) -> None:
        """Set which preview types are enabled.
        
        Args:
            enabled_types: Dict with keys 'text_code', 'images', 'documents'
        """
        self.enabled_types = enabled_types
    
    def set_disabled_extensions(self, disabled_extensions: list) -> None:
        """Set list of disabled file extensions.
        
        Args:
            disabled_extensions: List of extensions (without dots) to disable
        """
        self.disabled_extensions = disabled_extensions
    
    def _get_file_type(self, path: Path) -> Optional[str]:
        """Determine the type of file for preview purposes.
        
        Args:
            path: Path to the file
            
        Returns:
            'text_code', 'images', 'documents', or None if not previewable
        """
        ext = path.suffix.lower().lstrip('.')
        
        if ext in IMAGE_EXTENSIONS:
            return 'images'
        elif ext in DOCUMENT_EXTENSIONS:
            return 'documents'
        elif ext in PREVIEWABLE_EXTENSIONS:
            return 'text_code'
        
        # Check for extensionless files that might be text/code
        name_lower = path.name.lower()
        if name_lower in ('makefile', 'dockerfile', 'vagrantfile', 'gemfile', 
                          'rakefile', 'procfile', 'brewfile', 'justfile',
                          '.gitignore', '.gitattributes', '.editorconfig',
                          '.prettierrc', '.eslintrc', '.babelrc'):
            return 'text_code'
        
        return None
    
    def is_previewable(self, path: Path) -> bool:
        """Check if a file can be previewed.
        
        Args:
            path: Path to the file
            
        Returns:
            True if file can be previewed, False otherwise
        """
        if not path or not path.is_file():
            return False
        
        # Check if extension is disabled
        ext = path.suffix.lower().lstrip('.')
        if ext in self.disabled_extensions:
            return False
        
        # Determine file type
        file_type = self._get_file_type(path)
        if not file_type:
            return False
        
        # Check if this type is enabled
        if not self.enabled_types.get(file_type, True):
            return False
        
        # Check for PDF without PyMuPDF
        if ext in DOCUMENT_EXTENSIONS and not PYMUPDF_AVAILABLE:
            return False
        
        # Check file size (except for PDFs which handle this differently)
        if file_type != 'documents':
            try:
                if path.stat().st_size > self.max_preview_size:
                    return False
            except OSError:
                return False
        
        return True
    
    def preview_file(self, path: Path) -> bool:
        """Load and display a file for preview.
        
        Args:
            path: Path to the file to preview
            
        Returns:
            True if file was loaded successfully, False otherwise
        """
        if not self.is_previewable(path):
            self.clear_preview()
            return False
        
        file_type = self._get_file_type(path)
        
        try:
            file_size = path.stat().st_size
            size_str = self._format_size(file_size)
            
            if file_type == 'images':
                return self._preview_image(path, size_str)
            elif file_type == 'documents':
                return self._preview_pdf(path, size_str)
            else:
                return self._preview_text(path, size_str)
            
        except Exception as e:
            self._show_error(f"Error reading file: {str(e)}")
            return False
    
    def _preview_text(self, path: Path, size_str: str) -> bool:
        """Preview a text/code file.
        
        Args:
            path: Path to the file
            size_str: Formatted file size string
            
        Returns:
            True if successful
        """
        # Update header with filename and size
        self.header_label.setText(f"📄 {path.name} ({size_str})")
        
        # Read content with encoding detection
        content = self._read_file_content(path)
        if content is None:
            self._show_error("Unable to read file (encoding error)")
            return False
        
        # Apply syntax highlighting
        if PYGMENTS_AVAILABLE:
            highlighted_html = self._highlight_content(content, path)
            self.text_display.setHtml(highlighted_html)
        else:
            # Fallback to plain text
            self.text_display.setPlainText(content)
        
        self.stacked_widget.setCurrentIndex(0)
        self.current_file = path
        return True
    
    def _preview_image(self, path: Path, size_str: str) -> bool:
        """Preview an image file.
        
        Args:
            path: Path to the image file
            size_str: Formatted file size string
            
        Returns:
            True if successful
        """
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            self._show_error("Unable to load image")
            return False
        
        # Get image dimensions
        width, height = pixmap.width(), pixmap.height()
        self.header_label.setText(f"🖼️ {path.name} ({width}×{height}, {size_str})")
        
        # Scale image to fit while maintaining aspect ratio
        available_width = self.image_scroll.viewport().width() - 20
        available_height = self.image_scroll.viewport().height() - 20
        
        if available_width > 0 and available_height > 0:
            scaled_pixmap = pixmap.scaled(
                available_width, available_height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
        else:
            self.image_label.setPixmap(pixmap)
        
        self.stacked_widget.setCurrentIndex(1)
        self.current_file = path
        return True
    
    def _preview_pdf(self, path: Path, size_str: str) -> bool:
        """Preview a PDF document.
        
        Args:
            path: Path to the PDF file
            size_str: Formatted file size string
            
        Returns:
            True if successful
        """
        if not PYMUPDF_AVAILABLE:
            self._show_error("PDF preview requires PyMuPDF library")
            return False
        
        try:
            # Close previous PDF if any
            if self.pdf_document:
                self.pdf_document.close()
            
            self.pdf_document = fitz.open(str(path))
            self.pdf_total_pages = len(self.pdf_document)
            self.pdf_current_page = 0
            
            # Update header
            self.header_label.setText(f"📑 {path.name} ({self.pdf_total_pages} pages, {size_str})")
            
            # Update navigation controls
            self.pdf_page_spin.blockSignals(True)
            self.pdf_page_spin.setMaximum(self.pdf_total_pages)
            self.pdf_page_spin.setValue(1)
            self.pdf_page_spin.blockSignals(False)
            self.pdf_page_label.setText(f"/ {self.pdf_total_pages}")
            
            # Render first page
            self._render_pdf_page(0)
            
            self.stacked_widget.setCurrentIndex(2)
            self.current_file = path
            return True
            
        except Exception as e:
            self._show_error(f"Error opening PDF: {str(e)}")
            return False
    
    def _render_pdf_page(self, page_num: int) -> None:
        """Render a specific PDF page.
        
        Args:
            page_num: Zero-based page number
        """
        if not self.pdf_document or page_num < 0 or page_num >= self.pdf_total_pages:
            return
        
        page = self.pdf_document[page_num]
        
        # Calculate zoom to fit width
        available_width = self.pdf_scroll.viewport().width() - 20
        page_rect = page.rect
        zoom = max(1.0, available_width / page_rect.width) if available_width > 0 else 2.0
        zoom = min(zoom, 3.0)  # Cap at 3x zoom
        
        # Render page to pixmap
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        
        # Convert to QImage then QPixmap
        img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(img)
        
        self.pdf_label.setPixmap(pixmap)
        self.pdf_current_page = page_num
        
        # Update navigation state
        self._update_pdf_nav_state()
    
    def _update_pdf_nav_state(self) -> None:
        """Update PDF navigation button states."""
        at_first = self.pdf_current_page == 0
        at_last = self.pdf_current_page >= self.pdf_total_pages - 1
        
        self.btn_pdf_first.setEnabled(not at_first)
        self.btn_pdf_prev.setEnabled(not at_first)
        self.btn_pdf_next.setEnabled(not at_last)
        self.btn_pdf_last.setEnabled(not at_last)
    
    def _pdf_first_page(self) -> None:
        """Go to first PDF page."""
        self.pdf_page_spin.setValue(1)
    
    def _pdf_prev_page(self) -> None:
        """Go to previous PDF page."""
        if self.pdf_current_page > 0:
            self.pdf_page_spin.setValue(self.pdf_current_page)
    
    def _pdf_next_page(self) -> None:
        """Go to next PDF page."""
        if self.pdf_current_page < self.pdf_total_pages - 1:
            self.pdf_page_spin.setValue(self.pdf_current_page + 2)
    
    def _pdf_last_page(self) -> None:
        """Go to last PDF page."""
        self.pdf_page_spin.setValue(self.pdf_total_pages)
    
    def _pdf_go_to_page(self, page: int) -> None:
        """Go to a specific PDF page (1-based from spinbox)."""
        self._render_pdf_page(page - 1)
    
    def _read_file_content(self, path: Path) -> Optional[str]:
        """Read file content with encoding detection.
        
        Args:
            path: Path to the file
            
        Returns:
            File content as string, or None if unable to decode
        """
        # Try common encodings
        encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'ascii']
        
        for encoding in encodings:
            try:
                with open(path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
            except Exception:
                return None
        
        return None
    
    def _highlight_content(self, content: str, path: Path) -> str:
        """Apply syntax highlighting to content using Pygments.
        
        Args:
            content: File content
            path: Path to determine lexer
            
        Returns:
            HTML string with syntax highlighting
        """
        try:
            lexer = get_lexer_for_filename(path.name, stripall=True)
        except ClassNotFound:
            lexer = TextLexer()
        
        # Create formatter with dark theme styling
        formatter = HtmlFormatter(
            style='monokai',
            noclasses=True,
            nowrap=False,
            linenos='table' if self.show_line_numbers else False,
            cssclass='highlight',
            prestyles='font-family: Consolas, Monaco, monospace; font-size: 10pt;'
        )
        
        # Generate highlighted HTML
        highlighted = highlight(content, lexer, formatter)
        
        # Get theme colors
        if self.themes:
            bg_color = self.themes.get_color('background')
            bg_alt_color = self.themes.get_color('background_alt')
            text_secondary_color = self.themes.get_color('text_secondary')
            border_color = self.themes.get_color('border')
            text_color = self.themes.get_color('text')
        else:
            # Fallback to dark theme colors
            bg_color = '#1e1e1e'
            bg_alt_color = '#252526'
            text_secondary_color = '#858585'
            border_color = '#3e3e42'
            text_color = '#d4d4d4'
        
        # Wrap in full HTML with theme-based styling
        html = f"""
        <html>
        <head>
        <style>
            body {{
                background-color: {bg_color};
                color: {text_color};
                margin: 0;
                padding: 5px;
            }}
            pre {{
                margin: 0;
                white-space: pre;
            }}
            .highlight {{
                background-color: {bg_color};
            }}
            .linenos {{
                background-color: {bg_alt_color};
                color: {text_secondary_color};
                padding-right: 10px;
                text-align: right;
                user-select: none;
                border-right: 1px solid {border_color};
            }}
            .highlight table {{
                border-spacing: 0;
                width: 100%;
            }}
            .highlight td {{
                padding: 0;
                vertical-align: top;
            }}
        </style>
        </head>
        <body>
        {highlighted}
        </body>
        </html>
        """
        return html
    
    def clear_preview(self) -> None:
        """Clear the preview display."""
        self.header_label.setText("Preview")
        self.text_display.clear()
        self.image_label.clear()
        self.pdf_label.clear()
        if self.pdf_document:
            self.pdf_document.close()
            self.pdf_document = None
        self.current_file = None
        self.stacked_widget.setCurrentIndex(0)
    
    def _show_error(self, message: str) -> None:
        """Show an error message in the preview.
        
        Args:
            message: Error message to display
        """
        self.stacked_widget.setCurrentIndex(0)
        self.text_display.setPlainText(message)
    
    def _format_size(self, size: int) -> str:
        """Format file size for display.
        
        Args:
            size: File size in bytes
            
        Returns:
            Human-readable size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def show_file_too_large(self, path: Path, size: int) -> None:
        """Show message when file is too large to preview.
        
        Args:
            path: Path to the file
            size: Actual file size
        """
        self.header_label.setText(f"📄 {path.name}")
        max_size_str = self._format_size(self.max_preview_size)
        actual_size_str = self._format_size(size)
        self.stacked_widget.setCurrentIndex(0)
        self.text_display.setPlainText(
            f"File too large to preview.\n\n"
            f"File size: {actual_size_str}\n"
            f"Max preview size: {max_size_str}\n\n"
            f"You can adjust the max preview size in Settings."
        )
    
    def show_not_previewable(self, path: Path) -> None:
        """Show message when file type is not previewable.
        
        Args:
            path: Path to the file
        """
        self.header_label.setText(f"📄 {path.name}")
        ext = path.suffix if path.suffix else "(no extension)"
        
        file_type = self._get_file_type(path)
        if file_type and not self.enabled_types.get(file_type, True):
            type_names = {"text_code": "Text/Code", "images": "Images", "documents": "Documents"}
            type_name = type_names.get(file_type, file_type)
            message = (
                f"Preview for {type_name} files is disabled.\n\n"
                f"Extension: {ext}\n\n"
                f"You can enable this in Settings > Display > Preview Pane."
            )
        else:
            message = (
                f"Cannot preview this file type.\n\n"
                f"Extension: {ext}\n\n"
                f"Supported types: text/code files, images, and PDFs."
            )
        
        self.stacked_widget.setCurrentIndex(0)
        self.text_display.setPlainText(message)
