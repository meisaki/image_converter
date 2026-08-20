#!/usr/bin/env python3
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QMainWindow, QHBoxLayout, QFrame, 
                               QWidget, QVBoxLayout, QGridLayout, QPushButton,
                               QSlider, QLineEdit)

class MainWindow(QMainWindow):
    def __init__(self):
        # parent class init
        super().__init__()

        self.setWindowTitle("ImageConverter")

        self.setGeometry(0, 0, 0, 0)
        self.resize(800, 500)

        # create two separate panels
        left_frame = QFrame()
        right_frame = QFrame()

        main_layout = QHBoxLayout()

        main_layout.addWidget(left_frame)
        main_layout.addWidget(right_frame)

        # attach main layout to widget
        central = QWidget()
        central.setLayout(main_layout)
        self.setCentralWidget(central)

        # make left_frame fixed
        left_frame.setFixedWidth(300)

        # visualize the two panels
        left_frame.setStyleSheet("background-color: #FFFFFF;")
        right_frame.setStyleSheet("background-color: #FFFF00;")


        # right side
        # add upload icon later
        select_layout = QHBoxLayout()
        select_button = QPushButton("Browse")
        select_layout.addWidget(select_button)
        right_frame.setLayout(select_layout)
        

        # create left side bar elements
        sidebar_layout = QVBoxLayout()

        formats_frame = QFrame()
        resize_frame = QFrame()
        quality_frame = QFrame()

        sidebar_layout.addWidget(formats_frame)
        sidebar_layout.addWidget(resize_frame)
        sidebar_layout.addWidget(quality_frame)

        formats_frame.setStyleSheet("background-color: #FF0000;")
        resize_frame.setStyleSheet("background-color: #00FF00;")
        quality_frame.setStyleSheet("background-color: #0000FF;")

        left_frame.setLayout(sidebar_layout)


        # Outputs Selection
        outputs_grid = QGridLayout()

        jpeg_button = QPushButton("jpeg")
        webp_button = QPushButton("webp")
        png_button = QPushButton("png")
        x_button = QPushButton("else")

        outputs_grid.addWidget(jpeg_button, 0, 0)
        outputs_grid.addWidget(webp_button, 1, 0)
        outputs_grid.addWidget(png_button, 0, 1)
        outputs_grid.addWidget(x_button, 1, 1)

        formats_frame.setLayout(outputs_grid)


        # Resize section
        size_layout = QHBoxLayout()
        px1 = QLineEdit()
        px2 = QLineEdit()
        size_layout.addWidget(px1)
        size_layout.addWidget(px2)
        resize_frame.setLayout(size_layout)

        # Quality Section
        quality_frame_layout = QHBoxLayout()
        slider = QSlider(Qt.Horizontal)
        quality_frame_layout.addWidget(slider)
        quality_frame.setLayout(quality_frame_layout)




        





def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()

if __name__=="__main__":
    main()


