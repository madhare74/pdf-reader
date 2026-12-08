import sys

from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class CounterWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("WinStarter")
        self.resize(420, 240)

        self.count = 0
        self.label = QLabel("Нажатий: 0")
        self.label.setObjectName("counterLabel")
        self.button = QPushButton("Нажми меня")
        self.button.setObjectName("clickButton")
        self.button.clicked.connect(self.increment)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def increment(self) -> None:
        self.count += 1
        self.label.setText(f"Нажатий: {self.count}")


def main() -> int:
    app = QApplication(sys.argv)
    window = CounterWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
