from PIL import Image, ImageDraw, ImageFont
import os
from io import BytesIO
from engine import CardType

# اینجا چک میکنیم ببینیم کتابخونه های فارسی ساز نصب هستن یا نه
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_PERSIAN = True
except:
    HAS_PERSIAN = False

class GameRenderer:
    def __init__(self):
        # ادرس پوشه عکس ها
        self.assets_dir = "assets"
        # سایز کارت ها رو اینجا فیکس کردم
        self.card_size = (120, 170)
        self.images = {}
        
        # لود کردن فونت وزیر
        fp = os.path.join(self.assets_dir, "vazir.ttf")
        
        if os.path.exists(fp):
            try:
                self.font = ImageFont.truetype(fp, 28)       # تیترها
                self.score_font = ImageFont.truetype(fp, 34) # امتیاز
                self.small_font = ImageFont.truetype(fp, 20) # متن های ریز
                self.token_font = ImageFont.truetype(fp, 18) # عدد توکن ها
            except:
                self._fallback()
        else:
            self._fallback()

        # لود کردن عکس ها توی کش
        self._load_images()

    def _fallback(self):
        try:
            self.font = ImageFont.truetype("arial.ttf", 28)
            self.score_font = ImageFont.truetype("arial.ttf", 34)
            self.small_font = ImageFont.truetype("arial.ttf", 20)
            self.token_font = ImageFont.truetype("arial.ttf", 18)
        except:
            d = ImageFont.load_default()
            self.font = d; self.score_font = d; self.small_font = d; self.token_font = d

    def _load_images(self):
        files = {
            CardType.DIAMOND: "diamond.png", CardType.GOLD: "gold.png",
            CardType.SILVER: "silver.png", CardType.CLOTH: "cloth.png",
            CardType.SPICE: "spice.png", CardType.LEATHER: "leather.png",
            CardType.CAMEL: "camel.png"
        }
        for c, f in files.items():
            p = os.path.join(self.assets_dir, f)
            if os.path.exists(p):
                self.images[c] = Image.open(p).convert("RGBA").resize(self.card_size)
            else:
                self.images[c] = Image.new('RGBA', self.card_size, (100,100,100))
        
        bgp = os.path.join(self.assets_dir, "background.jpg")
        self.bg_image = Image.open(bgp).convert("RGBA") if os.path.exists(bgp) else None

    def _fix(self, t):
        if not HAS_PERSIAN or isinstance(self.font, type(ImageFont.load_default())): return t
        try: return get_display(arabic_reshaper.reshape(t))
        except: return t

    def _draw_text_bg(self, draw, text, x, y, font, bg=(0,0,0,160), col="white", pad_x=10, pad_y=5):
        # تابع کمکی اصلاح شده با کنترل جداگانه افقی و عمودی
        ft = self._fix(text)
        try: 
            bbox = font.getbbox(ft)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
        except: return
        
        # رسم مستطیل گرد با پدینگ‌های جداگانه
        # pad_x برای چپ و راست، pad_y برای بالا و پایین
        draw.rounded_rectangle(
            (x - w//2 - pad_x, y - h//2 - pad_y, x + w//2 + pad_x, y + h//2 + pad_y), 
            radius=10, fill=bg
        )
        
        draw.text((x, y), ft, font=font, fill=col, anchor="mm", align="center")

    def draw_board(self, state):
        w, h = 800, 600
        
        if self.bg_image:
            canvas = self.bg_image.resize((w, h))
        else:
            canvas = Image.new("RGB", (w, h), (34,139,34))
        
        overlay = Image.new('RGBA', canvas.size, (0,0,0,0))
        draw = ImageDraw.Draw(overlay)

        # ==========================================
        # 1. رسم مارکت (وسط)
        # ==========================================
        mc = state["market"]
        total_width = len(mc) * 130
        sx = (w - total_width) // 2 + 30
        yp = 220 
        
        self._draw_text_bg(draw, "بازار کالا", w//2, yp - 90, self.font)
        
        for i, c in enumerate(mc):
            if c in self.images: 
                canvas.paste(self.images[c], (sx + i*130, yp - 50), self.images[c])

        # ==========================================
        # 2. بانک پول (سمت راست)
        # ==========================================
        tokens = state["tokens_count"]
        right_order = [CardType.DIAMOND, CardType.GOLD, CardType.SILVER, 
                       CardType.CLOTH, CardType.SPICE, CardType.LEATHER]
        
        token_colors = {
            CardType.DIAMOND: "#E0F7FA", CardType.GOLD: "#FFD700", CardType.SILVER: "#C0C0C0",
            CardType.CLOTH: "#800080", CardType.SPICE: "#B22222", CardType.LEATHER: "#8B4513"
        }
        
        tx_right = 775 
        ty = 160 
        
        self._draw_text_bg(draw, "بانک پول", tx_right - 25, ty - 40, self.small_font, bg=(0,0,0,120))

        for idx, t_type in enumerate(right_order):
            count = tokens.get(t_type, 0)
            y_pos = ty + (idx * 45)
            col = token_colors.get(t_type, "white")
            
            draw.ellipse((tx_right-18, y_pos-18, tx_right+18, y_pos+18), fill=col, outline="white", width=2)
            
            text_color = "white" if t_type in [CardType.CLOTH, CardType.SPICE, CardType.LEATHER] else "black"
            draw.text((tx_right, y_pos), str(count), fill=text_color, font=self.token_font, anchor="mm")

        # ==========================================
        # 3. بانک جوایز (سمت چپ)
        # ==========================================
        bonus_counts = state["bonus_counts"]
        tx_left = 25
        
        self._draw_text_bg(draw, "بانک جوایز", tx_left + 30, ty - 40, self.small_font, bg=(0,0,0,120))
        
        # جایزه 3 تایی
        y1 = ty
        draw.ellipse((tx_left-18, y1-18, tx_left+18, y1+18), fill="#FF8C00", outline="white", width=2)
        draw.text((tx_left, y1), str(bonus_counts.get(3, 0)), fill="white", font=self.token_font, anchor="mm")
        draw.text((tx_left+35, y1), "3x", fill="white", font=self.small_font, anchor="lm")

        # جایزه 4 تایی
        y2 = ty + 45
        draw.ellipse((tx_left-18, y2-18, tx_left+18, y2+18), fill="#1E90FF", outline="white", width=2)
        draw.text((tx_left, y2), str(bonus_counts.get(4, 0)), fill="white", font=self.token_font, anchor="mm")
        draw.text((tx_left+35, y2), "4x", fill="white", font=self.small_font, anchor="lm")

        # جایزه 5 تایی
        y3 = ty + 90
        draw.ellipse((tx_left-18, y3-18, tx_left+18, y3+18), fill="#C71585", outline="white", width=2)
        draw.text((tx_left, y3), str(bonus_counts.get(5, 0)), fill="white", font=self.token_font, anchor="mm")
        draw.text((tx_left+35, y3), "5x", fill="white", font=self.small_font, anchor="lm")

        
        #جایزه شتر
        y4 = ty + 135
        # دایره قهوه‌ای
        draw.ellipse((tx_left-18, y4-18, tx_left+18, y4+18), fill="#8B4513", outline="white", width=2)
        # عدد 1 داخل دایره (تعداد توکن)
        draw.text((tx_left, y4), "1", fill="white", font=self.token_font, anchor="mm")
        # امتیاز *5 کنار دایره
        draw.text((tx_left+35, y4), "*5", fill="white", font=self.small_font, anchor="lm")

        # جایزه مهاراجه
        y5 = ty + 180
        total_seals = 3
        taken_seals = state['seals']['p1'] + state['seals']['p2']
        remaining_seals = total_seals - taken_seals
        
        # رسم دایره طلایی
        draw.ellipse((tx_left-18, y5-18, tx_left+18, y5+18), fill="#FFD700", outline="white", width=2)
        # نوشتن عدد باقی‌مانده (مثلاً 3)
        draw.text((tx_left, y5), str(remaining_seals), fill="black", font=self.token_font, anchor="mm")
        draw.text((tx_left+35, y5), "Rnd", fill="white", font=self.small_font, anchor="lm")

        # ==========================================
        # 4. دست بازیکن (اصلاح شده)
        # ==========================================
        # تغییر مهم: Y رو آوردیم بالاتر (430) که روی شتر نیفته
        yh = 430
        center_x = w // 2
        
        msg = "کارت‌های شما مخفی است\nبرای مشاهده دکمه «کارت‌های من» را بزنید"
        
        self._draw_text_bg(draw, msg, center_x, yh, self.small_font, bg=(0,0,0,200), pad_x=-100, pad_y=15)

        # ==========================================
        # 5. گله شتر (پایین چپ)
        # ==========================================
        current_p_name = state["turn"]
        current_player = state[current_p_name]
        num_camels = current_player["camels"]
        
        cimg = self.images[CardType.CAMEL].resize((70, 100))
        hx, hy = 50, 460 
        canvas.paste(cimg, (hx, hy), cimg)
        
        draw.ellipse((hx+60, hy, hx+90, hy+30), fill="#D32F2F", outline="white", width=2)
        draw.text((hx+75, hy+15), str(num_camels), fill="white", font=self.small_font, anchor="mm")
        
        self._draw_text_bg(draw, "گله شما", hx+35, hy+110, self.small_font, bg=(0,0,0,180))

        # ==========================================
        # 6. امتیازات بالا
        # ==========================================
        p1s = state['p1']['score']
        p2s = state['p2']['score']
        seals = state['seals']
        
        t1 = f"بازیکن ۱: {p1s} " + ("🏆" * seals['p1'])
        t2 = f"بازیکن ۲: {p2s} " + ("🏆" * seals['p2'])
        
        self._draw_text_bg(draw, t1, 180, 40, self.score_font, bg=(255,140,0,200))
        self._draw_text_bg(draw, t2, 620, 40, self.score_font, bg=(30,144,255,200))
        self._draw_text_bg(draw, f"کارت مخزن: {state['deck_count']}", 400, 40, self.font, bg=(100,100,100,180))

        # خروجی نهایی
        out = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
        bio = BytesIO()
        out.save(bio, 'JPEG', quality=95)
        bio.seek(0)
        return bio