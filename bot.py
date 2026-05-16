import logging
import os
import time
from collections import Counter # این کتابخونه واسه شمردن راحت آیتم های لیست استفاده میشه
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from engine import JaipurEngine, CardType
from renderer import GameRenderer

# تظیمات لاگینگ که اگه ربات کرش کرد بفهمیم چی شده
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# این دیکشنری کل بازی های فعال رو نگه میداره
# کلیدش آیدی چت هست (گروه) و مقدارش آبجکت بازی
games = {}

# واسه اینکه وقتی طرف داره مبادله میکنه یادمون بمونه چی تیک زده
exchange_sessions = {} 

# زمان انقضای بازی (20 دقیقه). اگه کسی کاری نکنه بازی بسته میشه که رم سرور پر نشه
TIMEOUT_SECONDS = 20 * 60 

# ============================================================================
#                       بخش های مربوط به شروع و دستورات
# ============================================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    وقتی دستور /start رو میزنن این تابع اجرا میشه
    بازی رو میسازه (ولی هنوز شروع نمیکنه) و دکمه عضویت میده
    """
    chat_id = update.effective_chat.id
    
    # اگه بازی نصفه مونده بود ریستش میکنیم
    games[chat_id] = {
        "engine": None,       # موتور بازی بعدا ساخته میشه
        "users": {},          # دیکشنری بازیکنا {id: role}
        "usernames": {},      # اسم بازیکنا واسه نمایش تو پیام
        "status": "waiting",  # وضعیت: منتظر پلیر
        "last_activity": time.time() # زمان آخرین فعالیت واسه تایم اوت
    }
    
    # اگه سشن مبادله ای از قبل مونده پاکش میکنیم
    if chat_id in exchange_sessions:
        del exchange_sessions[chat_id]
    
    # کیبورد شیشه ای عضویت
    kb = [[InlineKeyboardButton("✋ عضویت در بازی", callback_data="join_game")]]
    
    await context.bot.send_message(
        chat_id, 
        "🎲 **بازی فکری جایپور (Jaipur)**\n\nواسه شروع بازی 2 نفر باید دکمه زیر رو بزنن:", 
        reply_markup=InlineKeyboardMarkup(kb),
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    دستور /help برای راهنمایی و لینک آموزشی
    """
    text = (
        "🎥 **آموزش بازی جایپور**\n\n"
        "برای یادگیری قوانین و نحوه بازی، ویدئوی آموزشی زیر را مشاهده کنید:\n"
        "🔗 https://www.aparat.com/v/osxo367"
    )
    await update.message.reply_text(text)

# --- دستورات مخصوص ارائه (Debug / Cheat Codes) ---

async def set_deck1_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    دستور مخفی /set_deck1
    کارت های دک رو میکنه 1 دونه که بازی سریع تموم شه
    """
    chat_id = update.effective_chat.id
    # چک میکنیم بازی در جریان باشه
    if chat_id not in games or games[chat_id]["status"] != "playing":
        await update.message.reply_text("❌ بازی فعالی وجود ندارد.")
        return
    
    game = games[chat_id]["engine"]
    # صدا زدن تابع دیباگ از انجین
    msg = game.debug_set_deck_one()
    
    # ارسال آپدیت بازی با پیام جدید
    await send_game(update, context, game, msg)

async def empty_tokens_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    دستور مخفی /empty_tokens
    3 تا ستون توکن رو خالی میکنه که بازی تموم شه
    """
    chat_id = update.effective_chat.id
    if chat_id not in games or games[chat_id]["status"] != "playing":
        await update.message.reply_text("❌ بازی فعالی وجود ندارد.")
        return
    
    game = games[chat_id]["engine"]
    msg = game.debug_empty_tokens()
    
    await send_game(update, context, game, msg)

