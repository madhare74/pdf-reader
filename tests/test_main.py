import fitz

from main import PAGE_GAP, MARGIN, PdfViewer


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


def test_load_renders_all_pages_at_once(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "sample.pdf", pages=3))

    assert viewer.doc is not None
    assert viewer.doc.page_count == 3
    assert len(viewer.page_labels) == 3
    assert len(viewer.page_sizes) == 3
    for label in viewer.page_labels:
        assert label.pixmap() is not None
        assert not label.pixmap().isNull()


def test_pages_are_stacked_vertically(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "stack.pdf", pages=4))

    offsets = viewer.page_offsets()
    assert len(offsets) == 4
    assert offsets[0] == MARGIN
    for (prev_x, prev_y), (cur_x, cur_y) in zip(viewer.page_sizes, viewer.page_sizes[1:]):
        assert cur_x == prev_x
        assert cur_y == prev_y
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


def test_status_follows_scroll(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.show()
    viewer.load_pdf(make_pdf(tmp_path / "scroll.pdf", pages=5))

    viewer.go_to_page(0)
    assert viewer.status_label.text() == "Страница: 1 / 5"

    offsets = viewer.page_offsets()
    bar = viewer.scroll.verticalScrollBar()
    bar.setValue(offsets[2])
    viewer._update_status()
    assert viewer.status_label.text().endswith(f"/ 5")
    assert viewer.current_page >= 1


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


def test_zoom_rebuilds_all_pages(qtbot, tmp_path):
    viewer = PdfViewer()
    qtbot.addWidget(viewer)
    viewer.load_pdf(make_pdf(tmp_path / "zoom.pdf", pages=3))
    before = list(viewer.page_sizes)

    viewer.set_zoom(2.0)
    assert len(viewer.page_labels) == 3
    assert viewer.page_sizes[0][0] > before[0][0]

    viewer.set_zoom(100.0)
    assert viewer.zoom <= 6.0
    viewer.set_zoom(0.001)
    assert viewer.zoom >= 0.2
