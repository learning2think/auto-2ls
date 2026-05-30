# Daily Auto Tools

Daily Auto Tools - это персональная CLI-утилита для скучных задач: разбор папок, бэкапы, поиск дублей, DOCX/OCR, манифесты файлов, массовая замена текста, JSON, заметки и проверки окружения.

Проект написан на Python, работает без обязательных внешних библиотек и рассчитан в первую очередь на Windows.

## Установка

Быстрый запуск из папки проекта:

```powershell
python -m auto_tools --help
```

Установка команды `auto-tools`:

```powershell
python -m pip install -e .
auto-tools --help
```

Проверка проекта:

```powershell
python scripts/dev.py check
```

## 6 Главных Сценариев

### 1. Безопасно разобрать Downloads

```powershell
python -m auto_tools sort-files "C:\Users\acer\Downloads" --dry-run
python -m auto_tools sort-files "C:\Users\acer\Downloads"
```

### 2. Найти старые файлы перед очисткой

```powershell
python -m auto_tools old-files "C:\Users\acer\Downloads" --days 30 --recursive --dry-run
```

### 3. Запустить правила автоматизации папки

```powershell
python -m auto_tools rules-init --dry-run
python -m auto_tools rules-list
python -m auto_tools rules-run downloads --dry-run
```

### 4. Сделать бэкап и проверить его

```powershell
python -m auto_tools backup "C:\Work\project" "D:\Backups"
python -m auto_tools manifest-create "C:\Work\project" "D:\Backups\project.json"
python -m auto_tools manifest-check "D:\Backups\project.json" --folder "C:\Work\project"
```

### 5. Вытащить текст из документов

```powershell
python -m auto_tools docx-text "C:\Docs\contract.docx" --output "C:\Docs\contract.txt"
python -m auto_tools ocr "C:\Scans\page.jpg" --output "C:\Scans\page.txt"
```

### 6. Проверить окружение и конфиг

```powershell
python -m auto_tools doctor
python -m auto_tools config-init --dry-run
python -m auto_tools config-show
```

## Конфигурация

Daily Auto Tools ищет `auto-tools.toml` в таком порядке:

1. путь из переменной окружения `AUTO_TOOLS_CONFIG`;
2. `auto-tools.toml` в текущей папке;
3. `~/auto-tools.toml`.

Создать стартовый конфиг:

```powershell
python -m auto_tools config-init --dry-run
python -m auto_tools config-init
```

Поддерживаемые настройки:

```toml
[paths]
notes_dir = "notes"
backup_dir = "D:/Backups"

[ocr]
lang = "rus+eng"

[output]
color = "auto"

[replace_text]
extensions = [".txt", ".md", ".py", ".json"]

[profiles]
downloads = "~/Downloads"
work = "~/Documents"
screenshots = "~/Pictures/Screenshots"

[automation.downloads]
source = "~/Downloads"
recursive = false

[[automation.downloads.rules]]
name = "Images"
extensions = [".jpg", ".jpeg", ".png", ".webp"]
target = "~/Pictures/Inbox"
action = "move"

[[automation.downloads.rules]]
name = "Archives"
extensions = [".zip", ".rar", ".7z"]
older_than_days = 7
target = "D:/Archive/Downloads"
action = "move"
```

Явные аргументы CLI имеют приоритет над конфигом.

## Безопасность

- Массовые операции поддерживают `--dry-run`, если могут изменить много файлов.
- Для правил автоматизации сначала используй `rules-run GROUP --dry-run`.
- Удаление выполняется только через явный флаг `--delete`.
- Команды показывают таблицу планируемых изменений и блок `Summary`.
- Имена создаваемых файлов защищены от случайного перезаписывания там, где это нужно.
- `docx-text` и `ocr` без `--output` выводят сырой текст, чтобы его можно было перенаправлять.

## Вывод И Цвета

Вывод использует единый стиль: `[OK]`, `[WARN]`, `[ERROR]`, таблицы и `Summary`.

```powershell
python -m auto_tools --color always folder-report "C:\Users\acer\Downloads"
python -m auto_tools --no-color folder-report "C:\Users\acer\Downloads"
```

Также поддерживается стандартная переменная `NO_COLOR=1`.

## Команды

| Команда | Назначение |
| --- | --- |
| `doctor` | Проверить Python, PATH, Git, GitHub CLI, Tesseract и кодировку терминала. |
| `config-init` | Создать стартовый `auto-tools.toml`. |
| `config-show` | Показать активную конфигурацию. |
| `config-path` | Показать пути конфигурации. |
| `rules-init` | Создать или показать пример automation-правил. |
| `rules-list` | Показать группы и правила автоматизации. |
| `rules-run` | Вручную применить правила к группе папок. |
| `sort-files` | Разобрать файлы по категориям. |
| `rename` | Массово переименовать файлы. |
| `clean-empty` | Удалить пустые папки. |
| `find-dupes` | Найти или удалить дубликаты. |
| `backup` | Создать zip-бэкап. |
| `old-files` | Найти, перенести или удалить старые файлы. |
| `folder-report` | Показать, что занимает место в папке. |
| `manifest-create` | Создать манифест файлов с SHA-256. |
| `manifest-check` | Проверить папку по манифесту. |
| `folder-diff` | Сравнить две папки по путям и хешам. |
| `hash-file` | Посчитать хеши файлов. |
| `recent-files` | Показать недавно измененные файлы. |
| `replace-text` | Заменить текст во многих файлах. |
| `json-format` | Отформатировать или проверить JSON. |
| `docx-text` | Извлечь текст из DOCX. |
| `docx-search` | Найти текст внутри DOCX. |
| `docx-collect` | Собрать DOCX/TXT/MD в один файл. |
| `ocr` | Распознать текст на изображении через Tesseract. |
| `note` | Добавить заметку в дневной лог. |
| `timer` | Запустить фокус-таймер. |
| `todo` | Собрать TODO/FIXME из файлов. |

Подробный справочник: [docs/commands.md](docs/commands.md).

## Troubleshooting

### `tesseract` не найден

Установи Tesseract:

```powershell
winget install UB-Mannheim.TesseractOCR
```

Или передай путь явно:

```powershell
python -m auto_tools ocr "C:\Scans\page.jpg" --tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### GitHub CLI не найден

```powershell
winget install GitHub.cli
```

Если `gh` установлен, но не виден, проверь PATH или запусти `doctor`.

### Русский текст выглядит странно

Файлы документации сохранены в UTF-8. В старом PowerShell можно переключить вывод:

```powershell
chcp 65001
```

## Roadmap

См. [docs/roadmap.md](docs/roadmap.md).

## Лицензия

MIT.
