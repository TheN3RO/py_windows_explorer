# Instrukcja obsługi (PL) — Python Explorer

Ta instrukcja opisuje, jak używać program **Python Explorer**. Wszystkie nazwy przycisków i opcji są podane dokładnie tak, jak widoczne są w programie.

## 1) Uruchomienie programu

1. Uruchom **Python Explorer**.
2. Jeśli program uruchamia się z ikoną w zasobniku (obok zegara), kliknij na ikonę i wybierz **Show**.

Jeśli program był już uruchomiony i próbujesz uruchomić go ponownie, może pojawić się okno **Open in Python Explorer**.

## 2) Okno główne

W oknie są trzy główne części:

1. **Panel boczny** po lewej stronie (lista skrótów do folderów).
2. Dwie listy plików i folderów:
   - lewa lista (z polem **Enter path (Left)...**)
   - prawa lista (z polem **Enter path (Right)...**)
3. (Opcjonalnie) **Preview** - podgląd pliku po prawej stronie.

Na dole jest pasek z krótkimi komunikatami (np. ile elementów jest w folderze, rozmiar wybranego pliku).

## 3) Panel boczny (po lewej)

W panelu bocznym znajdują się sekcje:

- **Recent Folders** - ostatnio używane foldery
- **This PC** - dyski (np. **C:**) i typowe foldery (np. **Desktop**, **Documents**, **Downloads**)
- **Favorites** - ulubione foldery

### Otwieranie folderu z panelu bocznego

1. Kliknij dwa razy na wybrany folder w panelu bocznym.
2. Folder otworzy się w lewej liście (lewy panel).

### Menu po kliknięciu prawym przyciskiem w panelu bocznym

Kliknij prawym przyciskiem na folder w panelu bocznym, aby zobaczyć menu.

Możesz zobaczyć m.in.:

- **Open in Left Pane** - otwiera folder w lewej liście
- **Open in Right Pane** - otwiera folder w prawej liście
- **Add to Favorites** - dodaje folder do **Favorites**
- **Remove from Favorites** - usuwa folder z **Favorites**
- **Clear Recent Folders** - czyści listę w **Recent Folders**

## 4) Dwie listy plików i folderów (lewa i prawa)

Każda lista ma u góry:

- przycisk z ikoną strzałki w górę (najedź myszą, aby zobaczyć podpowiedź):
  - **Go to parent directory (Left)** lub **Go to parent directory (Right)**
- pole wpisywania ścieżki:
  - **Enter path (Left)...** lub **Enter path (Right)...**
- przycisk **Go**

### Przejście do folderu wyżej

1. Kliknij przycisk ze strzałką w górę (obok pola ścieżki).
2. Zostaniesz przeniesiony o jeden poziom wyżej.

### Przejście do folderu przez wpisanie ścieżki

1. Kliknij w pole **Enter path (Left)...** lub **Enter path (Right)...**.
2. Wpisz ścieżkę folderu (np. `C:\Users\TwojeImie\Downloads`).
3. Kliknij **Go** (albo naciśnij Enter).

Jeśli ścieżka jest błędna, program pokaże okno **Invalid Path**.

### Otwieranie folderu

1. Kliknij dwa razy na folder na liście.
2. Wejdziesz do tego folderu.

### Otwieranie pliku

1. Kliknij dwa razy na plik.
2. Plik zostanie otwarty.

Jeśli dla tego typu pliku masz ustawione własne edytory, program może:

- od razu otworzyć plik w jednym z nich, albo
- pokazać okno **Select Editor** z pytaniem **Choose an editor to open 'nazwa_pliku':**

## 5) Kolumny na liście

W listach plików są kolumny:

- **Name** - nazwa
- **Size** - rozmiar (dla plików)
- **Type** - typ (dla folderów: **Folder**)
- **Modified** - data i godzina zmiany

## 6) Menu po kliknięciu prawym przyciskiem na pliku lub folderze

Kliknij prawym przyciskiem na pliku lub folderze w liście.

### Dla pliku możesz zobaczyć:

- **Open** - otwiera plik
- **Open With** - wybór programu (jeśli jest dostępny)
- **Cut** - przygotowuje do przeniesienia
- **Copy** - kopiuje
- **Paste** - wkleja (pojawia się, gdy coś jest przygotowane do wklejenia)
- **Rename** - zmiana nazwy
- **Delete (to Recycle Bin)** - usuwa do kosza
- **Properties** - pokazuje okno właściwości pliku

### Dla folderu możesz zobaczyć:

- **Open in Explorer** - otwiera folder w Eksploratorze Windows
- **Open in Terminal** - otwiera folder w oknie poleceń
- **Add to Favorites** / **Remove from Favorites** - dodaje lub usuwa z ulubionych
- (oraz te same opcje co wyżej: **Cut**, **Copy**, **Paste**, **Rename**, **Delete (to Recycle Bin)**, **Properties**)

### Usuwanie (do kosza)

Po wybraniu **Delete (to Recycle Bin)** pojawi się pytanie w oknie **Confirm Delete**:

- jeśli wybierzesz **Yes** - element trafi do kosza
- jeśli wybierzesz **No** - nic się nie zmieni

## 7) Zmiana nazwy (Rename)

