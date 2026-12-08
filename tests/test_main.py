from PySide6.QtWidgets import QApplication

from main import CounterWindow


def test_counter_starts_at_zero(qtbot):
    window = CounterWindow()
    qtbot.addWidget(window)
    assert window.label.text() == "Нажатий: 0"
    assert window.button.text() == "Нажми меня"


def test_click_increments_counter(qtbot):
    window = CounterWindow()
    qtbot.addWidget(window)
    window.show()

    qtbot.mouseClick(window.button, __import__("PySide6.QtCore", fromlist=["Qt"]).Qt.LeftButton)
    assert window.count == 1
    assert window.label.text() == "Нажатий: 1"

    qtbot.mouseClick(window.button, __import__("PySide6.QtCore", fromlist=["Qt"]).Qt.LeftButton)
    assert window.count == 2
    assert window.label.text() == "Нажатий: 2"
