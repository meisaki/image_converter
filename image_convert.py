#!/usr/bin/env python3

from PIL import Image
import sys
import os.path

EXT = ["JPG", "JPEG", "PNG", "WEBP", "JPE"]
KEYMAP = {format: format for format in EXT}
KEYMAP["JPG"] = KEYMAP["JPE"] = "JPEG"

"""
FUNCTIONS
"""
def error_check(argc ,name):
    #usage error
    if argc != 2:
        print("usage: ./image_convert.py <img file to convert>")
        exit(1)


    #existence error =) basically name error
    if os.path.isfile(name) is False:
        print("ensure the image file exists, or is in the same directory as the program")
        exit(1)


    #extension error
    ext = name.split(".")[1].upper()
    if ext not in EXT:
        print("ensure the file extension is in the convertable format")
        exit(1)


"""
START OF CODE HERE
"""
file_name = sys.argv[1]
count = len(sys.argv)

error_check(count, file_name)

ext_convert = ""
while ext_convert not in EXT:
    ext_convert = input("To what format would you like to convert the image to?\n").upper()

new_type = KEYMAP[ext_convert]

img = Image.open(file_name).convert("RGB")

img_name_short = file_name.split(".")[0]

new_name = img_name_short + "." + ext_convert

print(new_name, KEYMAP[ext_convert])

img.save(new_name, new_type)





