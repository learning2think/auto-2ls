# Daily Auto Tools

Набор маленьких программ для автоматизации скучных бытовых задач: разобрать папку, переименовать много файлов, найти дубли, сделать zip-бэкап, записать быструю заметку, собрать TODO, вытащить текст из DOCX, распознать текст с фото и запустить фокус-таймер.

Проект написан на Python и не требует внешних библиотек.

## Быстрый запуск

```powershell
python -m auto_tools --help
```

Если захочется установить CLI-команду `auto-tools`:

```powershell
python -m pip install -e .
auto-tools --help
```

## Проверка проекта

```powershell
python scripts/dev.py check
```

Эта команда компилирует модули, запускает тесты и проверяет, что CLI стартует.

## Команды

### Разобрать файлы по типам

```powershell
python -m auto_tools sort-files "C:\Users\acer\Downloads" --dry-run
python -m auto_tools sort-files "C:\Users\acer\Downloads"
```

Файлы будут разложены по папкам `images`, `documents`, `archives`, `video`, `audio`, `code`, `other` и так далее.

### Массово переименовать файлы

```powershell
python -m auto_tools rename "C:\Temp\photos" --prefix vacation --dry-run
python -m auto_tools rename "C:\Temp\photos" --prefix vacation
```

Пример результата: `vacation_001.jpg`, `vacation_002.jpg`, `vacation_003.jpg`.

### Найти дубликаты

```powershell
python -m auto_tools find-dupes "C:\Users\acer\Downloads" --recursive
```

Удалить лишние копии, оставив первый файл:

```powershell
python -m auto_tools find-dupes "C:\Users\acer\Downloads" --recursive --delete
```

### Удалить пустые папки

```powershell
python -m auto_tools clean-empty "C:\Temp" --dry-run
python -m auto_tools clean-empty "C:\Temp"
```

### Сделать zip-бэкап

```powershell
python -m auto_tools backup "C:\Work\project" "C:\Backups"
```

Архив получит имя с датой и временем.

### Быстрая заметка в дневной лог

```powershell
python -m auto_tools note Купил домен, завтра настроить DNS
```

Заметка будет добавлена в `notes/YYYY-MM-DD.md`.

### Фокус-таймер

```powershell
python -m auto_tools timer 25 --message "Пора сделать перерыв"
```

### Собрать TODO/FIXME из файлов

```powershell
python -m auto_tools todo "." --recursive
```

### Вытащить текст из DOCX

```powershell
python -m auto_tools docx-text "C:\Docs\contract.docx"
python -m auto_tools docx-text "C:\Docs\contract.docx" --output "C:\Docs\contract.txt"
```

Команда не требует Microsoft Word и внешних библиотек.

### Найти текст внутри DOCX-файлов

```powershell
python -m auto_tools docx-search "C:\Docs" "счет" --recursive
```

### Собрать DOCX/TXT/MD в один текстовый файл

```powershell
python -m auto_tools docx-collect "C:\Docs\all_notes.txt" "C:\Docs" --recursive
```

Удобно, когда нужно быстро собрать материалы из разных документов в один файл для поиска, архива или дальнейшей обработки.

### Преобразовать фото или скан в текст

Для OCR нужен установленный Tesseract. На Windows можно попробовать:

```powershell
winget install UB-Mannheim.TesseractOCR
```

После установки:

```powershell
python -m auto_tools ocr "C:\Scans\page.jpg" --output "C:\Scans\page.txt"
```

По умолчанию используется русский и английский языки: `--lang rus+eng`. Если `tesseract.exe` установлен, но не найден автоматически:

```powershell
python -m auto_tools ocr "C:\Scans\page.jpg" --tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Идеи для следующих программ

- автоматическое создание структуры папок для нового проекта;
- мониторинг папки Downloads и авторазбор новых файлов;
- генератор отчетов по времени изменения файлов;
- очистка старых скриншотов и временных архивов;
- маленький локальный планировщик повторяющихся задач.

## Лицензия

MIT. Можно свободно использовать, менять и развивать.