async def stop_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    هندل کردن دستور /stop
    واسه وقتی که یکی میخواد بازی رو خراب کنه یا تسلیم شه
    """
    chat_id = update.effective_chat.id
    user = update.effective_user
    
    # اول چک میکنیم بازی فعالی هست یا نه
    if chat_id not in games or games[chat_id]["status"] != "playing":
        await update.message.reply_text("بازی فعالی وجود نداره که بخوای استاپ کنی.")
        return
    
    gdata = games[chat_id]
    
    # چک میکنیم طرف اصلا توی بازی هست یا نه (تماشاچی نتونه بازی رو ببنده)
    if user.id not in gdata["users"]:
        await update.message.reply_text("شما بازیکن نیستی داداش.")
        return

    # لاجییک پیدا کردن برنده:
    # کسی که دستور رو زده بازنده اس، اون یکی برنده
    leaver_role = gdata["users"][user.id]
    
    if leaver_role == "p1":
        winner_role = "p2"
    else:
        winner_role = "p1"
        
    winner_name = gdata["usernames"].get(winner_role, "حریف")
    leaver_name = gdata["usernames"][leaver_role]

    await update.message.reply_text(f"⛔️ بازیکن {leaver_name} بازی رو ول کرد.\n🏆 برنده بازی: {winner_name}")
    
    # پاک کردن بازی از مموری
    del games[chat_id]
    if chat_id in exchange_sessions:
        del exchange_sessions[chat_id]

async def handle_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    وقتی دکمه عضویت رو میزنن میاد اینجا
    """
    query = update.callback_query
    chat_id = query.message.chat_id
    user = query.from_user
    
    # نکته حیاتی: اگه بازی به هر دلیلی پاک شده بود (مثلا بعد از end_game)
    # دوباره میسازیمش تا دکمه عضویت کار کنه
    if chat_id not in games:
        games[chat_id] = {
            "engine": None,
            "users": {},
            "usernames": {},
            "status": "waiting",
            "last_activity": time.time()
        }
        # پاک کردن سشن های قدیمی اگه مونده باشه
        if chat_id in exchange_sessions:
            del exchange_sessions[chat_id]

    gdata = games[chat_id]
    
    # آپدیت زمان فعالیت
    gdata["last_activity"] = time.time()

    if gdata["status"] == "playing":
        await query.answer("ظرفیت تکمیله، بازی شروع شده.", show_alert=True)
        return
        
    if user.id in gdata["users"]:
        await query.answer("شما قبلا عضو شدی.", show_alert=True)
        return

    # تعیین نقش (اولی p1 دومی p2)
    if len(gdata["users"]) == 0:
        role = "p1"
    else:
        role = "p2"
        
    gdata["users"][user.id] = role
    gdata["usernames"][role] = user.first_name
    
    await query.answer(f"شما شدی بازیکن {role}")
    
    # آپدیت متن پیام که معلوم شه کی اومده
    msg = "لیست بازیکنان:\n👤 " + gdata['usernames'].get('p1', '...') + " (P1)"
    if 'p2' in gdata['usernames']:
        msg += "\n👤 " + gdata['usernames']['p2'] + " (P2)"
        
    # اگه 2 نفر پر شد، بازی استارت میخوره
    if len(gdata["users"]) == 2:
        gdata["status"] = "playing"
        # ساختن موتور بازی
        gdata["engine"] = JaipurEngine()
        
        # پاک کردن پیام عضویت که شلوغ نشه
        try:
            await query.message.delete()
        except:
            pass
            
        await send_game(update, context, gdata["engine"], "بازی شروع شد! نوبت بازیکن ۱")
    else:
        # هنوز منتظر نفر دومیم
        kb = [[InlineKeyboardButton("✋ عضویت در بازی", callback_data="join_game")]]
        await query.edit_message_text(msg + "\n\nمنتظر نفر دوم...", reply_markup=InlineKeyboardMarkup(kb))

# ============================================================================
#                       بخش ساختن کیبوردها (UI)
# ============================================================================

