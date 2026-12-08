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
    QVBoxLayout,
    QWidget,
)

PAGE_GAP = 12
MARGIN = 12
BASE_DPI = 1.5


class PdfViewer(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PDF-Reader")
        self.resize(950, 780)

        self.doc: fitz.Document | None = None
        self.zoom = 1.0
        self.page_labels: list[QLabel] = []
        self.page_sizes: list[tuple[int, int]] = []
        self.current_page = 0

        self.canvas = QWidget()
        self.canvas_layout = QVBoxLayout(self.canvas)
        self.canvas_layout.setContentsMargins(MARGIN, MARGIN, MARGIN, MARGIN)
        self.canvas_layout.setSpacing(PAGE_GAP)
        self.canvas_layout.setAlignment(Qt.AlignHCenter | Qt.AlignTop)

        self.placeholder = QLabel("Откройте PDF: файл → открыть (Ctrl+O)")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.canvas_layout.addWidget(self.placeholder)

        self.scroll = QScrollArea()
        self.scroll.setWidget(self.canvas)
        self.scroll.setWidgetResizable(True)
        self.scroll.setAlignment(Qt.AlignHCenter)
        self.scroll.verticalScrollBar().valueChanged.connect(self._update_status)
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

        page_menu = self.menuBar().addMenu("Переход")
        next_page = QAction("Следующая страница", self)
        next_page.setShortcut(QKeySequence.MoveToNextPage)
        next_page.triggered.connect(lambda: self.go_to_page(self.current_page + 1))
        page_menu.addAction(next_page)

        prev_page = QAction("Предыдущая страница", self)
        prev_page.setShortcut(QKeySequence.MoveToPreviousPage)
        prev_page.triggered.connect(lambda: self.go_to_page(self.current_page - 1))
        page_menu.addAction(prev_page)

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
        self.current_page = 0
        self.setWindowTitle(f"{path.rsplit('/', 1)[-1].rsplit(chr(92), 1)[-1]} — PDF-Reader")
        self.build_pages()

    def _clear_pages(self) -> None:
        for label in self.page_labels:
            self.canvas_layout.removeWidget(label)
            label.deleteLater()
        self.page_labels = []
        self.page_sizes = []

    def build_pages(self) -> None:
        if not self.doc:
            return
        self._clear_pages()
        if self.placeholder is not None:
            self.canvas_layout.removeWidget(self.placeholder)
            self.placeholder.deleteLater()
            self.placeholder = None

        for index in range(self.doc.page_count):
            page = self.doc.load_page(index)
            rect = page.rect
            width = int(rect.width * BASE_DPI * self.zoom)
            height = int(rect.height * BASE_DPI * self.zoom)
            self.page_sizes.append((width, height))

            label = QLabel()
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("background: white; border: 1px solid #c4c4c4;")
            label.setFixedSize(width, height)
            self.canvas_layout.addWidget(label, 0, Qt.AlignHCenter)
            self.page_labels.append(label)

        self.render_all()
        self._update_status()

    def render_all(self) -> None:
        if not self.doc:
            return
        for index, label in enumerate(self.page_labels):
            page = self.doc.load_page(index)
            width, height = self.page_sizes[index]
            pix = page.get_pixmap(
                matrix=fitz.Matrix(BASE_DPI * self.zoom, BASE_DPI * self.zoom),
                alpha=False,
            )
            image = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888)
            label.setPixmap(QPixmap.fromImage(image.copy()))

    def set_zoom(self, value: float) -> None:
        self.zoom = min(max(value, 0.2), 6.0)
        if not self.doc:
            return
        kept = self.current_page
        self.build_pages()
        self.go_to_page(kept, align_top=True)

    def page_offsets(self) -> list[int]:
        offsets = []
        running = MARGIN
        for _, height in self.page_sizes:
            offsets.append(running)
            running += height + PAGE_GAP
        return offsets

    def go_to_page(self, index: int, align_top: bool = True) -> None:
        if not self.page_labels:
            return
        index = max(0, min(index, len(self.page_labels) - 1))
        self.current_page = index
        self.scroll.verticalScrollBar().blockSignals(True)
        if align_top:
            offsets = self.page_offsets()
            self.scroll.verticalScrollBar().setValue(max(0, offsets[index] - MARGIN))
        self.scroll.verticalScrollBar().blockSignals(False)
        self._refresh_status_text()

    def _refresh_status_text(self) -> None:
        if not self.page_labels:
            self.status_label.setText("Страница: —")
            return
        self.status_label.setText(
            f"Страница: {self.current_page + 1} / {len(self.page_labels)}"
        )

    def page_at_scroll(self, scroll_y: int) -> int:
        index = 0
        for i, offset in enumerate(self.page_offsets()):
            if offset <= scroll_y:
                index = i
            else:
                break
        return index

    def _update_status(self) -> None:
        if not self.page_labels:
            self.status_label.setText("Страница: —")
            return
        scroll_y = self.scroll.verticalScrollBar().value() + MARGIN + 40
        self.current_page = self.page_at_scroll(scroll_y)
        self._refresh_status_text()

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
