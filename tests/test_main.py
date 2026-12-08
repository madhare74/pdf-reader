import fitz
from PySide6.QtCore import Qt

from main import PdfViewer


def make_pdf(path, pages=3):
    doc = fitz.open()
    for i in range(pages):
        page = doc.new_page()
        page.insert_text((72, 100), f"Page {i + 1}", fontsize=28)
    doc.save(str(path))
    doc.close()
    return str(path)


def test_starts_without_document(qtbot):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    assert viewer.doc is None
    assert "Страница: —" in viewer.status_label.text()


def test_load_and_navigate_pages(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)

    viewer.load_pdf(make_pdf(tmp_path / "sample.pdf", pages=3))

    assert viewer.doc is not None
    assert viewer.doc.page_count == 3
    assert viewer.page_index == 0
    assert viewer.status_label.text() == "Страница: 1 / 3"

    viewer.next_page()
    assert viewer.page_index == 1
    assert viewer.status_label.text() == "Страница: 2 / 3"

    viewer.prev_page()
    assert viewer.page_index == 0

    viewer.prev_page()
    assert viewer.page_index == 0


def test_next_page_stops_at_last(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "two.pdf", pages=2))

    for _ in range(5):
        viewer.next_page()

    assert viewer.page_index == 1
    assert viewer.status_label.text() == "Страница: 2 / 2"


def test_zoom_is_clamped(qtbot):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)

    viewer.set_zoom(100.0)
    assert viewer.zoom <= 6.0

    viewer.set_zoom(0.001)
    assert viewer.zoom >= 0.2
