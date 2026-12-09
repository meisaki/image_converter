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

VER = "v" + "1.0.0"

def resource(p):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, p)

class TitleLabel(QLabel):
    """QLabel styled for title/heading"""
    def __init__(self, txt):
        super().__init__(txt)

class FormatButton(QPushButton):
    """button styled for output format selection
    
    todo: decide what to do with the "ELSE" button
    """
    def __init__(self, txt):
        super().__init__(txt)
        # disable the ELSE button to avoid unwanted behaviour for now
        self.setCheckable(txt != "ELSE")

class TopBar(QFrame):
    def __init__(self):
        """top bar panel for indicating program name and current version
        
        idea: add an icon to the left of the program name
        """
        super().__init__()
        self.setFixedHeight(40)
        
        layout = QHBoxLayout(self)
        layout.addWidget(TitleLabel("ImageConverter"))
        layout.addStretch()
        layout.addWidget(QLabel(VER))

class OutputFrame(QFrame):
    """a panel for output format selection 
    
    displays a grid of format buttons and
    sends a signal once user selects one of the button
    """
    format_selected = Signal(str)

    def __init__(self):
        super().__init__()

        formats_layout = QVBoxLayout(self)
        formats_layout.setContentsMargins(0, 0, 0, 0)

        # ensures only one button can be selected at a time
        self.outputs_group = QButtonGroup()

        outputs_grid = QGridLayout()
        outputs_grid.setSpacing(0)

        # grid postions and ext for each button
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
        """sends the format of button selected"""
        self.format_selected.emit(button.text())

class ResizeFrame(QFrame):
    """panel for image dimension selection

    user can type their desired dimension for the new image
    lock button keeps the aspect ratio of the original image while enabled.

    while aspect ratio is locked, each time new dimension is typed for x/y
    the corresponding x/y value will be set automatically.
    """
    new_size = Signal(int, int)

    def __init__(self):
        super().__init__()
        self.og_x = 0
        self.og_y = 0

        self.px_x = QLineEdit()
        self.px_y = QLineEdit()
        # allow only numerical input (0 - 9) 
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
        # lock the aspect ratio initially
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
        """stores the original dimesion of the image
        
        sneds a signal of the original dimension as the desired dimension of 
        the output. (until new size is selected)
        """
        self.og_x = og_x
        self.og_y = og_y

        # disable the lineedit from triggering while setting values to them.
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
        """calculates the Y-value of image at the original ratio for given X-val
        
        the new Y-value is set and written, then new dimension is sent as signal
        """
        if self.lock_button.isChecked() == False:
            # if aspect ratio is not locked, do nothing
            return
        if text == "": 
            # set 1 for both if values are deleted
            self.px_x.blockSignals(True)
            self.px_x.setText("1")
            self.px_x.blockSignals(False)
            self.px_y.blockSignals(True)
            self.px_y.setText("1")
            self.px_y.blockSignals(False)

        else:
            new_y = round(int(text) * (self.og_y / self.og_x) )

            # temporarily block signal to stop endless changes
            self.px_y.blockSignals(True)
            self.px_y.setText(str(new_y))
            self.px_y.blockSignals(False)

        self.new_size.emit(int(self.px_x.text()), int(self.px_y.text()))
    
    def y_changed(self, text):
        """calculates the X-value of image at the original ratio for given Y-val
        
        the new X-value is set and written, then new dimension is sent as signal
        """
        if self.lock_button.isChecked() == False:
            # if aspect ratio is not locked, do nothing
            return
        if text == "": 
            # set 1 for both if values are deleted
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
        """indicate the lock status by lock/unlock icon"""
        self.lock_button.setText("🔒" if checked else "🔓")

class QualityFrame(QFrame):
    """a panel for image quality selection
    
    user can use slider to choose between 0-100 for conversion img quality.
    slider value is indicated to its right.
    change in slider value is sent as signal
    """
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
        
        # object name set for styling
        self.quality_val = QLabel(str(self.quality_slider.value()))
        self.quality_val.setObjectName("valueLabel")
        # add 2 for offset
        self.quality_val.setFixedWidth(
            self.quality_val.fontMetrics().horizontalAdvance("100") + 2)

        self.quality_slider.valueChanged.connect(self.value_changed)

        quality_frame_layout.addWidget(self.quality_slider)
        quality_frame_layout.addWidget(self.quality_val)

        
        quality_layout.addWidget(TitleLabel("QUALITY"))
        quality_layout.addLayout(quality_frame_layout)

    def value_changed(self, value):
        """update the slider value label then send signal"""
        self.quality_val.setText(str(value))
        self.new_val.emit(value)

