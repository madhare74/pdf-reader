import os

import fitz

from main import PAGE_GAP, MARGIN, BASE_DPI, PdfViewer, open_initial_file


def make_pdf(path, pages=3):
    doc = fitz.open()
    for i in range(pages):
        page = doc.new_page(width=420, height=595)
        page.insert_text((72, 100), f"Page {i + 1}", fontsize=28)
    doc.save(str(path))
    doc.close()
    return str(path)


def test_starts_without_document(qtbot):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    assert viewer.doc is None
    assert viewer.page_labels == []
    assert "Страница: —" in viewer.status_label.text()


def test_load_renders_pages_lazily(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    pdf_path = make_pdf(tmp_path / "lazy.pdf", pages=15)

    viewer.load_pdf(pdf_path)

    assert viewer.doc.page_count == 15
    assert len(viewer.page_labels) == 15
    # только начальное окно страниц отрендерено, остальные — нет
    rendered = len(viewer.rendered)
    assert 1 <= rendered <= 2 * BASE_DPI + 10
    assert rendered < 15
    # первая страница готова
    assert viewer.page_labels[0].pixmap() is not None


def test_renders_more_on_render_all(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "all.pdf", pages=6))
    before = len(viewer.rendered)

    viewer.render_all()

    assert len(viewer.rendered) == 6
    assert len(viewer.rendered) >= before


def test_pages_are_stacked_vertically(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "stack.pdf", pages=4))

    offsets = viewer.page_offsets()
    assert len(offsets) == 4
    assert offsets[0] == MARGIN
    for i in range(1, len(offsets)):
        assert offsets[i] == offsets[i - 1] + viewer.page_sizes[i - 1][1] + PAGE_GAP


def test_page_at_scroll_maps_offset_to_page(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "mapping.pdf", pages=5))

    offsets = viewer.page_offsets()
    assert viewer.page_at_scroll(0) == 0
    assert viewer.page_at_scroll(offsets[1]) == 1
    assert viewer.page_at_scroll(offsets[2] + 10) == 2
    assert viewer.page_at_scroll(offsets[4] + 5000) == 4


def test_go_to_page_sets_page(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "goto.pdf", pages=4))

    viewer.go_to_page(2)
    assert viewer.current_page == 2
    assert viewer.status_label.text() == "Страница: 3 / 4"


def test_next_prev_page_clamped(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "two.pdf", pages=2))

    for _ in range(5):
        viewer.go_to_page(viewer.current_page + 1)
    assert viewer.current_page == 1
    assert viewer.status_label.text() == "Страница: 2 / 2"

    for _ in range(5):
        viewer.go_to_page(viewer.current_page - 1)
    assert viewer.current_page == 0
    assert viewer.status_label.text() == "Страница: 1 / 2"


def test_zoom_rebuilds_pages(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "zoom.pdf", pages=3))
    before = list(viewer.page_sizes)

    viewer.set_zoom(2.0)
    assert len(viewer.page_labels) == 3
    assert viewer.page_sizes[0][0] > before[0][0]
    assert viewer.page_labels[0].pixmap() is not None

    viewer.set_zoom(100.0)
    assert viewer.zoom <= 6.0
    viewer.set_zoom(0.001)
    assert viewer.zoom >= 0.2


def test_open_initial_file_selects_first_pdf(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    pdf_path = make_pdf(tmp_path / "init.pdf", pages=2)
    other = tmp_path / "ignored.txt"
    other.write_text("x")

    open_initial_file(viewer, ["app.exe", str(other), str(pdf_path)])

    assert viewer.doc is not None
    assert viewer.doc.page_count == 2
    assert os.path.basename(pdf_path) in viewer.windowTitle()