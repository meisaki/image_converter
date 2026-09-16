#!/usr/bin/env python3
import sys
import os
from PIL import Image
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIntValidator, QPixmap
from PySide6.QtWidgets import (QApplication, QMainWindow, QHBoxLayout, QFrame, 
                               QWidget, QVBoxLayout, QGridLayout, QPushButton,
                               QSlider, QLineEdit, QLabel, QButtonGroup, 
                               QFileDialog, QMessageBox
                               )
VER = "v" + "0.4.7"

class TitleLabel(QLabel):
    def __init__(self, txt):
        super().__init__(txt)

class FormatButton(QPushButton):
    def __init__(self, txt):
        super().__init__(txt)
        self.setCheckable(txt != "ELSE")

class OutputFrame(QFrame):
    format_selected = Signal(str)

    def __init__(self):
        super().__init__()

        formats_layout = QVBoxLayout(self)
        formats_layout.setContentsMargins(0, 0, 0, 0)
        self.outputs_group = QButtonGroup()

        outputs_grid = QGridLayout()
        outputs_grid.setSpacing(0)

        buttons = { "JPEG": (0, 0), "WEBP": (1, 0), 
                   "PNG": (0, 1), "ELSE": (1, 1),}

        formats_layout.addWidget(TitleLabel("OUTPUT FORMAT"))
        formats_layout.addLayout(outputs_grid)

        for label, (row, col) in buttons.items():
            button = FormatButton(label)
            outputs_grid.addWidget(button, row, col)
            self.outputs_group.addButton(button)

        self.outputs_group.buttonClicked.connect(self.format_was_toggled)
    
    def format_was_toggled(self, button):
        self.format_selected.emit(button.text())

class ResizeFrame(QFrame):
    new_size = Signal(int, int)

    def __init__(self):
        super().__init__()
        self.og_x = 0
        self.og_y = 0

        self.px_x = QLineEdit()
        self.px_y = QLineEdit()
        self.px_x.setValidator(QIntValidator())
        self.px_y.setValidator(QIntValidator())
        self.px_x.textChanged.connect(self.x_changed)
        self.px_y.textChanged.connect(self.y_changed)

        # set it uneditable until image is chosen
        self.px_x.setEnabled(False)
        self.px_y.setEnabled(False)

        self.lock_button = QPushButton("🔒")
        self.lock_button.setObjectName("lockButton")
        self.lock_button.setCheckable(True)
        self.lock_button.setChecked(True)
        self.lock_button.clicked.connect(self.lock_was_toggled)

        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Width:"))
        size_layout.addWidget(self.px_x)
        size_layout.addWidget(self.lock_button)
        size_layout.addWidget(QLabel("Height:"))
        size_layout.addWidget(self.px_y)
        
        resize_layout = QVBoxLayout(self)
        resize_layout.setContentsMargins(0, 0, 0, 0)
        resize_layout.addWidget(TitleLabel("RESIZE"))
        resize_layout.addLayout(size_layout)


    def set_og(self, og_x, og_y):

        self.og_x = og_x
        self.og_y = og_y

        self.px_x.blockSignals(True)
        self.px_y.blockSignals(True)

        if og_x == 0:
            self.px_x.clear()
            self.px_y.clear()
            self.px_x.setEnabled(False)
            self.px_y.setEnabled(False)
        else:
            self.px_x.setEnabled(True)
            self.px_y.setEnabled(True)
            self.px_x.setText(str(self.og_x))
            self.px_y.setText(str(self.og_y))
            

        self.px_x.blockSignals(False)
        self.px_y.blockSignals(False)

        self.new_size.emit(self.og_x, self.og_y)
        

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

        else:
            new_y = round(int(text) * (self.og_y / self.og_x) )

            # temporarily block signal to stop endless changes
            self.px_y.blockSignals(True)
            self.px_y.setText(str(new_y))
            self.px_y.blockSignals(False)

        self.new_size.emit(int(self.px_x.text()), int(self.px_y.text()))
    
    def y_changed(self, text):
        if self.lock_button.isChecked() == False:
            return
        if text == "": 
            
            self.px_x.blockSignals(True)
            self.px_x.setText("0")
            self.px_x.blockSignals(False)
            self.px_y.blockSignals(True)
            self.px_y.setText("0")
            self.px_y.blockSignals(False)

        else:
            new_x = round(int(text) * (self.og_x / self.og_y) )

            # temporarily block signal to stop endless changes
            self.px_x.blockSignals(True)
            self.px_x.setText(str(new_x))
            self.px_x.blockSignals(False)

        self.new_size.emit(int(self.px_x.text()), int(self.px_y.text()))

    def lock_was_toggled(self, checked):
        self.lock_button.setText("🔒" if checked else "🔓")
        # print(checked)

class QualityFrame(QFrame):
    new_val = Signal(int)
    def __init__(self):
        super().__init__()
        quality_layout = QVBoxLayout(self)
        quality_layout.setContentsMargins(0, 0, 0, 0)

        quality_frame_layout = QHBoxLayout()

        self.quality_slider = QSlider(Qt.Horizontal)

        self.quality_slider.setMinimum(0)
        self.quality_slider.setMaximum(100)
        self.quality_slider.setValue(85)

        self.quality_val = QLabel(str(self.quality_slider.value()))
        self.quality_val.setObjectName("valueLabel")
        self.quality_val.setFixedWidth(
            self.quality_val.fontMetrics().horizontalAdvance("100") + 2)

        self.quality_slider.valueChanged.connect(self.value_changed)

        quality_frame_layout.addWidget(self.quality_slider)
        quality_frame_layout.addWidget(self.quality_val)

        
        quality_layout.addWidget(TitleLabel("QUALITY"))
        quality_layout.addLayout(quality_frame_layout)

    def value_changed(self, value):
        self.quality_val.setText(str(value))
        self.new_val.emit(value)


