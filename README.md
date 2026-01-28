# Python Explorer (PyWindowsExplorer)

Windows‑native, dwupanelowy eksplorator plików napisany w Pythonie (PyQt6) z głęboką integracją z Windows (pywin32).

- System: **Windows (wymagane)**
- Python: **3.10+**
- Licencja: **MIT**

Szukasz instrukcji „dla użytkownika”? Zobacz: [INSTRUKCJA_UŻYTKOWANIA.md](INSTRUKCJA_UŻYTKOWANIA.md)

## Najważniejsze funkcje

- **Dwa panele (lewy/prawy)** z niezależną nawigacją.
- **Panel boczny**: Recent Folders, This PC (dyski i foldery systemowe), Favorites.
- **Podgląd (Preview Pane)**:
  - tekst/kod z podświetlaniem składni (Pygments),
  - obrazy,
  - PDF (PyMuPDF) z nawigacją po stronach.
- **Zaawansowane sortowanie i grupowanie** (name/size/date/extension/type; grupy: type/extension/date/size).
- **Menu kontekstowe** (Cut/Copy/Paste/Rename/Delete do Kosza/Properties).
- **Usuwanie bezpieczne**: „Delete” przenosi do **Kosza** (send2trash).
- **Integracja z zasobnikiem (tray)** i minimalizacja do traya.
- **Globalny skrót**: `Win + Y` przywraca okno (opcjonalnie; zależy od biblioteki `keyboard`).
- **Single instance + IPC**: kolejne uruchomienie przekazuje ścieżkę do już działającej instancji.
- **Własne edytory** + skojarzenia rozszerzeń (np. Notepad++, VS Code).
- **Otwieranie terminala**: preferuje Windows Terminal (`wt.exe`), fallback do `cmd.exe`.

## Zrzuty ekranu

Jeśli chcesz, mogę dodać sekcję ze screenami po dostarczeniu obrazów (np. do `docs/screenshots/`).

## Instalacja (dev / z kodu)

### 1) Utwórz środowisko i zainstaluj zależności

```powershell
cd e:\GitRepo\py_windows_explorer
python -m venv venv
venv\Scripts\Activate.ps1

pip install -r requirements.txt

# ważne dla pywin32/COM (czasem wymagane po instalacji)
python venv\Scripts\pywin32_postinstall.py -install
```

Alternatywnie (jeśli wolisz `pyproject.toml`):

```powershell
pip install -e .
# narzędzia dev (testy/linty/format)
pip install -e ".[dev]"
```

### 2) Uruchom

```powershell
python src\main.py
```

Uruchomienie z katalogiem startowym:

```powershell
python src\main.py "C:\Some\Path"
```

Start zminimalizowany do traya:

```powershell
python src\main.py --minimized
```

## Konfiguracja i ustawienia

- Ustawienia są zapisywane jako JSON w:
  - `%LOCALAPPDATA%\PyWindowsExplorer\config.json`
- `Settings` automatycznie **scala** zapisane wartości z domyślnymi (nowe klucze dostają wartości domyślne).

### Edytory i skojarzenia

W `Tools → Settings… → Editors` możesz dodać edytory i przypisać im rozszerzenia:

- przykłady: `.py, .txt, .md`
- wildcard: `*` (wszystkie pliki)

Gdy `Automatically select first matching editor` jest włączone, pliki otwierają się w pierwszym pasującym edytorze; w przeciwnym razie pojawia się wybór.

### Podgląd (Preview)

- Limit rozmiaru pliku do podglądu: ustawienie `preview_max_size_mb`.
- Możesz włączyć/wyłączyć typy podglądu: `text_code`, `images`, `documents`.
- Możesz wykluczyć wybrane rozszerzenia z podglądu.

Uwaga: podgląd PDF wymaga PyMuPDF; jeśli biblioteka jest niedostępna, PDF nie będzie previewowany.

## Skróty klawiszowe

Skróty są konfigurowalne w `Tools → Settings… → Shortcuts`.
Domyślne (wybrane):

- `Alt+Left` / `Alt+Right` – wstecz / dalej
- `Ctrl+X`, `Ctrl+C`, `Ctrl+V` – wytnij/kopiuj/wklej
- `Delete` – usuń do Kosza
- `F2` – zmiana nazwy
- `F5` – odśwież

Globalny skrót systemowy:

- `Win + Y` – przywraca aplikację (jeśli dostępna biblioteka `keyboard` i uda się zarejestrować hotkey)

## Jak to działa (architektura)

Projekt jest ułożony warstwowo:

- `src/ui/` – UI w PyQt6 (okno główne, moduły i handlery)
- `src/core/` – logika biznesowa (operacje na plikach, sortowanie, uruchamianie)
- `src/winapi/` – integracja z Windows Shell/Registry (pywin32)
- `src/config/` – ustawienia i motywy

Kluczowe elementy:

- `Settings` – zapis/odczyt konfiguracji i preferencji
- `FileManager` / `FileSystemItem` – enumeracja elementów folderu + właściwości
- `FileLauncher` – uruchamianie plików (domyślne skojarzenie lub własny edytor)
- `ShellOperations` – ikony, dialog właściwości, operacje schowka, Kosz
- `MainWindow` + handlery – spina UI, tray i zdarzenia

## Build: EXE (PyInstaller)

Wymagane: zainstalowane zależności + PyInstaller.

```powershell
pyinstaller WindowsExplorer.spec --clean --noconfirm
```

Artefakt:

- `dist/PyWindowsExplorer.exe`

## Build: MSI (WiX Toolset)

Szczegóły są opisane w [installer/README.md](installer/README.md).
W skrócie:

1) Zbuduj EXE (PyInstaller)
2) Zainstaluj WiX Toolset 6.0+
3) Uruchom:

```powershell
.\installer\build.ps1
# lub
.\installer\build.ps1 -Version "1.2.3.0"
```

MSI pojawi się w katalogu `installer/`.

## CLI: `pyex`

Instalator MSI potrafi dodać polecenie `pyex` do PATH (opcjonalna funkcja instalatora).
Przykłady:

```powershell
pyex .
pyex C:\Users\%USERNAME%\Documents
```

## Testy i jakość kodu

- Opis struktury i komend: [tests/README.md](tests/README.md)
- Interaktywny runner: `run_tests.ps1`

Najczęściej używane:

```powershell
pytest -v
pytest --cov=src --cov-report=html --cov-report=term-missing

ruff check src/
pylint src/ --recursive=y
mypy src/ --ignore-missing-imports
black --check src/
```

## Licencja

MIT — zobacz plik [LICENSE](LICENSE).