class LeftFrame(QFrame):
    """side bar that contains format/resize/quality control panel and convert
    button.

    sends signal once convert button is clicked.
    """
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
    """panel for selecting and previewing chosen image
    
    shows a "browse" button until image is chosen, then swaps it for preview
    of the image and an remove icon ("x") to its top right corner.

    sends signal once file is selected/removed

    idea: implement drag/drop functionality
    """
    file_selected = Signal(str)

    def __init__(self):
        super().__init__()
        # setting this attribute paints the widget according to qss
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.select_layout = QVBoxLayout(self)

        # container for image + remove button, both hidden initially
        self.img_container = QWidget()
        self.img_container.hide()
        self.img_label = QLabel(self.img_container)

        self.remove_button = QPushButton("✕", self.img_container)
        self.remove_button.setObjectName("removeButton")
        self.remove_button.setFixedSize(24, 24)
        self.remove_button.clicked.connect(self.remove_img)

        # "browse button"
        self.select_button = QPushButton("Browse Images Here") 
        self.select_button.clicked.connect(self.browse_was_clicked)

        self.select_layout.addWidget(self.img_container, alignment=Qt.AlignmentFlag.AlignCenter)
        self.select_layout.addWidget(self.select_button, alignment=Qt.AlignmentFlag.AlignCenter)
    
    def browse_was_clicked(self):
        """open a file dialog, then validates the image to show preview
        
        once image is verified, "browse button" is swapped with preview 
        + "remove" button.

        shows error dialog window if image cannot be opened.
        """

        # open file dialog and only make files matching these extensions 
        # available for selection
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", 
            "Images (*.png *.jpg *.jpeg *.webp *.jpe)"
        )
        if filepath:
            try:
                # validate the image
                with Image.open(filepath) as im:
                    self.file_selected.emit(filepath)
                
                self.select_button.hide()
                # keep aspect ratio for preview
                pixmap = QPixmap(filepath).scaled(
                    300, 300,Qt.AspectRatioMode.KeepAspectRatio)
                self.img_label.setPixmap(pixmap)
                self.img_label.resize(pixmap.size())
                self.img_container.setFixedSize(pixmap.size())
                self.img_container.show()

                # place the remove button to top right of the image,
                #  then raise the button over it
                self.remove_button.move(pixmap.width() - 28, 4)
                self.remove_button.raise_()

            except Exception as e:
                # throw error dialog if image cannot be opened
                QMessageBox.critical(self, "Invalid", 
                                     "The image could not be opened.\n\n" 
                                     + str(e))
    def remove_img(self):
        """clear the preview and swap the "browse" button back in
        
        send reset signal on file_selected
        """
        self.img_label.clear()
        self.img_container.hide()
        self.select_button.show()
        self.file_selected.emit("")
            
class MainWindow(QMainWindow):
    """Main Application Window
    
    Hosts the central widget and such
    """
    def __init__(self):
        super().__init__()

        self.selected_file = ""
        self.target_ext = None
        self.target_x = None
        self.target_y = None
        self.val = 85 #default quality value set at 85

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
        
        # catching signals
        self.left_frame.formats_frame.format_selected.connect(self.format_was_toggled)
        self.left_frame.convert_clicked.connect(self.conversion_begin)
        self.right_frame.file_selected.connect(self.on_file_selected)
        self.left_frame.resize_frame.new_size.connect(self.new_size_defined)
        self.left_frame.quality_frame.new_val.connect(self.set_new_val)

    def set_new_val(self, val):
        """keeps the quality value up to date for conversion"""
        self.val = val
        
    def format_was_toggled(self, ext):
        """updates the output format selected

        checks whether convert button should be enabled
        """
        self.target_ext = ext
        self.update_convert()

    def on_file_selected(self, filepath):
            """updates the file selection change
            
            sets the original dimension of the image for resizing,
            and checks whether the convert button should be enabled.
            """
            self.selected_file = filepath
            if self.selected_file == "":
                self.left_frame.resize_frame.set_og(0, 0)
            else:
                with Image.open(filepath) as img:
                    x, y = img.size
                self.left_frame.resize_frame.set_og(x, y)

            self.update_convert()

    def conversion_begin(self):
        """converts a selected image to chosen format/quality
        
        image is resized, then saved at desired quality level
        original-name + new-extension is used as the new name

        Bug: exception not caught when overwriting pre-existing img 
        """
        with Image.open(self.selected_file) as im:
            if self.target_ext == ("JPEG"):
                # no alpha in jpeg, so convert to rgb
                im = im.convert("RGB")

            # os independent way to get the root of the file name 
            file_name = os.path.split(self.selected_file)[1]
            root = os.path.splitext(file_name)[0]

            im = im.resize((self.target_x, self.target_y), 
                           Image.Resampling.LANCZOS)

            kwarg = {}
            if self.target_ext in ["JPEG", "WebP"]:
                kwarg["quality"] = min(self.val, 95)
            elif self.target_ext == "PNG":
                #  png uses compress level 0-9
                 kwarg["compress_level"] = round(self.val / 100 * 9)

            im.save(root+'.'+self.target_ext, self.target_ext, **kwarg)
    
    def update_convert(self):
        """checks if file AND extension has been selected

        button for conversion is then enabled accordingly
        """
        ready = (self.selected_file != "") and (self.target_ext is not None)
        self.left_frame.convert_button.setEnabled(ready)

    def new_size_defined(self, new_x, new_y):
        """updates the desired dimension"""
        self.target_x = new_x
        self.target_y = new_y


def main():

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    # loads the qss file for style
    with open(resource("style.qss"), "r") as f:
        app.setStyleSheet(f.read())


    app.exec()

if __name__=="__main__":
    main()


