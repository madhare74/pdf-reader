# PDF-Reader

Лёгкий просмотрщик PDF для Windows на **Python 3.12 + PySide6 + PyMuPDF**.

## Возможности

- Открытие PDF (`Ctrl+O`)
- Листание страниц (`PageDown` / `PageUp`)
- Масштаб (`Ctrl+=` / `Ctrl+-`, а также `Ctrl` + колесо мыши)
- Строка статуса с номером текущей страницы и общим числом страниц

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install PySide6 PyMuPDF
python main.py
```

## Тесты

```bash
pip install pytest pytest-qt
$env:QT_QPA_PLATFORM="offscreen"; pytest -q
```

## Сборка .exe

Локально:

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name PdfReader main.py
# результат: dist/PdfReader.exe
```

На GitHub: каждый push в `main` запускает workflow `.github/workflows/build.yml` —
сначала тесты, затем сборка `.exe`. Готовый файл скачивается из артефакта
`PdfReader-exe` во вкладке **Actions**.
