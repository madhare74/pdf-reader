import sys

import fitz
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QImage, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QScrollArea,
    QSizePolicy,
)


class PdfViewer(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PDF-Reader")
        self.resize(900, 700)

        self.doc: fitz.Document | None = None
        self.page_index = 0
        self.zoom = 1.0

        self.image_label = QLabel("Откройте PDF: файл → открыть (Ctrl+O)")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.scroll = QScrollArea()
        self.scroll.setWidget(self.image_label)
        self.scroll.setWidgetResizable(True)
        self.setCentralWidget(self.scroll)

        self.status_label = QLabel("Страница: —")
        self.statusBar().addWidget(self.status_label)

        self._build_menu()

    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu("Файл")

        open_action = QAction("Открыть…", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)

        quit_action = QAction("Выход", self)
        quit_action.setShortcut(QKeySequence.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        view_menu = self.menuBar().addMenu("Вид")
        zoom_in = QAction("Увеличить", self)
        zoom_in.setShortcut(QKeySequence.ZoomIn)
        zoom_in.triggered.connect(lambda: self.set_zoom(self.zoom * 1.15))
        view_menu.addAction(zoom_in)

        zoom_out = QAction("Уменьшить", self)
        zoom_out.setShortcut(QKeySequence.ZoomOut)
        zoom_out.triggered.connect(lambda: self.set_zoom(self.zoom / 1.15))
        view_menu.addAction(zoom_out)

        next_page = QAction("Следующая страница", self)
        next_page.setShortcut(QKeySequence.MoveToNextPage)
        next_page.triggered.connect(self.next_page)
        view_menu.addAction(next_page)

        prev_page = QAction("Предыдущая страница", self)
        prev_page.setShortcut(QKeySequence.MoveToPreviousPage)
        prev_page.triggered.connect(self.prev_page)
        view_menu.addAction(prev_page)

    def open_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Открыть PDF", "", "PDF (*.pdf)")
        if path:
            self.load_pdf(path)

    def load_pdf(self, path: str) -> None:
        try:
            doc = fitz.open(path)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{exc}")
            return
        if doc.page_count == 0:
            QMessageBox.warning(self, "Пустой файл", "В документе нет страниц.")
            return
        self.doc = doc
        self.page_index = 0
        self.setWindowTitle(f"{path.rsplit('/', 1)[-1]} — PDF-Reader")
        self.render_page()

    def set_zoom(self, value: float) -> None:
        self.zoom = min(max(value, 0.2), 6.0)
        self.render_page()

    def next_page(self) -> None:
        if self.doc and self.page_index < self.doc.page_count - 1:
            self.page_index += 1
            self.render_page()

    def prev_page(self) -> None:
        if self.doc and self.page_index > 0:
            self.page_index -= 1
            self.render_page()

    def render_page(self) -> None:
        if not self.doc:
            return
        page = self.doc.load_page(self.page_index)
        matrix = fitz.Matrix(self.zoom * 1.5, self.zoom * 1.5)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        image = QImage(
            pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888
        )
        self.image_label.setPixmap(QPixmap.fromImage(image.copy()))
        self.image_label.resize(pix.width, pix.height)
        self.status_label.setText(
            f"Страница: {self.page_index + 1} / {self.doc.page_count}"
        )

    def wheelEvent(self, event) -> None:  # noqa: N802
        if event.modifiers() & Qt.ControlModifier:
            if event.angleDelta().y() > 0:
                self.set_zoom(self.zoom * 1.1)
            else:
                self.set_zoom(self.zoom / 1.1)
            event.accept()
        else:
            super().wheelEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    window = PdfViewer()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
