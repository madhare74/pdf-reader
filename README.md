# PDF-Reader

Лёгкий просмотрщик PDF для Windows на **Python 3.12 + PySide6 + PyMuPDF**.

## Возможности

- Открытие PDF двойным кликом по файлу (путь передаётся аргументом командной строки)
- Непрерывная прокрутка всех страниц, как в Acrobat Reader
- Ленивый рендер: отрисовываются только видимые страницы — запуск и прокрутка больших документов быстрые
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

Открыть конкретный файл:

```bash
python main.py "C:\путь\к\файлу.pdf"
```

## Тесты

```bash
pip install pytest pytest-qt
$env:QT_QPA_PLATFORM="offscreen"; pytest -q
```

## Сборка

Локально:

```bash
pip install pyinstaller
pyinstaller --noconfirm --onedir --windowed --name PdfReader main.py
# результат: dist\PdfReader\PdfReader.exe
```

На GitHub: каждый push в `main` запускает workflow `.github/workflows/build.yml` —
сначала тесты, затем сборка. Готовый архив скачивается из артефакта `PdfReader`
во вкладке **Actions**.

### Почему `--onedir`, а не `--onefile`

`--onefile` на каждом запуске распаковывает весь бандл (~100 МБ) во временную папку —
Windows при двойном клике по PDF показывает это как «долгий запуск».
`--onedir` держит файлы рядом и стартует почти мгновенно.

### Ассоциация файлов

Чтобы PDF открывался двойным кликом в этом приложении:

1. Распакуй `PdfReader.zip` в постоянную папку (например `C:\Apps\PdfReader`).
2. Кликни правой кнопкой по любому `.pdf` → **Открыть с помощью** → **Выбрать другое приложение**.
3. **Ещё приложения** → **Искать в Microsoft Store** → прокрути вниз до **Выбрать приложение на этом компьютере**.
4. Укажи путь `C:\Apps\PdfReader\PdfReader.exe`, отметь **Всегда использовать**.
