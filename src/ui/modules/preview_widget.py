"""
Preview widget for displaying text/code file contents, images, and PDF documents.

Supports syntax highlighting via Pygments and PDF rendering via PyMuPDF when
those optional dependencies are available.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QImage, QPixmap
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from src.config.themes import Themes

try:
    from pygments import highlight
    from pygments.formatters import HtmlFormatter
    from pygments.lexers import TextLexer, get_lexer_for_filename
    from pygments.util import ClassNotFound

    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False

try:
    import fitz

    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

PREVIEWABLE_EXTENSIONS = {
    "py",
    "pyw",
    "pyx",
    "pxd",
    "pxi",
    "js",
    "jsx",
    "mjs",
    "cjs",
    "ts",
    "tsx",
    "c",
    "h",
    "cpp",
    "hpp",
    "cc",
    "cxx",
    "hxx",
    "cs",
    "java",
    "kt",
    "kts",
    "swift",
    "go",
    "rs",
    "rb",
    "erb",
    "php",
    "phtml",
    "pl",
    "pm",
    "pod",
    "lua",
    "r",
    "rmd",
    "scala",
    "groovy",
    "dart",
    "elm",
    "ex",
    "exs",
    "erl",
    "hrl",
    "hs",
    "lhs",
    "clj",
    "cljs",
    "cljc",
    "fs",
    "fsx",
    "fsi",
    "ml",
    "mli",
    "v",
    "vh",
    "sv",
    "svh",
    "vhd",
    "vhdl",
    "sh",
    "bash",
    "zsh",
    "fish",
    "bat",
    "cmd",
    "ps1",
    "psm1",
    "html",
    "htm",
    "xhtml",
    "css",
    "scss",
    "sass",
    "less",
    "vue",
    "svelte",
    "json",
    "json5",
    "jsonc",
    "xml",
    "xsl",
    "xslt",
    "xsd",
    "yaml",
    "yml",
    "toml",
    "ini",
    "cfg",
    "conf",
    "properties",
    "env",
    "txt",
    "text",
    "md",
    "markdown",
    "mdown",
    "mkd",
    "rst",
    "rest",
    "adoc",
    "asciidoc",
    "tex",
    "latex",
    "org",
    "makefile",
    "make",
    "mk",
    "cmake",
    "gradle",
    "dockerfile",
    "vagrantfile",
    "csv",
    "tsv",
    "sql",
    "graphql",
    "gql",
    "log",
    "diff",
    "patch",
    "gitignore",
    "gitattributes",
    "gitmodules",
    "editorconfig",
    "prettierrc",
    "eslintrc",
    "babelrc",
}

IMAGE_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "gif",
    "bmp",
    "ico",
    "webp",
    "tiff",
    "tif",
    "svg",
    "ppm",
    "pgm",
    "pbm",
    "xbm",
    "xpm",
}

DOCUMENT_EXTENSIONS = {
    "pdf",
}


class PreviewWidget(QWidget):
    """
    Widget for previewing text/code files, images, and PDF documents.

    Attributes:
        max_preview_size: Maximum file size in bytes for previews
        show_line_numbers: Whether to show line numbers in text previews
        themes: Optional theme provider for colors
        enabled_types: Mapping of preview type flags
        disabled_extensions: List of extensions disabled for preview
        current_file: Currently previewed file, if any
        pdf_document: Current PDF document handle
        pdf_current_page: Current PDF page index
        pdf_total_pages: Total pages in the current PDF
    """

    DEFAULT_MAX_PREVIEW_SIZE = 1024 * 1024

    def __init__(
        self,
        max_preview_size: int = None,
        show_line_numbers: bool = True,
        themes: Optional["Themes"] = None,
        enabled_types: dict[str, bool] = None,
        disabled_extensions: list = None,
        parent=None,
    ):
        """
        Initialize the preview widget and its UI controls.

        Args:
            max_preview_size: Maximum file size in bytes for preview
            show_line_numbers: Whether to show line numbers in text preview
            themes: Optional theme provider
            enabled_types: Mapping of preview type names to enabled flags
            disabled_extensions: List of disabled extensions without dots
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.max_preview_size = max_preview_size or self.DEFAULT_MAX_PREVIEW_SIZE
        self.show_line_numbers = show_line_numbers
        self.themes = themes
        self.enabled_types = enabled_types or {"text_code": True, "images": True, "documents": True}
        self.disabled_extensions = disabled_extensions or []
        self.current_file: Path | None = None

        self.pdf_document = None
        self.pdf_current_page = 0
        self.pdf_total_pages = 0

        self._setup_ui()

    def _setup_ui(self) -> None:
        """
        Setup the preview widget layout and controls.

        Args:
            None

        Returns:
            None
        """
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        self.header_label = QLabel("Preview")
        self.header_label.setObjectName("previewHeader")
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.header_label.setMaximumHeight(25)
        layout.addWidget(self.header_label)

        self.stacked_widget = QStackedWidget()

        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setObjectName("previewContent")
        self.text_display.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)

        font = QFont("Consolas", 10)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.text_display.setFont(font)
        self.stacked_widget.addWidget(self.text_display)

        self.image_scroll = QScrollArea()
        self.image_scroll.setWidgetResizable(True)
        self.image_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setScaledContents(False)
        self.image_scroll.setWidget(self.image_label)
        self.stacked_widget.addWidget(self.image_scroll)

        self.pdf_container = QWidget()
        pdf_layout = QVBoxLayout(self.pdf_container)
        pdf_layout.setContentsMargins(0, 0, 0, 0)
        pdf_layout.setSpacing(5)

        self.pdf_scroll = QScrollArea()
        self.pdf_scroll.setWidgetResizable(True)
        self.pdf_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_label = QLabel()
        self.pdf_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_label.setScaledContents(False)
        self.pdf_scroll.setWidget(self.pdf_label)
        pdf_layout.addWidget(self.pdf_scroll)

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

        self.stacked_widget.addWidget(self.pdf_container)

        layout.addWidget(self.stacked_widget)

        self.setMinimumWidth(200)

    def set_max_preview_size(self, size_bytes: int) -> None:
        """
        Set the maximum file size for preview.

        Args:
            size_bytes: Maximum file size in bytes

        Returns:
            None
        """
        self.max_preview_size = size_bytes

    def set_show_line_numbers(self, show: bool) -> None:
        """
        Set whether to show line numbers in text previews.

        Args:
            show: True to show line numbers, False to hide

        Returns:
            None
        """
        self.show_line_numbers = show
        if self.current_file:
            self.preview_file(self.current_file)

    def set_enabled_types(self, enabled_types: dict[str, bool]) -> None:
        """
        Set which preview types are enabled.

        Args:
            enabled_types: Dict with keys 'text_code', 'images', 'documents'

        Returns:
            None
        """
        self.enabled_types = enabled_types

    def set_disabled_extensions(self, disabled_extensions: list) -> None:
        """
        Set list of disabled file extensions.

        Args:
            disabled_extensions: List of extensions (without dots) to disable

        Returns:
            None
        """
        self.disabled_extensions = disabled_extensions

    def _get_file_type(self, path: Path) -> str | None:
        """
        Determine the preview type for a file path.

        Args:
            path: Path to the file

        Returns:
            'text_code', 'images', 'documents', or None if not previewable
        """
        ext = path.suffix.lower().lstrip(".")

        if ext in IMAGE_EXTENSIONS:
            return "images"
        elif ext in DOCUMENT_EXTENSIONS:
            return "documents"
        elif ext in PREVIEWABLE_EXTENSIONS:
            return "text_code"

        name_lower = path.name.lower()
        if name_lower in (
            "makefile",
            "dockerfile",
            "vagrantfile",
            "gemfile",
            "rakefile",
            "procfile",
            "brewfile",
            "justfile",
            ".gitignore",
            ".gitattributes",
            ".editorconfig",
            ".prettierrc",
            ".eslintrc",
            ".babelrc",
        ):
            return "text_code"

        return None

    def is_previewable(self, path: Path) -> bool:
        """
        Check if a file can be previewed based on type, settings, and size.

        Args:
            path: Path to the file

        Returns:
            True if file can be previewed, False otherwise
        """
        if not path or not path.is_file():
            return False

        ext = path.suffix.lower().lstrip(".")
        if ext in self.disabled_extensions:
            return False

        file_type = self._get_file_type(path)
        if not file_type:
            return False

        if not self.enabled_types.get(file_type, True):
            return False

        if ext in DOCUMENT_EXTENSIONS and not PYMUPDF_AVAILABLE:
            return False

        if file_type != "documents":
            try:
                if path.stat().st_size > self.max_preview_size:
                    return False
            except OSError:
                return False

        return True

    def preview_file(self, path: Path) -> bool:
        """
        Load and display a file for preview.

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

            if file_type == "images":
                return self._preview_image(path, size_str)
            elif file_type == "documents":
                return self._preview_pdf(path, size_str)
            else:
                return self._preview_text(path, size_str)

        except Exception as e:
            self._show_error(f"Error reading file: {str(e)}")
            return False

    def _preview_text(self, path: Path, size_str: str) -> bool:
        """
        Preview a text or code file with optional syntax highlighting.

        Args:
            path: Path to the file
            size_str: Formatted file size string

        Returns:
            True if successful
        """
        self.header_label.setText(f"📄 {path.name} ({size_str})")

        content = self._read_file_content(path)
        if content is None:
            self._show_error("Unable to read file (encoding error)")
            return False

        if PYGMENTS_AVAILABLE:
            highlighted_html = self._highlight_content(content, path)
            self.text_display.setHtml(highlighted_html)
        else:
            self.text_display.setPlainText(content)

        self.stacked_widget.setCurrentIndex(0)
        self.current_file = path
        return True

    def _preview_image(self, path: Path, size_str: str) -> bool:
        """
        Preview an image file and scale it to fit the viewport.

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

        width, height = pixmap.width(), pixmap.height()
        self.header_label.setText(f"🖼️ {path.name} ({width}×{height}, {size_str})")

        available_width = self.image_scroll.viewport().width() - 20
        available_height = self.image_scroll.viewport().height() - 20

        if available_width > 0 and available_height > 0:
            scaled_pixmap = pixmap.scaled(
                available_width,
                available_height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.image_label.setPixmap(scaled_pixmap)
        else:
            self.image_label.setPixmap(pixmap)

        self.stacked_widget.setCurrentIndex(1)
        self.current_file = path
        return True

    def _preview_pdf(self, path: Path, size_str: str) -> bool:
        """
        Preview a PDF document and initialize navigation state.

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
            if self.pdf_document:
                self.pdf_document.close()

            self.pdf_document = fitz.open(str(path))
            self.pdf_total_pages = len(self.pdf_document)
            self.pdf_current_page = 0

            self.header_label.setText(f"📑 {path.name} ({self.pdf_total_pages} pages, {size_str})")

            self.pdf_page_spin.blockSignals(True)
            self.pdf_page_spin.setMaximum(self.pdf_total_pages)
            self.pdf_page_spin.setValue(1)
            self.pdf_page_spin.blockSignals(False)
            self.pdf_page_label.setText(f"/ {self.pdf_total_pages}")

            self._render_pdf_page(0)

            self.stacked_widget.setCurrentIndex(2)
            self.current_file = path
            return True

        except Exception as e:
            self._show_error(f"Error opening PDF: {str(e)}")
            return False

    def _render_pdf_page(self, page_num: int) -> None:
        """
        Render a specific PDF page into the preview area.

        Args:
            page_num: Zero-based page number

        Returns:
            None
        """
        if not self.pdf_document or page_num < 0 or page_num >= self.pdf_total_pages:
            return
        page = self.pdf_document[page_num]

        available_width = self.pdf_scroll.viewport().width() - 20
        page_rect = page.rect
        zoom = max(1.0, available_width / page_rect.width) if available_width > 0 else 2.0
        zoom = min(zoom, 3.0)

        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)

        img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(img)

        self.pdf_label.setPixmap(pixmap)
        self.pdf_current_page = page_num

        self._update_pdf_nav_state()

    def _update_pdf_nav_state(self) -> None:
        """
        Update PDF navigation button enabled state.

        Args:
            None

        Returns:
            None
        """
        at_first = self.pdf_current_page == 0
        at_last = self.pdf_current_page >= self.pdf_total_pages - 1

        self.btn_pdf_first.setEnabled(not at_first)
        self.btn_pdf_prev.setEnabled(not at_first)
        self.btn_pdf_next.setEnabled(not at_last)
        self.btn_pdf_last.setEnabled(not at_last)

    def _pdf_first_page(self) -> None:
        """
        Navigate to the first PDF page.

        Args:
            None

        Returns:
            None
        """
        self.pdf_page_spin.setValue(1)

    def _pdf_prev_page(self) -> None:
        """
        Navigate to the previous PDF page.

        Args:
            None

        Returns:
            None
        """
        if self.pdf_current_page > 0:
            self.pdf_page_spin.setValue(self.pdf_current_page)

    def _pdf_next_page(self) -> None:
        """
        Navigate to the next PDF page.

        Args:
            None

        Returns:
            None
        """
        if self.pdf_current_page < self.pdf_total_pages - 1:
            self.pdf_page_spin.setValue(self.pdf_current_page + 2)

    def _pdf_last_page(self) -> None:
        """
        Navigate to the last PDF page.

        Args:
            None

        Returns:
            None
        """
        self.pdf_page_spin.setValue(self.pdf_total_pages)

    def _pdf_go_to_page(self, page: int) -> None:
        """
        Navigate to a specific PDF page by one-based index.

        Args:
            page: One-based page number

        Returns:
            None
        """
        self._render_pdf_page(page - 1)

    def _read_file_content(self, path: Path) -> str | None:
        """
        Read file content using common encodings.

        Args:
            path: Path to the file

        Returns:
            File content as string, or None if unable to decode
        """
        encodings = ["utf-8", "utf-8-sig", "latin-1", "cp1252", "ascii"]

        for encoding in encodings:
            try:
                with open(path, encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
            except Exception:
                return None

        return None

    def _highlight_content(self, content: str, path: Path) -> str:
        """
        Apply syntax highlighting to content using Pygments.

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

        formatter = HtmlFormatter(
            style="monokai",
            noclasses=True,
            nowrap=False,
            linenos="table" if self.show_line_numbers else False,
            cssclass="highlight",
            prestyles="font-family: Consolas, Monaco, monospace; font-size: 10pt;",
        )

        highlighted = highlight(content, lexer, formatter)

        if self.themes:
            bg_color = self.themes.get_color("background")
            bg_alt_color = self.themes.get_color("background_alt")
            text_secondary_color = self.themes.get_color("text_secondary")
            border_color = self.themes.get_color("border")
            text_color = self.themes.get_color("text")
        else:
            bg_color = "#1e1e1e"
            bg_alt_color = "#252526"
            text_secondary_color = "#858585"
            border_color = "#3e3e42"
            text_color = "#d4d4d4"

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
        """
        Clear the preview display and reset state.

        Args:
            None

        Returns:
            None
        """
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
        """
        Show an error message in the preview area.

        Args:
            message: Error message to display

        Returns:
            None
        """
        self.stacked_widget.setCurrentIndex(0)
        self.text_display.setPlainText(message)

    def _format_size(self, size: int) -> str:
        """
        Format file size for display.

        Args:
            size: File size in bytes

        Returns:
            Human-readable size string
        """
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def show_file_too_large(self, path: Path, size: int) -> None:
        """
        Show message when file is too large to preview.

        Args:
            path: Path to the file
            size: Actual file size

        Returns:
            None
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
        """
        Show message when file type is not previewable.

        Args:
            path: Path to the file

        Returns:
            None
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
