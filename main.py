import os
from PIL import Image,ImageDraw,ImageFont
from rembg import remove
from rembg import new_session

session=new_session()
print("Session created:",session)

def create_silhouette_text_potrait(image_path,output_path,secret_message,final_caption):
    try:
        print("Removing Background")
        original_img=Image.open(image_path)
        subject_img=remove(original_img).convert('RGBA')
        width,height=subject_img.size
        print("Generating Silhouette")
        text_potrait=Image.new("RGB",(width,height),color="black")
        draw_potrait=ImageDraw.Draw(text_potrait)

        try:
            background_font=ImageFont.truetype("arial.tff",10)
            step_size=8
        except IOError:
            background_font=ImageFont.load_default()
            step_size=8
        char_index=0
        message_length=len(secret_message)
        for y in range(0,height,step_size):
            for x in range(0,width,step_size):
                r,g,b,a=subject_img.getpixel((x,y))
                if a>50:
                    current_char=secret_message[char_index]
                    draw_potrait.text((x,y),current_char,font=background_font,fill=(r,g,b))
                    char_index=(char_index+1)%message_length
        print("Adding polaroid frame")
        side_border=int(width*0.10)
        top_border=side_border
        bottom_border=int(width*0.30)
        frame_width=width+(side_border*2)
        frame_height=height+top_border+bottom_border
        
        polaroid_img=Image.new("RGB",(frame_width,frame_height),color="white")
        polaroid_img.paste(text_potrait,(side_border,top_border))

        draw_caption=ImageDraw.Draw(polaroid_img)
        try:
            caption_font=ImageFont.truetype("arial.tff",max(20,int(width*0.05)))
        except IOError:
            caption_font=ImageFont.load_default()

        left,top,right,bottom=draw_caption.textbbox((0,0),final_caption,font=caption_font)
        text_width=right-left
        text_height=bottom-top
        text_x=(frame_width-text_width)/2
        text_y=height+top_border+((bottom_border-text_height)/2)
        draw_caption.text((text_x,text_y),final_caption,font=caption_font,fill=(50,50,50))

        polaroid_img.save(output_path)
        print(f"Success! Saved at {output_path}")
    except Exception as e:
        print(f"error occured:{e}")
if __name__=="__main__":
    secret_background_words="I love you"
    main_caption="always us"

    create_silhouette_text_potrait(image_path="us.jpg",output_path="final_gift.jpg",secret_message=secret_background_words,final_caption=main_caption)