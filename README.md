# Text-Love

A desktop application that converts photos into typographic text portraits. It provides a native graphical interface to remove the background from an image, draw the subject using a recurring string of text, and frame the output as a Polaroid.

## Features

- **Dark Mode UI:** A clean, minimal GUI built with PyQt6.
- **Asynchronous Processing:** Image generation runs on a background thread to prevent the interface from freezing.
- **Custom Fonts:** Supports loading any local `.ttf` or `.otf` file.
- **Color Control:** Built-in pickers for both the background canvas and the Polaroid caption text.
- **Adjustable Parameters:** Sliders for text size and step density, allowing precise control over the output.
- **Export directly:** Save the generated result as a JPEG or PNG.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/text-love.git
   cd text-love
   ```

2. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install the Rembg Backend:**
   The application uses `rembg` for background removal, which requires a specific backend based on your system.

   For CPU-only processing:
   ```bash
   pip install "rembg[cpu]"
   ```
   For NVIDIA GPU acceleration:
   ```bash
   pip install "rembg[gpu]"
   ```

## Usage

Start the application by running:
```bash
python gui.py
```

1. Click "Browse Image..." to load a photo.
2. (Optional) Select a custom font file.
3. Enter your background message (the text that makes up the portrait) and your final caption.
4. Adjust the font size, step size, and colors.
5. Click "Generate Portrait" and wait for the process to complete.
6. Click "Save Artwork as..." to save the result.

## Technologies Used

- Python 3
- PyQt6
- Pillow (PIL)
- Rembg
