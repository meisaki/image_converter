#!/usr/bin/env python3
import sys
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (QApplication, QMainWindow, QHBoxLayout, QFrame, 
                               QWidget, QVBoxLayout, QGridLayout, QPushButton,
                               QSlider, QLineEdit, QLabel, QButtonGroup, 
                               QFileDialog
                               )
# TODO: GUI make it pretty according to mockup

class LockButton(QPushButton):
    def __init__(self, txt):
        super().__init__(txt)

class LeftSideFrame(QFrame):
    def __init__(self):
        super().__init__()

class SideFrame(QFrame):
    def __init__(self):
        super().__init__()


class TitleLabel(QLabel):
    def __init__(self, txt):
        super().__init__(txt)

class FormatButton(QPushButton):
    def __init__(self, txt):
        super().__init__(txt)

class MainWindow(QMainWindow):
    def __init__(self):
        # parent class init
        super().__init__()

        self.selected_file = None
        self.target_ext = None
        self.og_x = 0
        self.og_y = 0

        self.setWindowTitle("ImageConverter")

        self.setGeometry(0, 0, 0, 0)
        self.resize(800, 500)

        # create two separate panels
        left_frame = SideFrame()
        right_frame = SideFrame()

        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.addWidget(left_frame)
        main_layout.addWidget(right_frame)

        # attach main layout to widget
        central = QWidget()
        central.setLayout(main_layout)
        self.setCentralWidget(central)
        # make left_frame fixed
        left_frame.setFixedWidth(300)

        # right side
        # add upload icon later
        select_layout = QHBoxLayout()
        select_button = QPushButton("Browse")
        select_button.clicked.connect(self.browse_was_clicked)

        select_layout.addWidget(select_button)
        right_frame.setLayout(select_layout)
        

        # create left side bar elements
        sidebar_layout = QVBoxLayout()
        formats_frame = LeftSideFrame()
        resize_frame = LeftSideFrame()
        quality_frame = LeftSideFrame()
        self.convert_button = QPushButton("Convert")

        self.convert_button.clicked.connect(self.conversion_begin)
        self.convert_button.setEnabled(False)

        sidebar_layout.setSpacing(0)
        sidebar_layout.addWidget(formats_frame)
        sidebar_layout.addWidget(resize_frame)
        sidebar_layout.addWidget(quality_frame)
        sidebar_layout.addWidget(self.convert_button)

        left_frame.setLayout(sidebar_layout)


        #######
        # OUTPUTS SECTION    
        #######
        formats_header = TitleLabel("OUTPUT FORMAT")
        formats_layout = QVBoxLayout()

        self.outputs_group = QButtonGroup()

        outputs_grid = QGridLayout()
        outputs_grid.setSpacing(0)
        jpeg_button = FormatButton("JPEG")
        webp_button = FormatButton("WEBP")
        png_button = FormatButton("PNG")
        x_button = FormatButton("ELSE")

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

        # TODO: add validator so non-numerical inputs are accepted.

        resize_header = TitleLabel("RESIZE")
        resize_layout = QVBoxLayout()

        size_layout = QHBoxLayout()
        self.px_x = QLineEdit()
        self.px_y = QLineEdit()

        self.px_x.setValidator(QIntValidator())
        self.px_y.setValidator(QIntValidator())

        self.px_x.textChanged.connect(self.x_changed)
        self.px_y.textChanged.connect(self.y_changed)

        self.px_x.setEnabled(False)
        self.px_y.setEnabled(False)

        self.lock_button = LockButton("🔒")
        self.lock_button.setCheckable(True)
        self.lock_button.setChecked(True)
        self.lock_button.clicked.connect(self.lock_was_toggled)

        width_label = QLabel("Width:")
        height_label = QLabel("Height:")

        size_layout.addWidget(width_label)
        size_layout.addWidget(self.px_x)
        size_layout.addWidget(self.lock_button)
        size_layout.addWidget(height_label)
        size_layout.addWidget(self.px_y)
        

        resize_layout.addWidget(resize_header)
        resize_layout.addLayout(size_layout)

        resize_frame.setLayout(resize_layout)


        #######
        # QUALITY SECTION    
        #######

        # TODO: connect the bar to actual functinlaity:

        quality_header = TitleLabel("QUALITY")
        quality_layout = QVBoxLayout()

        quality_frame_layout = QHBoxLayout()
        self.quality_slider = QSlider(Qt.Horizontal)

        self.quality_slider.setMinimum(0)
        self.quality_slider.setMaximum(100)
        self.quality_slider.setValue(85)

        self.quality_val = QLabel(str(self.quality_slider.value()))

        self.quality_slider.valueChanged.connect(self.value_changed)

        quality_frame_layout.addWidget(self.quality_slider)
        quality_frame_layout.addWidget(self.quality_val)

        
        quality_layout.addWidget(quality_header)
        quality_layout.addLayout(quality_frame_layout)

        quality_frame.setLayout(quality_layout)



    def lock_was_toggled(self, checked):
        self.lock_button.setText("🔒" if checked else "🔓")
        print(checked)

    def format_was_toggled(self, button):
        self.target_ext = button.text()
        self.update_convert()

    def browse_was_clicked(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", 
            "Images (*.png *.jpg *.jpeg *.webp *.jpe)"
        )

        if filepath:
            self.selected_file = filepath

            img = Image.open(filepath)
            self.og_x, self.og_y = img.size

            self.px_x.setEnabled(True)
            self.px_y.setEnabled(True)

            self.px_x.setText(str(self.og_x))
            self.px_y.setText(str(self.og_y))

            # print(self.selected_file)
            self.update_convert()

    def conversion_begin(self):

        

        print(self.selected_file, self.target_ext)

    def value_changed(self, value):
        self.quality_val.setText(str(value))
        # print(value)

    def x_changed(self, text):
        if self.lock_button.isChecked() == False:
            return
        if text == "": 
            
            self.px_x.blockSignals(True)
            self.px_x.setText("0")
            self.px_x.blockSignals(False)
            self.px_y.blockSignals(True)
            self.px_y.setText("0")
            self.px_y.blockSignals(False)


            return
        

        new_y = round(int(text) * (self.og_y / self.og_x) )

        # temporarily block signal to stop endless changes
        self.px_y.blockSignals(True)
        self.px_y.setText(str(new_y))
        self.px_y.blockSignals(False)


    def y_changed(self, text):
        if self.lock_button.isChecked() == False:
            return
        if text == "": 
            
            self.px_y.blockSignals(True)
            self.px_y.setText("0")
            self.px_y.blockSignals(False)
            self.px_x.blockSignals(True)
            self.px_x.setText("0")
            self.px_x.blockSignals(False)

            return
        
        new_x = round(int(text) * (self.og_x / self.og_y) )

        # temporarily block signal to stop endless changes
        self.px_x.blockSignals(True)
        self.px_x.setText(str(new_x))
        self.px_x.blockSignals(False)
        
    def update_convert(self):
        ready = (self.selected_file is not None) and (self.target_ext is not None)
        self.convert_button.setEnabled(ready)




def main():


    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    with open("style.qss", "r") as f:
        _style = f.read()
        app.setStyleSheet(_style)


    app.exec()

if __name__=="__main__":
    main()


