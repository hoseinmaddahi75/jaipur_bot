import random
from enum import Enum

# این کلاس رو ساختم که نوع کارت ها رو توش تعریف کنم
# استفاده از Enum خیلی بهتر از اینه که همش استرینگ بنویسیم چون اگه غلط املایی داشته باشیم پایتون اررور میده
class CardType(Enum):
    DIAMOND = "diamond"  # الماس (گرون ترین جنس بازی)
    GOLD = "gold"        # طلا
    SILVER = "silver"    # نقره
    CLOTH = "cloth"      # پارچه
    SPICE = "spice"      # ادویه
    LEATHER = "leather"  # چرم (ارزون ترین)
    CAMEL = "camel"      # شتر (که نمیشه فروختش فقط واسه مبادله اس)

class JaipurEngine:
    def __init__(self):
        """
        کانستراکتور کلاس. اینجا چیزایی که کل مچ (Match) لازم داره رو میسازیم.
        """
        # اینجا تعداد مهرهای برتری (Seals) رو نگه میداریم
        # طبق قانون اصلی بازی، هرکی زودتر 2 تا راند رو ببره، برنده کل بازی میشه
        self.seals = {
            "p1": 0, 
            "p2": 0
        }
        
        # متغیر واسه اینکه بفهمیم کی کل بازی رو برده
        self.match_winner = None 
        
        # متغیر واسه اینکه بفهمیم کی این راند رو برده
        self.round_winner = None 
        
        # خب حالا اولین راند رو استارت میزنیم که بازی شروع شه
        self.start_new_round()

    def start_new_round(self):
        """
        این تابع زمین بازی رو برای یک راند جدید کاملا ریست میکنه
        ولی حواسمون هست که امتیازهای کلی (Seals) رو پاک نکنیم
        """
        
        # تعریف امتیاز توکن ها (از زیاد به کم چیده شدن توی لیست)
        # هر بار که یکی جنسی رو میفروشه، ما از اول این لیست (اینتیجر سمت چپ) بر میداریم
        self.tokens = {
            CardType.DIAMOND: [7, 7, 5, 5, 5],         # الماس خیلی با ارزشه
            CardType.GOLD: [6, 6, 5, 5, 5],            # طلا
            CardType.SILVER: [5, 5, 5, 5, 5],          # نقره
            CardType.CLOTH: [5, 3, 3, 2, 2, 1, 1],     # پارچه
            CardType.SPICE: [5, 3, 3, 2, 2, 1, 1],     # ادویه
            CardType.LEATHER: [4, 3, 2, 1, 1, 1, 1, 1, 1], # چرم
        }
        
        # توکن های جایزه برای فروش های تعداد بالا (Bonus Tokens)
        # پشت این توکن ها عدد نوشته شده و شانسیه، واسه همین باید شافل (بر) بزنیم
        self.bonus_tokens = {
            3: [1, 1, 2, 2, 3],       # اگه 3 تا بفروشی
            4: [4, 5, 6],             # اگه 4 تا بفروشی
            5: [8, 9, 10]             # اگه 5 تا یا بیشتر بفروشی (خیلی خفنه)
        }
        
        # مخلوط کردن توکن های جایزه با تابع رندوم
        for k in self.bonus_tokens:
            random.shuffle(self.bonus_tokens[k])

        # ساختن دسته کارت (Deck) و مارکت (Market) خالی
        self.deck = self._create_deck()
        self.market = []
        
        # اطلاعات بازیکن ها توی این راند (دست، تعداد شترها، امتیاز)
        # هر راند اینا باید صفر بشه چون بازی از نو شروع میشه
        # هند (Hand) لیست کارتاس، کملز (Camels) تعداد شترای توی گله اس
        self.players = {
            "p1": {"hand": [], "camels": 0, "score": 0},
            "p2": {"hand": [], "camels": 0, "score": 0}
        }
        
        # تعیین شروع کننده بازی:
        # لاجییکش اینه: بازنده راند قبلی باید شروع کنه.
        # اگه مجموع مهرها زوجه (0-0 اول بازی یا 1-1 مساوی) یعنی هنوز معلوم نیست کی ضعیفه -> بازیکن 1
        # اگه فرده (1-0) یعنی یکی باخته -> پس همون که باخته (نفر بعدی) شروع میکنه
        total_seals = sum(self.seals.values())
        if total_seals % 2 == 0:
            self.current_player = "p1"
        else:
            self.current_player = "p2"
            
        self.round_winner = None
        
        # حالا باید زمین رو بچینیم
        # اول مارکت رو پر میکنیم
        self._setup_market()
        # بعدش کارتای اولیه رو میدیم دست بازیکنا
        self._deal_initial_cards()

    def _create_deck(self):
        """
        این تابع دک اصلی کارت ها رو میسازه
        تعداد کارت ها دقیق و طبق قانون بازی جایپوره
        """
        cards = []
        
        # اضافه کردن کالاهای گرون قیمت
        # 6 تا الماس
        for _ in range(6):
            cards.append(CardType.DIAMOND)
        # 6 تا طلا
        for _ in range(6):
            cards.append(CardType.GOLD)
        # 6 تا نقره
        for _ in range(6):
            cards.append(CardType.SILVER)
            
        # اضافه کردن کالاهای ارزون قیمت
        # 8 تا پارچه
        for _ in range(8):
            cards.append(CardType.CLOTH)
        # 8 تا ادویه
        for _ in range(8):
            cards.append(CardType.SPICE)
        # 10 تا چرم
        for _ in range(10):
            cards.append(CardType.LEATHER)
            
        # شترها (کلا 11 تا شتر تو بازی هست)
        # 3 تا میره تو مارکت فیکس، پس 8 تا میمونه واسه توی دک
        for _ in range(8):
            cards.append(CardType.CAMEL)
        
        # حالا کارتها رو حسابی بر میزنیم که رندوم بشه
        random.shuffle(cards)
        return cards

    def _setup_market(self):
        """
        چیدن 5 کارت اول توی بازار (Market)
        """
        # قانون بازی: همیشه 3 تا شتر باید اول بازی وسط (توی مارکت) باشه
        # اینا رو دستی اضافه میکنیم، از دک نمیگیریم (چون تو دک نیستن)
        self.market = [CardType.CAMEL] * 3
        
        # 2 تا کارت دیگه هم رندوم از دک میذاریم کنارش که بشه 5 تا کارت
        for _ in range(2):
            if self.deck:
                card = self.deck.pop()
                self.market.append(card)

    def _deal_initial_cards(self):
        """
        پخش کردن 5 کارت به هر بازیکن برای شروع راند
        """
        # واسه هر بازیکن (p1 و p2)
        for pid in ["p1", "p2"]:
            for _ in range(5):
                if self.deck:
                    card = self.deck.pop()
                    
                    # نکته خیلی مهم که قبلا باگ داشت:
                    # اگه کارتی که برمیداریم شتر باشه، نباید بره تو دست (Hand)!
                    # باید بره تو قسمت گله (Herd) و جلوی بازیکن گذاشته بشه
                    if card == CardType.CAMEL:
                        self.players[pid]["camels"] += 1
                    else:
                        # اگه کالا بود میره تو دست
                        self.players[pid]["hand"].append(card)

    def switch_turn(self):
        """
        نوبت رو عوض میکنه و چک میکنه بازی تموم شده یا نه
        """
        if self.current_player == "p1":
            self.current_player = "p2"
        else:
            self.current_player = "p1"
            
        # بعد هر حرکت یه چک میکنیم ببینیم شرایط پایان بازی رخ داده؟
        self._check_round_over()

    def get_state(self):
        # آمار توکن‌های پول (سمت راست)
        tokens_count = {k: len(v) for k, v in self.tokens.items()}
        
        # آمار توکن‌های جایزه (سمت چپ) - جدید
        # بونس ۳تایی، ۴تایی، ۵تایی
        bonus_counts = {k: len(v) for k, v in self.bonus_tokens.items()}
        
        return {
            "market": self.market,
            "p1": self.players["p1"],
            "p2": self.players["p2"],
            "turn": self.current_player,
            "deck_count": len(self.deck),
            "seals": self.seals,
            "match_winner": self.match_winner,
            "round_winner": self.round_winner,
            "tokens_count": tokens_count,
            "bonus_counts": bonus_counts
        }
    
    def get_top_token_value(self, card_type):
        if card_type in self.tokens and self.tokens[card_type]:
            return self.tokens[card_type][0]
        return 0

    # ==========================================================
    #                 اکشن های اصلی بازی (Game Logic)
    # ==========================================================

    # --- اکشن 1: برداشتن همه شترها ---
    def take_camels(self):
        player = self.players[self.current_player]
        
        # اول باید ببینیم اصلا شتری تو مارکت هست یا نه
        camels_in_market = []
        for c in self.market:
            if c == CardType.CAMEL:
                camels_in_market.append(c)
        
        if not camels_in_market:
            return False, "❌ هیچ شتری توی بازار نیست که بردارید."

        count = len(camels_in_market)
        # اضافه کردن به گله بازیکن
        player["camels"] += count
        
        # حذف شترها از مارکت (فیلتر میکنیم هرچی غیر شتره بمونه)
        self.market = [c for c in self.market if c != CardType.CAMEL]
        
        # حالا باید جای خالی شترها رو با کارت از دک پر کنیم
        while len(self.market) < 5 and self.deck:
            new_card = self.deck.pop()
            self.market.append(new_card)
            
        self.switch_turn()
        return True, f"🐫 شما {count} تا شتر برداشتید."

    # --- اکشن 2: برداشتن یک کالا (تکی) ---
    def take_single_good(self, idx):
        player = self.players[self.current_player]
        
        # چک کردن اینکه ایندکس معتبر باشه
        if idx >= len(self.market):
            return False, "❌ کارت نامعتبره."
            
        card = self.market[idx]
        
        # قانون: نمیشه یه دونه شتر برداشت
        if card == CardType.CAMEL:
            return False, "❌ نمیتونید تک شتر بردارید (باید دکمه برداشتن همه شترها رو بزنید)."
        
        # قانون مهم: لیمیت دست 7 تاست
        # اینجا دقیق چک میکنیم
        current_count = len(player["hand"])
        print(f"DEBUG: Player has {current_count} cards. Trying to take one.") # این خط تو ترمینال چاپ میشه
        
        if current_count >= 7:
            return False, "⛔️ دست شما پر شده (۷ کارت)!\nنمی‌توانید کارت بردارید. باید «بفروشید» یا «مبادله» کنید."

        # عملیات برداشتن (فقط اگر شرط بالا رد شد به اینجا میرسه)
        player["hand"].append(card) # اضافه به دست
        self.market.pop(idx)        # حذف از مارکت
        
        # جایگزینی کارت از مخزن (Deck)
        if self.deck:
            self.market.insert(idx, self.deck.pop())
            
        self.switch_turn()
        
        # اسم فارسی کارت
        fa_names = {
            CardType.DIAMOND: "الماس", CardType.GOLD: "طلا", CardType.SILVER: "نقره",
            CardType.CLOTH: "پارچه", CardType.SPICE: "ادویه", CardType.LEATHER: "چرم"
        }
        card_name = fa_names.get(card, card.value)
        return True, f"📦 کارت {card_name} برداشته شد."

    # --- اکشن 3: فروش کالا (با قابلیت انتخاب تعداد) ---
    def sell_goods(self, type_str, count_to_sell):
        try:
            c_type = CardType(type_str)
        except ValueError:
            return False, "❌ نوع کارت اشتباهه."

        player = self.players[self.current_player]
        
        # شمارش موجودی
        available_cards = [c for c in player["hand"] if c == c_type]
        total_owned = len(available_cards)

        if total_owned == 0:
            return False, "❌ شما از این کارت ندارید."
            
        if count_to_sell > total_owned:
            return False, f"❌ شما انقدر کارت ندارید (کلا {total_owned} تا دارید)."
            
        # قانون کالاهای گران
        is_expensive = c_type in [CardType.DIAMOND, CardType.GOLD, CardType.SILVER]
        if is_expensive and count_to_sell < 2:
            return False, "❌ کالاهای گران (طلا، نقره، الماس) را باید حداقل ۲ تایی بفروشید."

        # حذف کارت‌ها از دست
        new_hand = []
        removed_counter = 0
        for card in player["hand"]:
            if card == c_type and removed_counter < count_to_sell:
                removed_counter += 1
            else:
                new_hand.append(card)
        player["hand"] = new_hand
        
        # محاسبه امتیاز
        earned_points = 0
        if c_type in self.tokens:
            token_stack = self.tokens[c_type]
            for _ in range(count_to_sell):
                if token_stack:
                    earned_points += token_stack.pop(0)
        
        # محاسبه بونس
        if count_to_sell >= 3:
            bonus_cat = 5 if count_to_sell >= 5 else (4 if count_to_sell == 4 else 3)
            if self.bonus_tokens[bonus_cat]:
                earned_points += self.bonus_tokens[bonus_cat].pop()
            
        player["score"] += earned_points
        self.switch_turn()
        
        fa_names = {
            CardType.DIAMOND: "الماس", CardType.GOLD: "طلا", CardType.SILVER: "نقره",
            CardType.CLOTH: "پارچه", CardType.SPICE: "ادویه", CardType.LEATHER: "چرم"
        }
        c_name = fa_names.get(c_type, c_type.value)
        return True, f"💰 فروش {count_to_sell} عدد {c_name}. (امتیاز: {earned_points})"

    # --- اکشن 4: مبادله (پیچیده ترین بخش لاجییک) ---
    def exchange_cards(self, h_idxs, c_count, m_idxs):
        """
        h_idxs: لیست ایندکس کارت هایی که از دست میدیم
        c_count: تعداد شتری که از گله میدیم
        m_idxs: لیست ایندکس کارت هایی که از مارکت برمی‌داریم
        """
        player = self.players[self.current_player]
        
        # ایندکس ها رو سورت میکنیم معکوس که موقع پاپ کردن (حذف کردن) ایندکس بقیه بهم نریزه
        h_idxs = sorted(list(h_idxs), reverse=True)
        m_idxs = sorted(list(m_idxs), reverse=True)
        
        # محاسبه تعداد کل کارتهایی که میدیم (دست + شتر) و میگیریم (مارکت)
        give_total = len(h_idxs) + c_count
        take_total = len(m_idxs)
        
        # --- ولیدیشن ها و قوانین ---
        
        # 1. تعداد باید برابر باشه
        if give_total != take_total:
            return False, f"❌ تعداد برابر نیست! (میدید: {give_total} | میگیرید: {take_total})"
        
        # 2. حداقل باید 2 تا کارت جابجا شه (نمیشه 1 به 1 مبادله کرد طبق قانون)
        if take_total < 2:
            return False, "❌ توی مبادله باید حداقل 2 تا کارت بردارید (قانون بازی)."
            
        # 3. چک کردن موجودی شتر
        if player["camels"] < c_count:
            return False, "❌ شتر کافی ندارید واسه این مبادله."
        
        # 4. چک میکنیم کسی شتر از مارکت برنداره (طبق قانون ممنوعه)
        for i in m_idxs:
            if i >= len(self.market): 
                return False, "خطای مارکت (ایندکس اشتباه)."
            if self.market[i] == CardType.CAMEL:
                return False, "❌ نمیشه شتر رو از مارکت مبادله کرد (شتر رو باید با دکمه برداشتن شتر بگیرید)."
        
        # 5. چک کردن کارتای دست
        for i in h_idxs:
            if i >= len(player["hand"]): 
                return False, "خطای دست (ایندکس اشتباه)."

        # --- اجرای عملیات جابجایی ---
        
        # الف) برداشتن کارت ها از مارکت (ذخیره موقت)
        cards_from_market = []
        for i in m_idxs:
            card = self.market.pop(i)
            cards_from_market.append(card)
            
        # ب) برداشتن کارت ها از دست بازیکن
        cards_from_hand = []
        for i in h_idxs:
            card = player["hand"].pop(i)
            cards_from_hand.append(card)
            
        # ج) کم کردن شتر از بازیکن و اضافه کردن کارت شتر به لیست پرداختی ها
        player["camels"] -= c_count
        # به تعداد شترهایی که دادیم، کارت شتر میسازیم میدیم به مارکت
        cards_from_hand.extend([CardType.CAMEL] * c_count)
        
        # د) آپدیت نهایی: کارتای مارکت میره تو دست، کارتای پرداختی میره تو مارکت
        player["hand"].extend(cards_from_market)
        self.market.extend(cards_from_hand)
        
        self.switch_turn()
        return True, f"🔄 مبادله انجام شد: {take_total} کارت جابجا شد."

    def _check_round_over(self):
        """
        این تابع چک میکنه ببینه راند تموم شده یا نه
        """
        is_over = False
        
        # شرط 1: کارت های دک تموم شده باشه
        if not self.deck:
            is_over = True
        else:
            # شرط 2: سه تا (یا بیشتر) از ستون های توکن کالا خالی شده باشه
            # میشماریم ببینیم چند تا لیست توکن خالی داریم
            empty_piles = 0
            for token_list in self.tokens.values():
                if len(token_list) == 0:
                    empty_piles += 1
            
            if empty_piles >= 3:
                is_over = True
        
        if is_over:
            self._end_round()

    def _end_round(self):
        """
        وقتی راند تموم میشه این تابع صدا زده میشه تا امتیاز شتر و برنده رو حساب کنه
        """
        p1 = self.players["p1"]
        p2 = self.players["p2"]
        
        # جایزه شتر (5 امتیاز) واسه کسی که گله بزرگتری داره
        if p1["camels"] > p2["camels"]: 
            p1["score"] += 5
        elif p2["camels"] > p1["camels"]: 
            p2["score"] += 5
        # اگه مساوی باشن کسی این 5 امتیاز رو نمیگیره
        
        # مشخص کردن برنده راند بر اساس امتیاز کل
        winner = None
        if p1["score"] > p2["score"]:
            winner = "p1"
        elif p2["score"] > p1["score"]:
            winner = "p2"
        else:
            # حالت تساوی (Draw)
            # توی قانون اصلی میگن کسی که توکن بونس بیشتری داره ولی اینجا واسه سادگی مساوی میزنیم
            winner = "draw" 
        
        self.round_winner = winner
        
        # اضافه کردن مهر برتری (Seal of Excellence)
        if winner != "draw":
            self.seals[winner] += 1
            
        # چک میکنیم ببینیم کسی 2 تا مهر گرفته یا نه (برنده کل بازی)
        if self.seals["p1"] >= 2:
            self.match_winner = "p1"
        elif self.seals["p2"] >= 2:
            self.match_winner = "p2"


    # ==========================================
    #           توابع مخصوص ارائه (Debug)
    # ==========================================

    def debug_set_deck_one(self):
        """
        این تابع کارت‌های دک را پاک می‌کند و فقط ۱ کارت باقی می‌گذارد
        تا بازی با برداشتن کارت بعدی تمام شود.
        """
        if self.deck:
            # فقط کارت آخر را نگه می‌داریم
            last_card = self.deck[-1]
            self.deck = [last_card]
        return "⚠️ حالت تست: تعداد کارت‌های مخزن به ۱ تغییر یافت."

    def debug_empty_tokens(self):
        """
        این تابع ۳ ستون از توکن‌ها را خالی می‌کند
        تا بازی به دلیل تمام شدن توکن‌ها تمام شود.
        """
        # خالی کردن ۳ ستون اول (الماس، طلا، نقره)
        self.tokens[CardType.DIAMOND] = []
        self.tokens[CardType.GOLD] = []
        self.tokens[CardType.SILVER] = []
        return "⚠️ حالت تست: ۳ ستون توکن (الماس، طلا، نقره) خالی شد."