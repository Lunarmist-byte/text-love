import io
from PIL import Image, ImageDraw, ImageFont
from rembg import remove

def generate_portrait(
    image_bytes: bytes,
    secret_message: str,
    final_caption: str,
    font_bytes: bytes = None,
    background_font_size: int = 10,
    step_size: int = 8,
    bg_color: str = "black",
    text_color: str = "#323232" # Final caption color
) -> bytes:
    """
    Generates a text portrait from an uploaded image bytes.
    Returns the resulting image as bytes (JPEG).
    """
    try:
        print("Loading Image")
        original_img = Image.open(io.BytesIO(image_bytes))
        if original_img.mode != 'RGBA':
            original_img = original_img.convert('RGBA')
            
        print("Removing Background")
        subject_img = remove(original_img).convert('RGBA')
        width, height = subject_img.size
        
        print("Generating Silhouette")
        text_potrait = Image.new("RGB", (width, height), color=bg_color)
        
        draw_potrait = ImageDraw.Draw(text_potrait)

        # Load font
        try:
            if font_bytes:
                background_font = ImageFont.truetype(io.BytesIO(font_bytes), background_font_size)
            else:
                background_font = ImageFont.truetype("arial.ttf", background_font_size)
        except Exception:
            background_font = ImageFont.load_default()
            
        char_index = 0
        message_length = len(secret_message) if secret_message else 1
        if not secret_message:
            secret_message = " "

        from PIL import ImageEnhance
        # Just a tiny bit of sharpness to keep text distinct, 
        # avoid high contrast so white shirts don't clip to pure background-matching white.
        enhancer_s = ImageEnhance.Sharpness(subject_img)
        crisp_subject = enhancer_s.enhance(1.2)

        for y in range(0, height, step_size):
            for x in range(0, width, step_size):
                r, g, b, a = crisp_subject.getpixel((x, y))
                if a > 50:
                    # Slightly darken very light colors to ensure text is visible on light backgrounds
                    if r > 240 and g > 240 and b > 240:
                        r, g, b = 220, 220, 220
                    current_char = secret_message[char_index]
                    draw_potrait.text((x, y), current_char, font=background_font, fill=(r, g, b))
                    char_index = (char_index + 1) % message_length
                    
        print("Adding polaroid frame")
        side_border = int(width * 0.10)
        top_border = side_border
        bottom_border = int(width * 0.30)
        frame_width = width + (side_border * 2)
        frame_height = height + top_border + bottom_border
        
        # Clean plain polaroid background
        polaroid_bg_color = "#fff0f3" 
        polaroid_img = Image.new("RGB", (frame_width, frame_height), color=polaroid_bg_color)

        polaroid_img.paste(text_potrait, (side_border, top_border))

        draw_caption = ImageDraw.Draw(polaroid_img)
        
        # Delicate inner border line
        draw_caption.rectangle(
            [side_border - 3, top_border - 3, side_border + width + 2, top_border + height + 2],
            outline="#fb7185", width=2
        )
        
        caption_font_size = max(20, int(width * 0.05))
        try:
            if font_bytes:
                caption_font = ImageFont.truetype(io.BytesIO(font_bytes), caption_font_size)
            else:
                caption_font = ImageFont.truetype("arial.ttf", caption_font_size)
        except Exception:
            caption_font = ImageFont.load_default()

        if final_caption:
            left, top, right, bottom = draw_caption.textbbox((0, 0), final_caption, font=caption_font)
            text_width = right - left
            text_height = bottom - top
            text_x = (frame_width - text_width) / 2
            text_y = height + top_border + ((bottom_border - text_height) / 2)
            
            # Simple hex to rgb
            tc = text_color.lstrip('#')
            try:
                fill_color = tuple(int(tc[i:i+2], 16) for i in (0, 2, 4))
            except:
                fill_color = (50, 50, 50)
                
            draw_caption.text((text_x, text_y), final_caption, font=caption_font, fill=fill_color)

        output_io = io.BytesIO()
        polaroid_img.save(output_io, format="PNG")
        return output_io.getvalue()
        
    except Exception as e:
        print(f"Error occurred: {e}")
        raise e