def get_kb(state, game_engine=None):
    """
    ساختن کیبورد اصلی بازی.
    نکته: game_engine رو پاس میدیم که بتونیم قیمت لحظه ای کالا رو بخونیم
    """
    # 1. اول چک میکنیم برنده نهایی مشخص شده یا نه (پایان کل بازی)
    # اگه مشخص شده بود دکمه اتمام بازی رو نشون میدیم
    if state["match_winner"]:
        return InlineKeyboardMarkup([[InlineKeyboardButton("🏁 اتمام بازی (شروع مجدد)", callback_data="end_game")]])

    # 2. بعد چک میکنیم فقط راند تموم شده یا نه
    if state["round_winner"]:
        return InlineKeyboardMarkup([[InlineKeyboardButton("➡️ راند بعدی", callback_data="next_round")]])
        
    kb = []
    
    # --- ردیف اول: مارکت ---
    r1 = []
    for i, c in enumerate(state["market"]):
        if c != CardType.CAMEL:
            txt = f"{i+1}"
            cb = f"take_{i}"
        else:
            txt = "🐫"
            # تغییر ۱: به جای ignore، یه کد خاص میدیم که بتونیم پیغام خطا بدیم
            cb = "warn_camel_take" 
        r1.append(InlineKeyboardButton(txt, callback_data=cb))
    kb.append(r1)

    # --- ردیف دوم: عملیات ---
    r2 = []
    if any(c == CardType.CAMEL for c in state["market"]):
        r2.append(InlineKeyboardButton("🐫 شترها", callback_data="take_camels"))
        
    # دکمه چشم برای دیدن دست (چون کارتها مخفیه)
    r2.append(InlineKeyboardButton("👁 کارت‌های من", callback_data="view_hand"))
    kb.append(r2)
    
    # دکمه مبادله
    kb.append([InlineKeyboardButton("🔄 مبادله", callback_data="start_exchange")])
    
    # --- دکمه های فروش (همراه با قیمت روز) ---
    # یه تابع کوچولو واسه ساختن متن دکمه
    def btn_txt(ctype, icon):
        price = 0
        if game_engine:
            # قیمت رو از انجین میگیریم
            price = game_engine.get_top_token_value(ctype)
        return f"فروش {icon} ({price})" # مثلا: فروش الماس (7)

    # دکمه ها رو وصل میکنیم به sell_req (درخواست فروش) که بره تو منوی انتخاب تعداد
    kb.append([
        InlineKeyboardButton(btn_txt(CardType.DIAMOND, "💎"), callback_data="sell_req_diamond"),
        InlineKeyboardButton(btn_txt(CardType.GOLD, "🥇"), callback_data="sell_req_gold"),
        InlineKeyboardButton(btn_txt(CardType.SILVER, "🥈"), callback_data="sell_req_silver")
    ])
    kb.append([
        InlineKeyboardButton(btn_txt(CardType.CLOTH, "🧶"), callback_data="sell_req_cloth"),
        InlineKeyboardButton(btn_txt(CardType.SPICE, "🌶"), callback_data="sell_req_spice"),
        InlineKeyboardButton(btn_txt(CardType.LEATHER, "🐂"), callback_data="sell_req_leather")
    ])
    
    return InlineKeyboardMarkup(kb)

def get_ex_kb(state, session):
    """
    کیبورد مخصوص حالت مبادله (Exchange)
    """
    emojis = {"diamond":"💎", "gold":"🥇", "silver":"🥈", "cloth":"🧶", "spice":"🌶", "leather":"🐂", "camel":"🐫"}
    kb = []
    
    # ردیف مارکت
    r1 = []
    for i, c in enumerate(state["market"]):
        if c == CardType.CAMEL:
            # تغییر ۲: در حالت مبادله هم برای شتر کد خطا میذاریم
            r1.append(InlineKeyboardButton("🐫", callback_data="warn_camel_exchange"))
        else:
            # تیک زدن کارتای انتخاب شده
            txt = f"{i+1} ✅" if i in session["take_market"] else f"{i+1}"
            r1.append(InlineKeyboardButton(txt, callback_data=f"ex_m_{i}"))
    kb.append(r1)
    
    # ردیف دست
    r2 = []
    ph = state[state["turn"]]["hand"]
    for i, c in enumerate(ph):
        ic = emojis.get(c.value, "?")
        txt = f"{ic} ✅" if i in session["give_hand"] else f"{ic}"
        r2.append(InlineKeyboardButton(txt, callback_data=f"ex_h_{i}"))
    
    # اگه کارت زیاد بود میشکنیم تو دو خط
    if len(r2) > 4:
        kb.append(r2[:4])
        kb.append(r2[4:])
    else:
        kb.append(r2)

    # انتخاب شتر
    curr = state[state["turn"]]["camels"]
    if curr > 0:
        count = session['give_camels']
        kb.append([InlineKeyboardButton(f"شتر پرداختی: {count}", callback_data="ex_toggle_camel")])
    
    # تایید نهایی
    give = len(session["give_hand"]) + session["give_camels"]
    take = len(session["take_market"])
    # شرط: تعداد برابر باشه و حداقل 2 تا
    can_confirm = (give == take) and (take >= 2)
    
    if can_confirm:
        stat = "✅ تایید نهایی"
        cb = "ex_confirm"
    else:
        stat = f"بده: {give} | بگیر: {take}"
        cb = "ignore"
        
    kb.append([InlineKeyboardButton(stat, callback_data=cb)])
    kb.append([InlineKeyboardButton("🔙 انصراف", callback_data="ex_cancel")])
    
    return InlineKeyboardMarkup(kb)

