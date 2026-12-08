# WinStarter

Стартовый каркас десктоп-приложения для Windows на **Python 3.12 + PySide6**.

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install PySide6
python main.py
```

## Тесты

```bash
pip install pytest pytest-qt
QT_QPA_PLATFORM=offscreen pytest -q
```

## Сборка .exe

Локально:

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name WinStarter main.py
# результат: dist/WinStarter.exe
```

На GitHub: каждый push в `main` запускает workflow `.github/workflows/build.yml` — тесты, затем сборка `.exe`, артефакт скачивается во вкладке **Actions**.