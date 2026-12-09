# image_converter

A simple program to convert image files between different formats.

## Supported Formats

The program supports 3 most common image formats

- JPEG (.jpg, .jpeg, .jpe)
- PNG (.png)
- WEBP (.webp)

## Install

**App (macOS):** download `ImageConverter.zip` from the [Releases](../../releases) page, unzip, and drag to Applications. If macOS blocks it, right-click → Open.

**From source:**

    pip install -r requirements.txt
    python main.py

Requires Python 3.9+.

## GUI Usage

1. Open the app.
2. Select the image file to convert.
3. Choose the output format.
4. Click Convert.

## CLI Usage

1. Run with the input image file in the same directory:

   ./image_convert.py input_image.ext

2. When prompted, type the target format (JPEG PNG WEBP)

## Future Implementation

1. More format support.
2. Batch Conversion support.