1. Zaznacz jeden plik lub jeden folder.
2. Kliknij prawym przyciskiem i wybierz **Rename**.
3. Wpisz nową nazwę i naciśnij Enter.

Jeśli nazwa jest niepoprawna, program pokaże okno **Invalid Name**.
Jeśli taka nazwa już istnieje, program pokaże okno **File Exists**.

## 8) Pasek narzędzi (góra okna)

Na górze są przyciski z ikonami. Najłatwiej je rozpoznać po podpowiedzi, która pojawia się po najechaniu myszą.

Najważniejsze podpowiedzi, które możesz zobaczyć:

- **Go back (Alt+Left)** - wraca do poprzedniego folderu
- **Go forward (Alt+Right)** - przechodzi do następnego folderu
- **Add New Item (Ctrl+N)** - menu tworzenia nowego elementu
- **Refresh (F5)** - odświeża widok
- **Show Search/Filter Options** - pokazuje dodatkowy pasek wyszukiwania i sortowania

### „Add New Item (Ctrl+N)”

Po kliknięciu pojawia się menu:

- **New Folder** - tworzy nowy folder
- **New File** - tworzy nowy plik

Program poprosi o nazwę w oknie:

- dla folderu: **New Folder** → **Enter folder name:**
- dla pliku: **New File** → **Enter file name:**

## 9) Wyszukiwanie i porządkowanie listy (panel po „Show Search/Filter Options”)

Po włączeniu tego panelu zobaczysz:

- pole **Search:** z miejscem na tekst **Filter by name...**
- listę **Sort:**
- listę **Group:**

### Search

1. Wpisz tekst w polu **Search:**.
2. Lista pokaże tylko elementy, których nazwa zawiera wpisany tekst.

### Sort

W polu **Sort:** wybierasz, według czego program ma uporządkować listę, np. **Name**, **Size**, **Modified Date**, **Created Date**, **Extension**, **Type**.

### Group

W polu **Group:** wybierasz grupowanie elementów listy, np. **None**, **Type**, **Extension**, **Modified Date**, **Size**.

## 10) Podgląd pliku (Preview)

Jeśli włączony jest podgląd, po kliknięciu na plik zobaczysz jego podgląd w części **Preview**.

Podgląd może pokazać m.in.:

- treść pliku tekstowego
- obraz
- PDF (z przyciskami do zmiany stron)

Jeśli plik jest zbyt duży, podgląd pokaże komunikat „File too large to preview…”.
Jeśli nie da się zrobić podglądu, zobaczysz informację „Cannot preview this file type.”

## 11) Menu na górze (File / Navigate / View / Tools / Help)

### File

- **Open Location...** - wybór folderu w oknie **Select Directory**
- **Exit** - zamyka okno programu

### Navigate

- **Back** - cofnięcie
- **Forward** - przejście do przodu

### View

- **Show Hidden Files** - pokazuje ukryte pliki
- **Show System Files** - pokazuje pliki systemowe
- **Show Preview Pane** - pokazuje/ukrywa **Preview**
- **Refresh** - odświeża widok

### Tools

- **Settings...** - otwiera ustawienia

### Help

- **About** - pokazuje okno „About Python Explorer”

## 12) Ustawienia (Settings)

Wejdź w **Tools** → **Settings...**.

W oknie **Settings** są zakładki:

- **General**
- **Editors**
- **Display**
- **Shortcuts**

Na dole są przyciski:

- **OK** - zapisuje i zamyka
- **Cancel** - zamyka bez zapisywania
- **Apply** - zapisuje bez zamykania

### Zakładka „General”

W tej zakładce możesz zaznaczać opcje, np.:

- **Automatically select first matching editor** - gdy jest włączone, program sam wybiera pierwszy pasujący edytor do pliku
- **Run at Windows startup** - uruchamia program razem z Windows
- **Show tray notification when minimizing** - pokazuje powiadomienie przy ukryciu do zasobnika

### Zakładka „Editors”

Tutaj dodajesz programy, w których mają otwierać się wybrane pliki.

Przyciski:

- **Add Editor...** - dodaje nowy program
- **Edit...** - zmienia zaznaczony program
- **Remove** - usuwa zaznaczony program

W oknie **Editor Settings**:

- pole **Name:** – nazwa (np. Notepad++)
- pole **Executable:** i przycisk **Browse...** - wybór pliku programu
- pole **File Extensions:** - wpisz np. `.txt, .py` albo `*` (dla wszystkich)
- przyciski **OK** i **Cancel**

### Zakładka „Display”

W tej zakładce są opcje widoku, m.in.:

- **Show hidden files**
- **Show system files**
- **Always show folders first**

Jest też część **Preview Pane**, np.:

- **Show preview pane**
- **Show line numbers**
- **Max preview file size:** (w MB)

### Zakładka „Shortcuts”

Tu możesz zmienić skróty klawiaturowe.

- przycisk **Change...** - zmienia skrót dla danej akcji
- przycisk **Reset to Defaults** - przywraca skróty domyślne

## 13) Ikona w zasobniku (obok zegara)

Gdy zamkniesz okno, program może schować się do zasobnika (zamiast całkowicie się zamknąć).

Kliknij prawym przyciskiem ikonę programu w zasobniku:

- **Show** - pokazuje okno
- **Exit** - zamyka program