class TopBar(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(40)
        
        layout = QHBoxLayout(self)
        layout.addWidget(TitleLabel("ImageConverter"))
        layout.addStretch()
        layout.addWidget(QLabel(VER))

class LeftFrame(QFrame):
    convert_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setFixedWidth(300)
        # create left side bar elements
        self.formats_frame = OutputFrame()
        self.resize_frame = ResizeFrame()
        self.quality_frame = QualityFrame()
        self.convert_button = QPushButton("Convert")

        self.convert_button.setEnabled(False)
        self.convert_button.clicked.connect(self.convert_clicked.emit)

        sidebar_layout = QVBoxLayout(self)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        sidebar_layout.addWidget(self.formats_frame)
        sidebar_layout.addWidget(self.resize_frame)
        sidebar_layout.addWidget(self.quality_frame)
        sidebar_layout.addWidget(self.convert_button)
    
class RightFrame(QWidget):
    file_selected = Signal(str)

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.select_layout = QVBoxLayout(self)

        self.img_container = QWidget()
        self.img_container.hide()
        self.img_label = QLabel(self.img_container)

        self.remove_button = QPushButton("✕", self.img_container)
        self.remove_button.setObjectName("removeButton")
        self.remove_button.setFixedSize(24, 24)
        self.remove_button.clicked.connect(self.remove_img)


        # possibly do drag and drop
        self.select_button = QPushButton("Browse Images Here") 
        self.select_button.clicked.connect(self.browse_was_clicked)

        self.select_layout.addWidget(self.img_container, alignment=Qt.AlignmentFlag.AlignCenter)
        self.select_layout.addWidget(self.select_button, alignment=Qt.AlignmentFlag.AlignCenter)
    
    def browse_was_clicked(self):

        filepath, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", 
            "Images (*.png *.jpg *.jpeg *.webp *.jpe)"
        )
        if filepath:
            try:
                with Image.open(filepath) as im:
                    self.file_selected.emit(filepath)
                
                self.select_button.hide()
                pixmap = QPixmap(filepath).scaled(
                    300, 300,Qt.AspectRatioMode.KeepAspectRatio)
                self.img_label.setPixmap(pixmap)
                self.img_label.resize(pixmap.size())
                self.img_container.setFixedSize(pixmap.size())
                self.img_container.show()

                self.remove_button.move(pixmap.width() - 28, 4)
                self.remove_button.raise_()

            except Exception as e:
                QMessageBox.critical(self, "Invalid", 
                                     "The image could not be opened.\n\n" 
                                     + str(e))
    def remove_img(self):
        self.img_label.clear()
        self.img_container.hide()
        self.select_button.show()
        self.file_selected.emit("")
            

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.selected_file = ""
        self.target_ext = None
        self.target_x = None
        self.target_y = None
        self.val = 85

        self.setWindowTitle("ImageConverter")
        self.setGeometry(700, 0, 900, 500)

        # create top bar
        top_bar = TopBar()
        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)
        outer_layout.addWidget(top_bar)

        # create two separate panels
        self.left_frame = LeftFrame()
        self.right_frame = RightFrame()

        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.addWidget(self.left_frame)
        main_layout.addWidget(self.right_frame)

        outer_layout.addLayout(main_layout)

        # attach main layout to widget
        central = QWidget()
        central.setLayout(outer_layout)
        self.setCentralWidget(central)
        
        self.left_frame.formats_frame.format_selected.connect(self.format_was_toggled)
        self.left_frame.convert_clicked.connect(self.conversion_begin)
        self.right_frame.file_selected.connect(self.on_file_selected)
        self.left_frame.resize_frame.new_size.connect(self.new_size_defined)
        self.left_frame.quality_frame.new_val.connect(self.set_new_val)

    def set_new_val(self, val):
        self.val = val
        
    def format_was_toggled(self, ext):
        self.target_ext = ext
        self.update_convert()

    def on_file_selected(self, filepath):
            self.selected_file = filepath
            if self.selected_file == "":
                self.left_frame.resize_frame.set_og(0, 0)
            else:
                with Image.open(filepath) as img:
                    x, y = img.size
                self.left_frame.resize_frame.set_og(x, y)

            self.update_convert()

    def conversion_begin(self):
        with Image.open(self.selected_file) as im:
            if self.target_ext == ("JPEG"):
                im = im.convert("RGB")

            # file_name = self.selected_file.rsplit('/', 1)[1].rsplit('.', 1)[0]
            # os independent
            file_name = os.path.split(self.selected_file)[1]
            root = os.path.splitext(file_name)[0]

            im = im.resize((self.target_x, self.target_y), 
                           Image.Resampling.LANCZOS)

            kwarg = {}
            if self.target_ext in ["JPEG", "WebP"]:
                kwarg["quality"] = min(self.val, 95)
            elif self.target_ext == "PNG":
                 kwarg["compress_level"] = round(self.val / 100 * 9)

            im.save(root+'.'+self.target_ext, self.target_ext, **kwarg)
    
    def update_convert(self):
        ready = (self.selected_file != "") and (self.target_ext is not None)
        self.left_frame.convert_button.setEnabled(ready)

    def new_size_defined(self, new_x, new_y):
        self.target_x = new_x
        self.target_y = new_y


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


