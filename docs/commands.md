# Commands Reference

Все команды поддерживают `--help`. Глобальные опции ставятся перед именем команды:

```powershell
python -m auto_tools --no-color doctor
python -m auto_tools --color always folder-report "C:\Users\acer\Downloads"
```

## System

- `doctor` - проверяет Python, PATH, кодировку терминала, Git, GitHub CLI и Tesseract.
- `config-init [--output PATH] [--force] [--dry-run]` - создает стартовый TOML-конфиг.
- `config-show` - показывает активный конфиг и значения по умолчанию.
- `config-path` - показывает активный и стандартный путь конфига.
- `rules-init [--output PATH] [--force] [--dry-run]` - создает или показывает пример секции automation.
- `rules-list [GROUP]` - показывает automation-группы и правила.
- `rules-run GROUP [--dry-run] [--limit N]` - вручную применяет правила к группе.

## Files And Cleanup

- `sort-files FOLDER [--recursive] [--dry-run]` - раскладывает файлы по категориям.
- `rename FOLDER [--prefix NAME] [--start N] [--dry-run]` - переименовывает файлы в нумерованный шаблон.
- `clean-empty FOLDER [--dry-run]` - удаляет пустые папки снизу вверх.
- `find-dupes FOLDER [--recursive] [--delete]` - ищет дубликаты по SHA-256.
- `old-files FOLDER --days N [--recursive] [--extensions ...] [--move-to PATH] [--delete] [--dry-run]` - работает со старыми файлами.
- `folder-report FOLDER [--top N] [--output PATH]` - строит отчет по размеру папки.

## Backups And Integrity

- `backup SOURCE [DESTINATION]` - создает zip-бэкап. Если `DESTINATION` не передан, используется `paths.backup_dir`.
- `manifest-create FOLDER OUTPUT [--no-recursive]` - сохраняет список файлов, размеры и SHA-256.
- `manifest-check MANIFEST [--folder FOLDER]` - проверяет папку по манифесту.
- `folder-diff LEFT RIGHT [--no-recursive]` - сравнивает две папки.
- `hash-file FILE... [--algorithm sha256|sha1|md5]` - считает хеши файлов.

## Text, JSON, Documents

- `replace-text FOLDER FIND REPLACE [--recursive] [--extensions ...] [--dry-run]` - заменяет текст в файлах.
- `json-format FILE [--output PATH] [--in-place] [--check] [--indent N] [--sort-keys]` - форматирует или проверяет JSON.
- `todo FOLDER [--recursive]` - собирает TODO/FIXME.
- `docx-text FILE [--output PATH]` - извлекает текст из DOCX.
- `docx-search FOLDER QUERY [--recursive]` - ищет текст в DOCX.
- `docx-collect OUTPUT INPUT... [--recursive]` - собирает DOCX/TXT/MD в один файл.
- `ocr IMAGE [--output PATH] [--lang LANG] [--psm N] [--tesseract PATH]` - распознает текст через Tesseract.

## Personal Productivity

- `note TEXT... [--folder PATH]` - пишет заметку в дневной лог. Если `--folder` не передан, используется `paths.notes_dir`.
- `timer MINUTES [--message TEXT]` - запускает таймер.
- `recent-files FOLDER [--days N] [--top N] [--recursive] [--extensions ...]` - показывает недавно измененные файлы.
