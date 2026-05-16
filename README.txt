🐫 Jaipur Telegram Bot – README

---

🇬🇧 English

Jaipur Board Game Telegram Bot

A complete, playable implementation of the award-winning two-player card game Jaipur as a Telegram bot.

Start a game with a friend directly inside a Telegram group – no additional apps or accounts needed.

✨ Features

- Full Jaipur game logic (trading, selling, camel herd, bonus tokens, victory condition)
- Dynamic in-game board images generated in real time (Pillow)
- Persian & Arabic text support (RTL rendering with arabic-reshaper + python-bidi)
- Inline keyboard buttons for all actions (take goods, sell, take camels)
- Multi-game support – different groups can play simultaneously
- Automatic turn management and winner detection

 🎮 How to Play

1. Add the bot to a Telegram group
2. First player sends /start
3. Second player sends /start
4. The bot recognizes both players and starts the game
5. Players take turns using inline buttons:
   - Take goods from market
   - Take all camels
   - Sell a set of goods
6. After two rounds, the winner is announced

 🛠 Tech Stack

- Python 3.x
- python-telegram-bot (async)
- Pillow – image generation
- arabic-reshaper + python-bidi – RTL Persian/Arabic text

 📦 Installation

bash
git clone https://github.com/hoseinmaddahi75/jaipur-bot.git
cd jaipur-bot
pip install -r requirements.txt


Create a .env file with your Telegram Bot Token:


BOT_TOKEN=your_token_here


Run:

bash
python bot.py


 📁 Requirements


anyio==4.12.0
arabic-reshaper==3.0.0
certifi==2025.11.12
h11==0.16.0
httpcore==1.0.9
httpx==0.28.1
idna==3.11
pillow==12.0.0
python-bidi==0.6.7
python-telegram-bot==22.5
socksio==1.0.0
typing_extensions==4.15.0


 👨‍💻 Author

Hossein Maddahi  
GitHub: [hoseinmaddahi75](https://github.com/hoseinmaddahi75)

 📄 License

MIT

---

 🇮🇷 فارسی

 ربات تلگرامی بازی جایپور (Jaipur)

یک پیاده‌سازی کامل و قابل بازی از بازی دو نفره‌ی معروف جایپور به صورت ربات تلگرامی.

کافی است ربات را به گروه اضافه کنید، دو نفر /start را بزنند و بازی شروع می‌شود.

 ✨ امکانات

- منطق کامل بازی جایپور (خرید، فروش، شتر، توکن‌های جایزه، برنده در دو دور)
- تولید داینامیک تصویر بازی در لحظه (با Pillow)
- پشتیبانی کامل از متن فارسی و عربی (جهت راست به چپ)
- دکمه‌های شیشه‌ای برای تمام اقدامات
- امکان چند بازی همزمان در گروه‌های مختلف
- تشخیص خودکار نوبت و اعلام برنده

 🎮 نحوه بازی

1. ربات را به گروه تلگرامی اضافه کنید
2. نفر اول /start را بزند
3. نفر دوم /start را بزند
4. ربات بازیکن شماره ۱ و ۲ را می‌شناسد و بازی شروع می‌شود
5. هر بازیکن با دکمه‌های شیشه‌ای:
   - کالا از بازار بردارد
   - همه شترها را بردارد
   - مجموعه‌ای از کالاها را بفروشد
6. بعد از دو دور، برنده مشخص می‌شود

 🛠 تکنولوژی‌ها

- پایتون ۳
- python-telegram-bot
- Pillow
- arabic-reshaper + python-bidi

 📦 نصب و اجرا

bash
git clone https://github.com/hoseinmaddahi75/jaipur-bot.git
cd jaipur-bot
pip install -r requirements.txt


سپس فایل .env را ساخته و توکن ربات خود را وارد کنید:


BOT_TOKEN=your_token_here


اجرا:

bash
python bot.py


 👨‍💻 سازنده

حسین مداحی  
گیت‌هاب: [hoseinmaddahi75](https://github.com/hoseinmaddahi75)

 📄 مجوز

MIT

---

 🇸🇦 العربية

 بوت تيليجرام للعبة جايبور (Jaipur)

نسخة كاملة وقابلة للعب من لعبة جايبور ثنائية اللاعبين الشهيرة، على شكل بوت تيليجرام.

أضف البوت إلى مجموعة، ثم يرسل اللاعب الأول /start والثاني /start – وتبدأ المباراة مباشرة.

 ✨ المميزات

- منطق اللعبة الكامل (التجارة، البيع، قافلة الجمال، الرموز الإضافية، الفوز)
- توليد ديناميكي لصورة اللعبة في الوقت الفعلي (Pillow)
- دعم كامل للنص العربي والفارسي (عرض RTL)
- أزرار مضمنة (Inline Keys) لكل الإجراءات
- إدارة عدة مباريات في مجموعات مختلفة في نفس الوقت
- تحديد الفائز تلقائياً

 🎮 طريقة اللعب

1. أضف البوت إلى مجموعة تيليجرام
2. اللاعب الأول يرسل /start
3. اللاعب الثاني يرسل /start
4. يتعرف البوت على اللاعبين وتبدأ اللعبة
5. يتناوب اللاعبون باستخدام الأزرار:
   - أخذ بضائع من السوق
   - أخذ كل الجمال
   - بيع مجموعة من البضائع
6. بعد جولتين، يتم الإعلان عن الفائز

 🛠 التقنيات المستخدمة

- Python 3.x
- python-telegram-bot
- Pillow – لتوليد الصور
- arabic-reshaper + python-bidi – للعربية والفارسية

 📦 التثبيت والتشغيل

bash
git clone https://github.com/hoseinmaddahi75/jaipur-bot.git
cd jaipur-bot
pip install -r requirements.txt


أنشئ ملف .env وأضف توكن البوت:


BOT_TOKEN=your_token_here


ثم:

bash
python bot.py


 👨‍💻 المؤلف

حسين مداحي (Hossein Maddahi)  
GitHub: [hoseinmaddahi75](https://github.com/hoseinmaddahi75)

 📄 الترخيص

MIT

---