async def send_game(update, context, game, caption, custom_kb=None):
    """
    این تابع عکس جدید میسازه و میفرسته
    """
    chat_id = update.effective_chat.id
    gdata = games[chat_id]
    state = game.get_state()
    
    # اسم کسی که نوبتشه
    p1n = gdata["usernames"]["p1"]
    p2n = gdata["usernames"]["p2"]
    tn = p1n if state["turn"] == "p1" else p2n
    
    info = f"{caption}\n\n👉 نوبت: {tn}"
    
    # چک کردن پایان راند و بازی
    if state["round_winner"]:
        w = p1n if state["round_winner"] == "p1" else p2n
        if state["round_winner"] == "draw": w = "مساوی"
        info = f"🎉 راند تمام شد!\nبرنده راند: {w}\n\nبرای شروع راند بعدی دکمه زیر را بزنید 👇"
        
        if state["match_winner"]:
            mw = p1n if state["match_winner"] == "p1" else p2n
            info = f"🏆🏆🏆 بازی تمام شد! 🏆🏆🏆\n\n🎉 برنده نهایی: {mw}"

    ren = GameRenderer()
    bio = ren.draw_board(state)
    
    if custom_kb:
        mk = custom_kb
    else:
        # اینجا game رو هم میفرستیم که قیمت ها رو بخونه
        mk = get_ex_kb(state, exchange_sessions[chat_id]) if chat_id in exchange_sessions else get_kb(state, game)
        
    await context.bot.send_photo(chat_id, bio, caption=info, reply_markup=mk)

# ============================================================================
#                       هندلر اصلی (Main Logic Hub)
# ============================================================================

