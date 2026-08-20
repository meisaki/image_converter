#!/usr/bin/env python3
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QMainWindow, QHBoxLayout, QFrame, 
                               QWidget, QVBoxLayout, QGridLayout, QPushButton,
                               QSlider, QLineEdit, QLabel, QButtonGroup, 
                               QFileDialog
                               )

class MainWindow(QMainWindow):
    def __init__(self):
        # parent class init
        super().__init__()

        self.selected_file = None
        self.target_ext = None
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
        left_frame.setStyleSheet("background-color: #AAAAAA;")
        right_frame.setStyleSheet("background-color: #AAAAAA;")


        # right side
        # add upload icon later
        select_layout = QHBoxLayout()
        select_button = QPushButton("Browse")
        select_button.clicked.connect(self.browse_was_clicked)

        select_layout.addWidget(select_button)
        right_frame.setLayout(select_layout)
        

        # create left side bar elements
        sidebar_layout = QVBoxLayout()

        formats_frame = QFrame()
        resize_frame = QFrame()
        quality_frame = QFrame()

        convert_button = QPushButton("Convert")
        convert_button.clicked.connect(self.conversion_begin)

        sidebar_layout.addWidget(formats_frame)
        sidebar_layout.addWidget(resize_frame)
        sidebar_layout.addWidget(quality_frame)
        sidebar_layout.addWidget(convert_button)

        # formats_frame.setStyleSheet("background-color: #FF0000;")
        # resize_frame.setStyleSheet("background-color: #00FF00;")
        # quality_frame.setStyleSheet("background-color: #0000FF;")

        left_frame.setLayout(sidebar_layout)


        #######
        # OUTPUTS SECTION    
        #######
        formats_header = QLabel("Output Format")
        formats_layout = QVBoxLayout()

        self.outputs_group = QButtonGroup()

        outputs_grid = QGridLayout()

        jpeg_button = QPushButton("jpeg")
        webp_button = QPushButton("webp")
        png_button = QPushButton("png")
        x_button = QPushButton("else")

        outputs_grid.addWidget(jpeg_button, 0, 0)
        outputs_grid.addWidget(webp_button, 1, 0)
        outputs_grid.addWidget(png_button, 0, 1)
        outputs_grid.addWidget(x_button, 1, 1)

        formats_layout.addWidget(formats_header)
        formats_layout.addLayout(outputs_grid)

        formats_frame.setLayout(formats_layout)

        # logic
        self.outputs_group.addButton(jpeg_button)
        self.outputs_group.addButton(webp_button)
        self.outputs_group.addButton(png_button)
        self.outputs_group.addButton(x_button)

        for button in [jpeg_button, webp_button, png_button, x_button]:
            button.setCheckable(True)

        self.outputs_group.buttonClicked.connect(self.format_was_toggled)


        #######
        # RESIZE SECTION    
        #######
        resize_header = QLabel("Resize")
        resize_layout = QVBoxLayout()

        size_layout = QHBoxLayout()
        self.px1 = QLineEdit()
        self.px2 = QLineEdit()
        connect_button = QPushButton("x")
        connect_button.setCheckable(True)
        connect_button.setChecked(True)
        connect_button.clicked.connect(self.size_was_toggled)

        size_layout.addWidget(self.px1)
        size_layout.addWidget(connect_button)
        size_layout.addWidget(self.px2)
        

        resize_layout.addWidget(resize_header)
        resize_layout.addLayout(size_layout)

        resize_frame.setLayout(resize_layout)


        #######
        # QUALITY SECTION    
        #######
        quality_header = QLabel("Quality")
        quality_layout = QVBoxLayout()

        quality_frame_layout = QHBoxLayout()
        self.quality_slider = QSlider(Qt.Horizontal)
        quality_frame_layout.addWidget(self.quality_slider)

        quality_layout.addWidget(quality_header)
        quality_layout.addLayout(quality_frame_layout)

        quality_frame.setLayout(quality_layout)

    def size_was_toggled(self, checked):
        print(checked)

    def format_was_toggled(self, button):
        self.target_ext = button.text()

    def browse_was_clicked(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", 
            "Images (*.png *.jpg *.jpeg *.webp *.jpe)"
        )

        if filepath:
            self.selected_file = filepath
            # print(self.selected_file)

    def conversion_begin(self):
        if ((self.selected_file == None) or (self.target_ext == None) ):
            return
        print(self.selected_file, self.target_ext)




        





def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()

if __name__=="__main__":
    main()


