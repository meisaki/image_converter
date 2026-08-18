#!/usr/bin/env python3
import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QFrame, QWidget

class MainWindow(QMainWindow):
    def __init__(self):
        # parent class init
        super().__init__()

        self.setWindowTitle("ImageConverter")

        # create two separate panels
        left = QFrame()
        right = QFrame()

        layout = QHBoxLayout()

        layout.addWidget(left)
        layout.addWidget(right)

        # attach layout to widget
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        # visualize the two panels
        left.setStyleSheet("background-color: #FFFFFF;")
        right.setStyleSheet("background-color: #FFFF00;")





def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()

if __name__=="__main__":
    main()


