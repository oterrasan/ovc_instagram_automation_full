import os
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO

class OVCRenderer:
    def __init__(self, template_path, font_bold_path, font_extrabold_path):
        self.template = Image.open(template_path).convert("RGBA")
        self.size = (1080, 1350)
        self.font_tag = ImageFont.truetype(font_extrabold_path, 54)    
        self.font_title = ImageFont.truetype(font_extrabold_path, 40) 

    def render(self, image_url, title, tag_text=None):
        canvas = Image.new("RGBA", self.size, (255, 255, 255, 255))
        try:
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(image_url, headers=headers, timeout=15)
            bg_img = Image.open(BytesIO(response.content)).convert("RGBA")
        except:
            bg_img = Image.new("RGBA", self.size, (200, 200, 200, 255))
        
        bg_img = self._resize_fill(bg_img, self.size)
        canvas.paste(bg_img, (0, 0))
        
        template_processed = self.template.copy()
        datas = template_processed.getdata()
        newData = []
        for item in datas:
            if item[0] > 250 and item[1] > 250 and item[2] > 250:
                newData.append((255, 255, 255, 0))
            else:
                newData.append(item)
        template_processed.putdata(newData)
        canvas.paste(template_processed, (0, 0), template_processed)
        
        draw = ImageDraw.Draw(canvas)
        
        if tag_text:
            tag_text = tag_text.upper()
            padding_x, padding_y = 80, 40
            bbox = draw.textbbox((0, 0), tag_text, font=self.font_tag)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tag_w, tag_h = tw + padding_x, th + padding_y
            tag_x, tag_y = (self.size[0] - tag_w) // 2, 620
            draw.rectangle([tag_x, tag_y, tag_x + tag_w, tag_y + tag_h], fill=(255, 49, 49))
            draw.text((self.size[0]//2, tag_y + tag_h//2), tag_text, font=self.font_tag, fill="white", anchor="mm")
        
        # TÍTULO COM CORREÇÃO GRAMATICAL E GRID COMPACTA
        title_text = title.upper()
        lines = self._wrap_text(title_text, self.font_title, 850)
        
        slot_height = 70 
        num_lines = len(lines)
        
        block_padding_y = 35
        block_h = (num_lines * slot_height) + (block_padding_y * 2)
        block_w = 920
        block_x, block_y = (self.size[0] - block_w) // 2, 740
        
        draw.rectangle([block_x, block_y, block_x + block_w, block_y + block_h], fill="white")
        
        start_y = block_y + block_padding_y
        for i, line in enumerate(lines):
            slot_center_y = start_y + (i * slot_height) + (slot_height // 2)
            draw.text((self.size[0]//2, slot_center_y), line, font=self.font_title, fill="black", anchor="mm")

        return canvas.convert("RGB")

    def _resize_fill(self, img, target_size):
        img_ratio = img.width / img.height
        target_ratio = target_size[0] / target_size[1]
        if img_ratio > target_ratio:
            new_height = target_size[1]
            new_width = int(new_height * img_ratio)
        else:
            new_width = target_size[0]
            new_height = int(new_width / img_ratio)
        img = img.resize((new_width, new_height), Image.LANCZOS)
        left = (new_width - target_size[0]) / 2
        top = (new_height - target_size[1]) / 2
        return img.crop((left, top, left + target_size[0], top + target_size[1]))

    def _wrap_text(self, text, font, max_width):
        lines = []
        words = text.split()
        while words:
            line = ''
            while words:
                test_line = line + words[0] + ' '
                bbox = ImageDraw.Draw(Image.new('RGB', (0,0))).textbbox((0,0), test_line.strip(), font=font)
                if bbox[2] - bbox[0] <= max_width:
                    line = test_line
                    words.pop(0)
                else:
                    break
            if not line and words:
                lines.append(words.pop(0))
            else:
                lines.append(line.strip())
        return lines

if __name__ == "__main__":
    renderer = OVCRenderer("templates/template_a.png", "fonts/Montserrat-Bold.ttf", "fonts/Montserrat-ExtraBold.ttf")
    img_url = "https://bfsegqdgscudtdgwdyci.supabase.co/storage/v1/object/public/post-images/imagens/f0f3b41ad693.jpg"
    # Texto corrigido gramaticalmente conforme orientação do usuário
    corrected_title = "Entra em nova fase de regulamentação"
    result = renderer.render(img_url, corrected_title, tag_text="REFORMA TRIBUTÁRIA")
    result.save("preview_post_real_v6.jpg")