async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    chat_id = query.message.chat_id
    uid = query.from_user.id
    data = query.data

    if data == "join_game":
        await handle_join(update, context)
        return

    # --- دکمه اتمام بازی (جدید) ---
    if data == "end_game":
        # پاک کردن دیتای بازی
        if chat_id in games: del games[chat_id]
        if chat_id in exchange_sessions: del exchange_sessions[chat_id]
        
        await query.message.delete()
        
        # ارسال پیام شروع مجدد
        kb = [[InlineKeyboardButton("✋ عضویت در بازی", callback_data="join_game")]]
        await context.bot.send_message(
            chat_id, 
            "🏆 بازی تمام شد.\nبرای شروع یک بازی جدید، دکمه زیر را بزنید:", 
            reply_markup=InlineKeyboardMarkup(kb)
        )
        return

    # --- 1. چک کردن تایم اوت ---
    if chat_id in games:
        gdata = games[chat_id]
        if time.time() - gdata["last_activity"] > TIMEOUT_SECONDS:
            del games[chat_id]
            if chat_id in exchange_sessions: del exchange_sessions[chat_id]
            await query.answer("⏳ بازی تایم اوت شد.", show_alert=True)
            return
        gdata["last_activity"] = time.time()

    # --- 2. ولیدیشن اولیه ---
    if chat_id not in games or games[chat_id]["status"] != "playing":
        await query.answer("بازی فعالی نیست.", show_alert=True)
        return

    gdata = games[chat_id]
    game = gdata["engine"]

    if uid not in gdata["users"]:
        await query.answer("شما بازیکن نیستی!", show_alert=True)
        return
    
    role = gdata["users"][uid]
    
    # --- تغییر ۳: هندل کردن پیام های خطای شتر ---
    # این دو تا شرط جدید اضافه شدن:
    
    if data == "warn_camel_take":
        await query.answer("برداشتن شتر به صورت تکی مقدور نیست، دکمه شتر ها را لمس کنید تا کل شتر ها را بردارید", show_alert=True)
        return

    if data == "warn_camel_exchange":
        txt = "شتر در حالت مبادله از بازار قابل برداشتن نیست\nفقط میتوانید اگر در گله خود شتر دارید، شتر پرداخت کنید و در ازایش کالا بردارید"
        await query.answer(txt, show_alert=True)
        return
    
    # ---------------------------------------------

    # --- 3. دکمه مشاهده دست ---
    if data == "view_hand":
        pdata = game.players[role]
        hand = pdata["hand"]
        camels = pdata["camels"]
        
        info_map = {
            CardType.DIAMOND: ("الماس","💎"), CardType.GOLD: ("طلا","🥇"), 
            CardType.SILVER: ("نقره","🥈"), CardType.CLOTH: ("پارچه","🧶"), 
            CardType.SPICE: ("ادویه","🌶"), CardType.LEATHER: ("چرم","🐂"), 
            CardType.CAMEL: ("شتر","🐫")
        }
        
        counts = Counter(hand)
        lines = ["🎴 **کارت‌های شما:**"]
        
        if not hand and camels == 0:
            lines.append("دست شما خالیه.")
        else:
            for ctype, count in counts.items():
                nm, ic = info_map.get(ctype, (ctype.value, "?"))
                lines.append(f"{ic} **{nm}**: {count} تا")
            if camels > 0:
                lines.append(f"🐫 **شتر**: {camels} تا")
            lines.append(f"\n📦 جمع: {len(hand)}/7")
            
        await query.answer("\n".join(lines), show_alert=True)
        return

    # --- 4. چک کردن نوبت ---
    is_turn = (role == game.current_player)
    # استثنا: دکمه های کنسل و انتخاب منو رو میشه خارج نوبت زد (ولی تاثیر گیم پلی نداره)
    # توجه: sell_req (درخواست فروش) رو حذف کردیم که اگه خارج نوبت زد ارور بده
    can_act = data == "ex_cancel" or data.startswith("sell_cancel") or data.startswith("do_sell_")
    
    if not is_turn and not game.round_winner and not can_act:
        await query.answer("⛔️ نوبت حریفه.", show_alert=True)
        return

    # نکته مهم: خط زیر رو حذف کردیم تا پیام های خطا (مثل پر بودن دست) نشون داده بشن
    # await query.answer() 

    # --- 5. راند بعدی ---
    if data == "next_round":
        if game.match_winner: return
        game.start_new_round()
        await query.message.delete()
        await send_game(update, context, game, "راند جدید شروع شد!")
        return

    # --- 6. درخواست فروش (منوی انتخاب تعداد) ---
    if data.startswith("sell_req_"):
        ctype_str = data.split("_")[2]
        try: ctype = CardType(ctype_str)
        except: return
        
        player = game.players[role]
        count = sum(1 for c in player["hand"] if c == ctype)
        
        if count == 0:
            await query.answer("❌ از این کارت نداری.", show_alert=True)
            return
            
        min_sell = 1
        if ctype in [CardType.DIAMOND, CardType.GOLD, CardType.SILVER]:
            min_sell = 2
        
        if count < min_sell:
            await query.answer(f"❌ کالای گرون رو حداقل باید {min_sell} تا بفروشی.", show_alert=True)
            return

        # ساختن دکمه های انتخاب (1 تا count)
        kb_rows = []
        row = []
        for i in range(min_sell, count + 1):
            row.append(InlineKeyboardButton(f"فروش {i} تا", callback_data=f"do_sell_{ctype_str}_{i}"))
        kb_rows.append(row)
        kb_rows.append([InlineKeyboardButton("🔙 انصراف", callback_data="sell_cancel")])
        
        # ادیت کردن کیبورد (عکس عوض نمیشه)
        await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(kb_rows))
        return

    # --- 7. انجام نهایی فروش ---
    if data.startswith("do_sell_"):
        parts = data.split("_")
        ctype_str = parts[2]
        count = int(parts[3])
        
        ok, msg = game.sell_goods(ctype_str, count)
        if ok:
            await query.message.delete()
            await send_game(update, context, game, msg)
        else:
            await query.answer(msg, show_alert=True)
        return

    # --- 8. انصراف از منوی فروش ---
    if data == "sell_cancel":
        state = game.get_state()
        # برمیگردیم به کیبورد اصلی (یا کیبورد اکسچنج اگه وسطش بودیم که بعیده)
        kb = get_ex_kb(state, exchange_sessions[chat_id]) if chat_id in exchange_sessions else get_kb(state, game)
        await query.edit_message_reply_markup(reply_markup=kb)
        return

    # --- 9. لاجییک مبادله (Exchange) ---
    if chat_id in exchange_sessions:
        sess = exchange_sessions[chat_id]
        if data == "ex_cancel":
            del exchange_sessions[chat_id]
            await query.message.delete()
            await send_game(update, context, game, "لغو شد.")
            return
        elif data.startswith("ex_m_"):
            i = int(data.split("_")[2])
            if i in sess["take_market"]: sess["take_market"].remove(i)
            else: sess["take_market"].add(i)
        elif data.startswith("ex_h_"):
            i = int(data.split("_")[2])
            if i in sess["give_hand"]: sess["give_hand"].remove(i)
            else: sess["give_hand"].add(i)
        elif data == "ex_toggle_camel":
            cur = game.players[game.current_player]["camels"]
            sess["give_camels"] = (sess["give_camels"] + 1) if sess["give_camels"] < cur else 0
        elif data == "ex_confirm":
            ok, msg = game.exchange_cards(sess["give_hand"], sess["give_camels"], sess["take_market"])
            if ok:
                del exchange_sessions[chat_id]
                await query.message.delete()
                await send_game(update, context, game, msg)
            else:
                await query.answer(msg, show_alert=True)
            return
        state = game.get_state()
        try: await query.edit_message_reply_markup(get_ex_kb(state, sess))
        except: pass
        return

    # --- 10. اکشن های عادی (Take) ---
    ok, msg = False, ""
    if data == "start_exchange":
        exchange_sessions[chat_id] = {"give_hand":set(), "take_market":set(), "give_camels":0}
        try: await query.message.delete()
        except: pass
        await send_game(update, context, game, "حالت مبادله.")
        return
    elif data == "take_camels":
        ok, msg = game.take_camels()
    elif data.startswith("take_"):
        ok, msg = game.take_single_good(int(data.split("_")[1]))

    if ok:
        try: await query.message.delete()
        except: pass
        await send_game(update, context, game, msg)
    else:
        # اینجا دیگه چون answer رو بالا پاک کردیم، پیام خطا نشون داده میشه
        if msg: await query.answer(msg, show_alert=True)

def main():
    # --- توکن رو اینجا بذار ---
    TOKEN = "توکن تلگرام رو اینجا بذارین"
    
    # تظیمات پروکسی واسه اینکه تلگرام فیلتره
    # for k in list(os.environ.keys()):
    #     if "proxy" in k.lower(): del os.environ[k]
    # proxy = "socks5://127.0.0.1:12334"
    # os.environ["HTTP_PROXY"] = proxy
    # os.environ["HTTPS_PROXY"] = proxy
    # os.environ["ALL_PROXY"] = proxy
    
    app = Application.builder().token(TOKEN).build()
    
    # هندلرها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop_game))
    app.add_handler(CommandHandler("help", help_command)) # دستور هلپ اضافه شد
    
    # دستورات تست واسه ارائه
    app.add_handler(CommandHandler("set_deck1", set_deck1_command))
    app.add_handler(CommandHandler("empty_tokens", empty_tokens_command))
    
    app.add_handler(CallbackQueryHandler(handle_button))
    
    print(f"Bot started.")
    app.run_polling()

if __name__ == "__main__":
    main()