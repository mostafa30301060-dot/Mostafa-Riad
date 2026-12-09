import os
import logging
import time
from pathlib import Path
from logging.handlers import RotatingFileHandler

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# Save logs beside this file. Rotation prevents the log from growing forever.
LOG_FILE = Path(__file__).resolve().parent / "bot_errors.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[
        RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)
# HTTP request logs include the Telegram bot token in their URL; suppress them.
logging.getLogger("httpx").setLevel(logging.WARNING)

# =========================================================
# 1) حط التوكن بتاع البوت هنا
# =========================================================

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Set the TELEGRAM_BOT_TOKEN environment variable before starting the bot.")


# =========================================================
# 2) المواد
# =========================================================

SUBJECTS = {
    "math": "Differential equations 🕰️",
    "electricity": "E&M statics 🧲⚡️",
    "programming": "Numerical Analysis 🔢",
    "special_functions": "Special Functions ♾️",
    "statistics": "Statistical mathematics 📊",
}

STATISTICS_TOPICS = {
    "statics": "Statics",
    "probability": "Probability",
}



FILES = {

    "math": {

        "lectures": [
             ("lecture 1", "BQACAgQAAxkBAAIG8GsAAUfJCRHLc0Wvoc1DilBf-F0MhQACSiAAAoO5CVAHhtFeRF9hnD0E"),
             ("lecture 2", "BQACAgQAAxkBAAIG8WsAAUfJA-p030XYq-eNgWWrcVPn5wACSyAAAoO5CVA5etzPlOHRoj0E"),
             ("lecture 3", "BQACAgQAAxkBAAIG_GsAAUfT_hHZP3iR08tr4YfY5xhPIwACTCAAAoO5CVCiRN2TRmcQoj0E"),
             ("lecture 4", "BQACAgQAAxkBAAIG_WsAAUfTRtBppA0IgEKhARFzlGooLQACTSAAAoO5CVC_Sljz-AZNED0E"),
             ("lecture 5", "BQACAgQAAxkBAAIG6GsAAUfJERy3r5dwWhRm0NzATH9HEQACQiAAAoO5CVDCKODyi0Z2hT0E"),
             ("lecture 6", "BQACAgQAAxkBAAIG6WsAAUfJJlrsUuKzE2yV1hHmrIEfNAACQyAAAoO5CVCsKW3RJy7eAj0E"),
             ("lecture 7", "BQACAgQAAxkBAAIG6msAAUfJVd3gZmkbCS18ymqE3kTWAwACRCAAAoO5CVDxbifjsWPchj0E"),
             ("lecture 8", "BQACAgQAAxkBAAIG62sAAUfJ4C8CAbYHOSl9OsCJ1K5aigACRSAAAoO5CVARNFxg_fBj8z0E"),
             ("lecture 9", "BQACAgQAAxkBAAIG7GsAAUfJ73vPJqn7dTzD3lgaVpitqAACRiAAAoO5CVDf1zRFK5m1zz0E"),
             ("lecture 10", "BQACAgQAAxkBAAIG7WsAAUfJ5n6mQxes5k3Fzb_LfR0uTAACRyAAAoO5CVACX2Glo54Xbj0E"),
             ("lecture 11", "BQACAgQAAxkBAAIG7msAAUfJ-80QAAF_fVVJoqUOdViG4kgAAkggAAKDuQlQF5U9gIZV0_49BA"),
             ("lecture 12", "BQACAgQAAxkBAAIG72sAAUfJZ4EMghJigdy3KWtWjltLCwACSSAAAoO5CVDDbGW6ETNzcT0E"),
        ],
        "solved": [
            ("Book", "BQACAgQAAxkBAAICKWrPGsKIdZy6rnIM99OIvSbAE6TuAAKmHAACPmd4UraU8Z-IJPprPQQ"),
            ("Mid term 2025", "BQACAgQAAxkBAAIHFmsAAU1gixwxuq8V8uN19FBaH-37nAACWCAAAoO5CVDWfq92i7tNcz0E"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },


    "electricity": {

        "lectures": [
            # ("Lecture 1", "ضع_FILE_ID_هنا"),
        ],

        "solved": [
            ("Book", "BQACAgQAAxkBAAICJ2rPGrjL3cudDF9GxMTLK2WQhwg8AAKlHAACPmd4UuY9KlaLP6jEPQQ"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },


    "programming": {

        "lectures": [
         ("lecture 1", "BQACAgQAAxkBAAIB0GrPD0PZjQcNLB0bdd-RDJmB07jtAAKVHAACPmd4Ugp9vJirktAJPQQ"),
         ("Lecture 2", "BQACAgQAAxkBAAIB0mrPD3BbkT3CJBCesiaOBKtdx56YAAKWHAACPmd4UtnkkXI1Pm29PQQ"),
         ("lecture 3 ", "BQACAgQAAxkBAAIB02rPD4MMtzTzTxpu8wABI6buVi13DgAClxwAAj5neFKwX4MOvuX3cz0E"),
         ("lecture 4", "BQACAgQAAxkBAAIB1GrPD7yR_6I0Jb-V6E5LnBxoqTVwAAKYHAACPmd4UiEimUKuqk1GPQQ"),
         ("lecture 5", "BQACAgQAAxkBAAIE52rpjROk5sGCtor-65amgcxDiUzeAALnGwACOxtQU-goC6y1CNjKPQQ"),
         ("lecture 6", "BQACAgQAAxkBAAIE6GrpjROlM0DHG_GaEcuT0W4MB-iiAALoGwACOxtQU2eAebfXOl2WPQQ"),
         ("lecture 7", "BQACAgQAAxkBAAIE6WrpjROSFxlGd2ZsutOg_a2kfQnDAALpGwACOxtQU08xgQNI6pdOPQQ"),
         ("lecture 8", "BQACAgQAAxkBAAIGi2r80smBW3CK6Ed_XPi8avBw8LQOAAJ6IQACcQjoUxZ9Hn1QPoJ5PQQ"),
         ("lecture 9", "BQACAgQAAxkBAAIH9GsPFVQVYWXfrmaTfYa_VLRfRwjCAAIKIwACyKl4UIUemddnRQABcT0E"),

        ],

        "solved": [
            # ("Problem 1", "ضع_FILE_ID_هنا"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },


    "special_functions": {
        "lectures": [
        ("lecture 1", "BQACAgQAAxkBAAIG22sAAUYzd4dx0BG8jhztm4uyh1zQkwACPCAAAoO5CVC6zFVgKch06z0E"),
        ("Lecture 2", "BQACAgQAAxkBAAIG3GsAAUYzcHREfAABWNIQknE26QABL2xiAAI9IAACg7kJUMIFshsd2EnBPQQ"),
        ("Lecture 3", "BQACAgQAAxkBAAIG3WsAAUYzmiTvd-ruQc21vG8_LwyfsAACPiAAAoO5CVB1mbguVyOMpz0E"),
        ("lecture 4", "BQACAgQAAxkBAAIG1GsAAUYzUpF6JYSKYOPINKhWMFuWvwACNSAAAoO5CVAdKzB-LPJQpz0E"),
        ("lecture 5", "BQACAgQAAxkBAAIG1WsAAUYzfBaF3vfwFOIKXu1jQxtfHwACNiAAAoO5CVBzDImw6R45Oj0E"),
        ("lecture 6", "BQACAgQAAxkBAAIG1msAAUYzl82EJ264yLMa0A9d8nx2wQACNyAAAoO5CVAoSuxuN0gytz0E"),
        ("lecture 7", "BQACAgQAAxkBAAIG12sAAUYzMJV9MXCk7TywDyQtI-sQUQACOCAAAoO5CVAXdGIxz0cvMz0E"),
        ("lecture 8", "BQACAgQAAxkBAAIG2GsAAUYzQqr2NAN8klBUAAFHLxoMWqUAAjkgAAKDuQlQIjQ_SVpqV_s9BA"),
        ("lecture 9", "BQACAgQAAxkBAAIG2WsAAUYzTddXJ_3Nw7eJLqOVoweI8QACOiAAAoO5CVA_vjMwLUWp4z0E"),
        ("lecture 10", "BQACAgQAAxkBAAIG2msAAUYzhuFGL4FddckkWHzt-LPzVQACOyAAAoO5CVCm1Om0yATyaj0E"),
        
        ],
        "solved": [
            ("Book 1", "BQACAgQAAxkBAAICNmrPGz_0r4qD0mzDwegWV-EwCJ2gAAKpHAACPmd4Uq7c2WjEqzr9PQQ"),
            ("Book 2", "BQACAgQAAxkBAAIH0msPDTuvA-CVgkYRYzyM2RrHy6uzAALmIgACyKl4UFjVtVfgQdH-PQQ"),
            ("Book 3", "BQACAgQAAxkBAAIHymsPDCajQpdZEB6D_MVkOpByZvNFAALiIgACyKl4UM7aMwf5ggHaPQQ"),
            ("Book 4", "BQACAgQAAxkBAAIHzGsPDEhfrok0RfRzp5X2JyFANMajAALjIgACyKl4UNk0LOwwSzClPQQ"),
            ("Quiz 1", "BQACAgQAAxkBAAIH1GsPDiYIFN6N1xO3AAFVjkWYsEs6mgAC7SIAAsipeFA47HtB0ZXVmz0E"),
            ("mid 2024", "BQACAgQAAxkBAAIHzmsPDKRvo30PuSeQT7wJQOwcjnkoAALkIgACyKl4UCV6lLMn2NkfPQQ"),
        ],
        "summaries": [

        ("summaries 1", "BQACAgQAAxkBAAICAAFqzxduxenWIwZFQsCRoLrkz936SwACohwAAj5neFKAQqGDU7bVhj0E"),
        ("summaries 2", "BQACAgQAAxkBAAICAmrPF3wT7IAgvG8vgNbx9-HSs6E4AAKjHAACPmd4Unl2nodBR9dlPQQ"),
        ("summaries 3", "BQACAgQAAxkBAAIDwmrVekyLYJifoSplwT5pa2TVF7_6AALVHgACHS-oUqAXS2igftJsPQQ"), 
        ("summaries 4", "BQACAgQAAxkBAAIHFGsAAUySxEDltspUxxEfcphAKk_9yAACVCAAAoO5CVBm9g0DW-KeDz0E"),
        ("summaries 5", "BQACAgQAAxkBAAIH4msPENPWrHhV2CDNbeVdYNVSRX6ZAAL1IgACyKl4UKc6_PeGOH3ePQQ"),
        ("summaries 6", "BQACAgQAAxkBAAIH5GsPENf90RFzrMSrJDgTXdIYlabKAAL2IgACyKl4UCUnn3kJLJxrPQQ"),
        ("revision", "BQACAgQAAxkBAAIH0GsPDLvEHdTO_3GZf31V3TtUeo7JAALlIgACyKl4UMk5HePpTb79PQQ"),    
],
    },
    "statistics": {

        "lectures": [
            # ("Lecture 1", "ضع_FILE_ID_هنا"),
        ],

        "solved": [
            # ("Problem 1", "ضع_FILE_ID_هنا"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },
    "statics": {
        "lectures": [
        ("lecture 1", "BQACAgQAAxkBAAIB-mrPFvgx9BwxEQPbtEFLque3DcLSAAKfHAACPmd4Uo2UTvAVYRAjPQQ"),
        ("Lecture 2", "BQACAgQAAxkBAAIB_GrPFwABOe6uMywaYQABHpKXnM-bm_QAAqAcAAI-Z3hSVGyPGgABq35-PQQ"),
        ("lecture 3 ", "BQACAgQAAxkBAAIB_mrPFwlpnHK54Oht6bTLNF4R6gb_AAKhHAACPmd4UmLy9Eg9cXTjPQQ"),
        ("lecture 4 ", "BQACAgQAAxkBAAIE72rpjRtRdHGSL1y9pkghMdppjqDAAALrGwACOxtQU3Orc_mwtkmMPQQ"),
        ("lecture 5", "BQACAgQAAxkBAAIHAmsAAUoNBv6ApP3cRlPbqlbwJvv3ogACUiAAAoO5CVDwTiRR5FTQvT0E"), 
             ],
                 "solved": [
                     
                     
                 ], 
                 "summaries": []},

    "probability": {
        "lectures": [
        ("lecture 1", "BQACAgQAAxkBAAIB7mrPEus_xhry87Obf8BYNOnVnsjvAAKZHAACPmd4Up4xBA3-JbEqPQQ"),
        ("Lecture 2", "BQACAgQAAxkBAAIB8GrPEu-Tg_wSzTTLDZGzAwhMAWvvAAKaHAACPmd4Upc1aMtAi0GhPQQ"),
        ("lecture 3 ", "BQACAgQAAxkBAAIB8mrPEvSom8odwjDgsscDHkb-ArT4AAKbHAACPmd4Ut7_VUleTTPQPQQ"),
        ("lecture 4 ", "BQACAgQAAxkBAAIE9GrpjoK5tF2OIvtlAa9jC5GO16MlAALxGwACOxtQUyRfec63IWaTPQQ"),
        ("lecture 5", "BQACAgQAAxkBAAIE9WrpjoL9-ZJ4anbimlQvOK7Cn49xAALyGwACOxtQU4uk7LVooScKPQQ"),  
        ("lecture 6", "BQACAgQAAxkBAAIE9mrpjoIXLurYrAGLJanaXAfwEzKwAALzGwACOxtQU5yYL2FTwiWxPQQ"),
        ("lecture 7", "BQACAgQAAxkBAAIE8WrpjoKZxVN4KP1H2NY62KejJ3daAALuGwACOxtQU7--BrjjBRQBPQQ"),
        ("lecture 8", "BQACAgQAAxkBAAIE8mrpjoLz02xBRfVjcHZzZM5kmIZOAALvGwACOxtQU7ySJ7IzYb9gPQQ"),   
        ("lecture 9", "BQACAgQAAxkBAAIE82rpjoK-ZVDrSLfOpH96-4eNYCgqAALwGwACOxtQU5hJUXqMp1vDPQQ"),

], 

        "solved": [
            ("book 1", "BQACAgQAAxkBAAICK2rPGty4YXLYcLpyZMItzWZQbAiQAAKnHAACPmd4UjgPvrdmr-SNPQQ"),
            ("book 2", "BQACAgQAAxkBAAICNGrPGyH9atTgYuQ6igABlDCw-zRcrQACqBwAAj5neFICJwq76vCB5D0E"),

        ],
          "summaries": [
              ("summary 1", "BQACAgQAAxkBAAIB9mrPFbmfvS763gABu8Fysw8tZNXCKQACnRwAAj5neFJNCQQo54G7rT0E"),
              ("summary 2", "BQACAgQAAxkBAAIB9mrPFbmfvS763gABu8Fysw8tZNXCKQACnRwAAj5neFJNCQQo54G7rT0E"),
              ("summary 3", "BQACAgQAAxkBAAIB-GrPFbzxlhtgLGgXpmkJPzu3bzLTAAKeHAACPmd4UidVmJ3lKQWiPQQ")
              
          ]
          },
}


# =========================================================
# 4) القائمة الرئيسية
# =========================================================

def main_menu():

    keyboard = [
        [InlineKeyboardButton(SUBJECTS["math"], callback_data="subject_math")],
        [InlineKeyboardButton(SUBJECTS["electricity"], callback_data="subject_electricity")],
        [InlineKeyboardButton(SUBJECTS["programming"], callback_data="subject_programming")],
        [InlineKeyboardButton(SUBJECTS["special_functions"], callback_data="subject_special_functions")],
        [InlineKeyboardButton(SUBJECTS["statistics"], callback_data="subject_statistics")],
    ]

    return InlineKeyboardMarkup(keyboard)


# =========================================================
# 5) أمر /start
# =========================================================
START_BUTTON = "Start"
START_IMAGE = (Path(__file__).resolve().with_name("start.png") / "Screenshot 2026-10-16 024457.png")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton(START_BUTTON)]],
        resize_keyboard=True,
        is_persistent=True,
    )

    if START_IMAGE.is_file():
        with START_IMAGE.open("rb") as image:
            await update.message.reply_photo(photo=image, reply_markup=keyboard)
    else:
        await update.message.reply_text(
            "Welcome image not found. Place start.jpg beside bot.py.",
            reply_markup=keyboard,
        )

async def show_subjects(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[KeyboardButton(name)] for name in SUBJECTS.values()]
    await update.message.reply_text(
        "📚",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            is_persistent=True,
        ),
    )

async def keyboard_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == START_BUTTON:
        await show_subjects(update, context)
        return

    for code, name in SUBJECTS.items():
        if text == name:
            subject_name, keyboard = subject_menu(code)
            await update.message.reply_text(subject_name, reply_markup=keyboard)
            return

    await start(update, context)
# =========================================================
# 6) قائمة المادة
# =========================================================

def subject_menu(subject_code):
    if subject_code == "statistics":
        keyboard = [
            [InlineKeyboardButton(name, callback_data=f"topic_{code}")]
            for code, name in STATISTICS_TOPICS.items()
        ]
        keyboard.append([InlineKeyboardButton("Back", callback_data="home")])
        return SUBJECTS[subject_code], InlineKeyboardMarkup(keyboard)

    subject_name = STATISTICS_TOPICS.get(subject_code, SUBJECTS.get(subject_code))
    if subject_name is None:
        raise ValueError(f"Unknown subject: {subject_code}")

    back_data = "subject_statistics" if subject_code in STATISTICS_TOPICS else "home"
    keyboard = [
        [InlineKeyboardButton("Lecture", callback_data=f"section_{subject_code}_lectures")],
        [InlineKeyboardButton("Other files", callback_data=f"section_{subject_code}_solved")],
        [InlineKeyboardButton("Summary", callback_data=f"section_{subject_code}_summaries")],
        [InlineKeyboardButton("Back", callback_data=back_data)],
    ]
    return subject_name, InlineKeyboardMarkup(keyboard)

def files_menu(subject_code, section):

    files = FILES.get(subject_code, {}).get(section, [])

    keyboard = []

    for index, (file_name, file_id) in enumerate(files):

        keyboard.append([
            InlineKeyboardButton(
                f"📄 {file_name}",
                callback_data=f"file_{subject_code}_{section}_{index}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            "Back",
            callback_data=f"subject_{subject_code}"
        )
    ])

    return InlineKeyboardMarkup(keyboard)


# =========================================================
# 8) التعامل مع الأزرار
# =========================================================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data or ""
    print("BUTTON PRESSED:", data)
    await query.answer()

    if data == "home":
        await query.edit_message_text("📚", reply_markup=main_menu())
        return

    if data.startswith("subject_"):
        subject_code = data[len("subject_"):]
        if subject_code not in SUBJECTS and subject_code not in STATISTICS_TOPICS:
            return
        subject_name, keyboard = subject_menu(subject_code)
        await query.edit_message_text(subject_name, reply_markup=keyboard)
        return

    if data.startswith("topic_"):
        subject_code = data[len("topic_"):]
        if subject_code not in STATISTICS_TOPICS:
            return
        subject_name, keyboard = subject_menu(subject_code)
        await query.edit_message_text(subject_name, reply_markup=keyboard)
        return

    sections = {"lectures", "solved", "summaries"}

    if data.startswith("section_"):
        payload = data[len("section_"):]
        subject_code = next(
            (code for code in sorted(FILES, key=len, reverse=True)
             if payload.startswith(f"{code}_")),
            None,
        )
        if subject_code is None:
            return
        section = payload[len(subject_code) + 1:]
        if section not in sections:
            return

        files = FILES.get(subject_code, {}).get(section, [])
        if not files:
            await query.edit_message_text(
                f"{section.title()}\n\nNo files have been added yet.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("Back", callback_data=f"subject_{subject_code}")
                ]]),
            )
            return

        await query.edit_message_text(
            f"{section.title()}",
            reply_markup=files_menu(subject_code, section),
        )
        return

    if data.startswith("file_"):
        payload = data[len("file_"):]
        parsed = None
        for code in sorted(FILES, key=len, reverse=True):
            marker = f"{code}_"
            if not payload.startswith(marker):
                continue
            remainder = payload[len(marker):]
            for section in sections:
                section_marker = f"{section}_"
                if remainder.startswith(section_marker):
                    try:
                        index = int(remainder[len(section_marker):])
                    except ValueError:
                        parsed = None
                    else:
                        parsed = (code, section, index)
                    break
            if parsed is not None:
                break

        if parsed is None:
            return
        subject_code, section, index = parsed
        files = FILES.get(subject_code, {}).get(section, [])
        if not 0 <= index < len(files):
            await query.message.reply_text("File not found.")
            return

        file_name, file_id = files[index]
        if not file_id:
            await query.message.reply_text("This file has no file_id yet.")
            return

        print("Sending file:", file_name, file_id)
        await context.bot.send_document(
            chat_id=query.from_user.id,
            document=file_id,
            caption=f"📄 {file_name}",
        )
async def get_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    await update.message.reply_text(
        f"✅ تم استقبال الملف\n\n📄 اسم الملف:\n{document.file_name}\n\n🆔 File ID:\n{document.file_id}\n\nانسخ الـ File ID وضعه في قائمة FILES في الكود.",
        reply_markup=ReplyKeyboardMarkup(
            [[KeyboardButton(START_BUTTON)]],
            resize_keyboard=True,
            is_persistent=True
        )
    )

# =========================================================
# 10) تشغيل البوت
# =========================================================

async def setup_commands(app):
    await app.bot.set_my_commands([])

async def log_application_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Write handler exceptions to the console and bot_errors.log."""
    logger.error(
        "Unhandled error while processing an update",
        exc_info=context.error,
    )

def run_bot():

    app = Application.builder().token(TOKEN).post_init(setup_commands).build()

    # /start
    app.add_handler(
        CommandHandler("start", start)
    )
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, keyboard_handler))

    # الأزرار
    app.add_handler(
        CallbackQueryHandler(button_handler)
    )

    # استقبال ملفات PDF
    app.add_handler(
        MessageHandler(
            filters.Document.ALL,
            get_file_id
        )
    )
    app.add_handler(MessageHandler(filters.ALL, start))
    app.add_error_handler(log_application_error)
    logger.info("Bot is starting; error log: %s", LOG_FILE)

    app.run_polling()


def main():
    while True:
        try:
            run_bot()
            logger.warning("Polling stopped; restarting in 5 seconds...")
        except KeyboardInterrupt:
            logger.info("Bot stopped manually.")
            break
        except Exception:
            logger.exception("Bot stopped unexpectedly; restarting in 5 seconds...")

        time.sleep(5)


# =========================================================
# 11) Start
# =========================================================

if __name__ == "__main__":
    main()
import os
import logging
import time
from pathlib import Path
from logging.handlers import RotatingFileHandler

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# Save logs beside this file. Rotation prevents the log from growing forever.
LOG_FILE = Path(__file__).resolve().parent / "bot_errors.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[
        RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)
# HTTP request logs include the Telegram bot token in their URL; suppress them.
logging.getLogger("httpx").setLevel(logging.WARNING)

# =========================================================
# 1) حط التوكن بتاع البوت هنا
# =========================================================

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Set the TELEGRAM_BOT_TOKEN environment variable before starting the bot.")


# =========================================================
# 2) المواد
# =========================================================

SUBJECTS = {
    "math": "Differential equations 🕰️",
    "electricity": "E&M statics 🧲⚡️",
    "programming": "Numerical Analysis 🔢",
    "special_functions": "Special Functions ♾️",
    "statistics": "Statistical mathematics 📊",
}

STATISTICS_TOPICS = {
    "statics": "Statics",
    "probability": "Probability",
}



FILES = {

    "math": {

        "lectures": [
             ("lecture 1", "BQACAgQAAxkBAAIG8GsAAUfJCRHLc0Wvoc1DilBf-F0MhQACSiAAAoO5CVAHhtFeRF9hnD0E"),
             ("lecture 2", "BQACAgQAAxkBAAIG8WsAAUfJA-p030XYq-eNgWWrcVPn5wACSyAAAoO5CVA5etzPlOHRoj0E"),
             ("lecture 3", "BQACAgQAAxkBAAIG_GsAAUfT_hHZP3iR08tr4YfY5xhPIwACTCAAAoO5CVCiRN2TRmcQoj0E"),
             ("lecture 4", "BQACAgQAAxkBAAIG_WsAAUfTRtBppA0IgEKhARFzlGooLQACTSAAAoO5CVC_Sljz-AZNED0E"),
             ("lecture 5", "BQACAgQAAxkBAAIG6GsAAUfJERy3r5dwWhRm0NzATH9HEQACQiAAAoO5CVDCKODyi0Z2hT0E"),
             ("lecture 6", "BQACAgQAAxkBAAIG6WsAAUfJJlrsUuKzE2yV1hHmrIEfNAACQyAAAoO5CVCsKW3RJy7eAj0E"),
             ("lecture 7", "BQACAgQAAxkBAAIG6msAAUfJVd3gZmkbCS18ymqE3kTWAwACRCAAAoO5CVDxbifjsWPchj0E"),
             ("lecture 8", "BQACAgQAAxkBAAIG62sAAUfJ4C8CAbYHOSl9OsCJ1K5aigACRSAAAoO5CVARNFxg_fBj8z0E"),
             ("lecture 9", "BQACAgQAAxkBAAIG7GsAAUfJ73vPJqn7dTzD3lgaVpitqAACRiAAAoO5CVDf1zRFK5m1zz0E"),
             ("lecture 10", "BQACAgQAAxkBAAIG7WsAAUfJ5n6mQxes5k3Fzb_LfR0uTAACRyAAAoO5CVACX2Glo54Xbj0E"),
             ("lecture 11", "BQACAgQAAxkBAAIG7msAAUfJ-80QAAF_fVVJoqUOdViG4kgAAkggAAKDuQlQF5U9gIZV0_49BA"),
             ("lecture 12", "BQACAgQAAxkBAAIG72sAAUfJZ4EMghJigdy3KWtWjltLCwACSSAAAoO5CVDDbGW6ETNzcT0E"),
        ],
        "solved": [
            ("Book", "BQACAgQAAxkBAAICKWrPGsKIdZy6rnIM99OIvSbAE6TuAAKmHAACPmd4UraU8Z-IJPprPQQ"),
            ("Mid term 2025", "BQACAgQAAxkBAAIHFmsAAU1gixwxuq8V8uN19FBaH-37nAACWCAAAoO5CVDWfq92i7tNcz0E"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },


    "electricity": {

        "lectures": [
            # ("Lecture 1", "ضع_FILE_ID_هنا"),
        ],

        "solved": [
            ("Book", "BQACAgQAAxkBAAICJ2rPGrjL3cudDF9GxMTLK2WQhwg8AAKlHAACPmd4UuY9KlaLP6jEPQQ"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },


    "programming": {

        "lectures": [
         ("lecture 1", "BQACAgQAAxkBAAIB0GrPD0PZjQcNLB0bdd-RDJmB07jtAAKVHAACPmd4Ugp9vJirktAJPQQ"),
         ("Lecture 2", "BQACAgQAAxkBAAIB0mrPD3BbkT3CJBCesiaOBKtdx56YAAKWHAACPmd4UtnkkXI1Pm29PQQ"),
         ("lecture 3 ", "BQACAgQAAxkBAAIB02rPD4MMtzTzTxpu8wABI6buVi13DgAClxwAAj5neFKwX4MOvuX3cz0E"),
         ("lecture 4", "BQACAgQAAxkBAAIB1GrPD7yR_6I0Jb-V6E5LnBxoqTVwAAKYHAACPmd4UiEimUKuqk1GPQQ"),
         ("lecture 5", "BQACAgQAAxkBAAIE52rpjROk5sGCtor-65amgcxDiUzeAALnGwACOxtQU-goC6y1CNjKPQQ"),
         ("lecture 6", "BQACAgQAAxkBAAIE6GrpjROlM0DHG_GaEcuT0W4MB-iiAALoGwACOxtQU2eAebfXOl2WPQQ"),
         ("lecture 7", "BQACAgQAAxkBAAIE6WrpjROSFxlGd2ZsutOg_a2kfQnDAALpGwACOxtQU08xgQNI6pdOPQQ"),
         ("lecture 8", "BQACAgQAAxkBAAIGi2r80smBW3CK6Ed_XPi8avBw8LQOAAJ6IQACcQjoUxZ9Hn1QPoJ5PQQ"),
         ("lecture 9", "BQACAgQAAxkBAAIH9GsPFVQVYWXfrmaTfYa_VLRfRwjCAAIKIwACyKl4UIUemddnRQABcT0E"),

        ],

        "solved": [
            # ("Problem 1", "ضع_FILE_ID_هنا"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },


    "special_functions": {
        "lectures": [
        ("lecture 1", "BQACAgQAAxkBAAIG22sAAUYzd4dx0BG8jhztm4uyh1zQkwACPCAAAoO5CVC6zFVgKch06z0E"),
        ("Lecture 2", "BQACAgQAAxkBAAIG3GsAAUYzcHREfAABWNIQknE26QABL2xiAAI9IAACg7kJUMIFshsd2EnBPQQ"),
        ("Lecture 3", "BQACAgQAAxkBAAIG3WsAAUYzmiTvd-ruQc21vG8_LwyfsAACPiAAAoO5CVB1mbguVyOMpz0E"),
        ("lecture 4", "BQACAgQAAxkBAAIG1GsAAUYzUpF6JYSKYOPINKhWMFuWvwACNSAAAoO5CVAdKzB-LPJQpz0E"),
        ("lecture 5", "BQACAgQAAxkBAAIG1WsAAUYzfBaF3vfwFOIKXu1jQxtfHwACNiAAAoO5CVBzDImw6R45Oj0E"),
        ("lecture 6", "BQACAgQAAxkBAAIG1msAAUYzl82EJ264yLMa0A9d8nx2wQACNyAAAoO5CVAoSuxuN0gytz0E"),
        ("lecture 7", "BQACAgQAAxkBAAIG12sAAUYzMJV9MXCk7TywDyQtI-sQUQACOCAAAoO5CVAXdGIxz0cvMz0E"),
        ("lecture 8", "BQACAgQAAxkBAAIG2GsAAUYzQqr2NAN8klBUAAFHLxoMWqUAAjkgAAKDuQlQIjQ_SVpqV_s9BA"),
        ("lecture 9", "BQACAgQAAxkBAAIG2WsAAUYzTddXJ_3Nw7eJLqOVoweI8QACOiAAAoO5CVA_vjMwLUWp4z0E"),
        ("lecture 10", "BQACAgQAAxkBAAIG2msAAUYzhuFGL4FddckkWHzt-LPzVQACOyAAAoO5CVCm1Om0yATyaj0E"),
        
        ],
        "solved": [
            ("Book 1", "BQACAgQAAxkBAAICNmrPGz_0r4qD0mzDwegWV-EwCJ2gAAKpHAACPmd4Uq7c2WjEqzr9PQQ"),
            ("Book 2", "BQACAgQAAxkBAAIH0msPDTuvA-CVgkYRYzyM2RrHy6uzAALmIgACyKl4UFjVtVfgQdH-PQQ"),
            ("Book 3", "BQACAgQAAxkBAAIHymsPDCajQpdZEB6D_MVkOpByZvNFAALiIgACyKl4UM7aMwf5ggHaPQQ"),
            ("Book 4", "BQACAgQAAxkBAAIHzGsPDEhfrok0RfRzp5X2JyFANMajAALjIgACyKl4UNk0LOwwSzClPQQ"),
            ("Quiz 1", "BQACAgQAAxkBAAIH1GsPDiYIFN6N1xO3AAFVjkWYsEs6mgAC7SIAAsipeFA47HtB0ZXVmz0E"),
            ("mid 2024", "BQACAgQAAxkBAAIHzmsPDKRvo30PuSeQT7wJQOwcjnkoAALkIgACyKl4UCV6lLMn2NkfPQQ"),
        ],
        "summaries": [

        ("summaries 1", "BQACAgQAAxkBAAICAAFqzxduxenWIwZFQsCRoLrkz936SwACohwAAj5neFKAQqGDU7bVhj0E"),
        ("summaries 2", "BQACAgQAAxkBAAICAmrPF3wT7IAgvG8vgNbx9-HSs6E4AAKjHAACPmd4Unl2nodBR9dlPQQ"),
        ("summaries 3", "BQACAgQAAxkBAAIDwmrVekyLYJifoSplwT5pa2TVF7_6AALVHgACHS-oUqAXS2igftJsPQQ"), 
        ("summaries 4", "BQACAgQAAxkBAAIHFGsAAUySxEDltspUxxEfcphAKk_9yAACVCAAAoO5CVBm9g0DW-KeDz0E"),
        ("summaries 5", "BQACAgQAAxkBAAIH4msPENPWrHhV2CDNbeVdYNVSRX6ZAAL1IgACyKl4UKc6_PeGOH3ePQQ"),
        ("summaries 6", "BQACAgQAAxkBAAIH5GsPENf90RFzrMSrJDgTXdIYlabKAAL2IgACyKl4UCUnn3kJLJxrPQQ"),
        ("revision", "BQACAgQAAxkBAAIH0GsPDLvEHdTO_3GZf31V3TtUeo7JAALlIgACyKl4UMk5HePpTb79PQQ"),    
],
    },
    "statistics": {

        "lectures": [
            # ("Lecture 1", "ضع_FILE_ID_هنا"),
        ],

        "solved": [
            # ("Problem 1", "ضع_FILE_ID_هنا"),
        ],

        "summaries": [
            # ("Summary 1", "ضع_FILE_ID_هنا"),
        ],
    },
    "statics": {
        "lectures": [
        ("lecture 1", "BQACAgQAAxkBAAIB-mrPFvgx9BwxEQPbtEFLque3DcLSAAKfHAACPmd4Uo2UTvAVYRAjPQQ"),
        ("Lecture 2", "BQACAgQAAxkBAAIB_GrPFwABOe6uMywaYQABHpKXnM-bm_QAAqAcAAI-Z3hSVGyPGgABq35-PQQ"),
        ("lecture 3 ", "BQACAgQAAxkBAAIB_mrPFwlpnHK54Oht6bTLNF4R6gb_AAKhHAACPmd4UmLy9Eg9cXTjPQQ"),
        ("lecture 4 ", "BQACAgQAAxkBAAIE72rpjRtRdHGSL1y9pkghMdppjqDAAALrGwACOxtQU3Orc_mwtkmMPQQ"),
        ("lecture 5", "BQACAgQAAxkBAAIHAmsAAUoNBv6ApP3cRlPbqlbwJvv3ogACUiAAAoO5CVDwTiRR5FTQvT0E"), 
             ],
                 "solved": [
                     
                     
                 ], 
                 "summaries": []},

    "probability": {
        "lectures": [
        ("lecture 1", "BQACAgQAAxkBAAIB7mrPEus_xhry87Obf8BYNOnVnsjvAAKZHAACPmd4Up4xBA3-JbEqPQQ"),
        ("Lecture 2", "BQACAgQAAxkBAAIB8GrPEu-Tg_wSzTTLDZGzAwhMAWvvAAKaHAACPmd4Upc1aMtAi0GhPQQ"),
        ("lecture 3 ", "BQACAgQAAxkBAAIB8mrPEvSom8odwjDgsscDHkb-ArT4AAKbHAACPmd4Ut7_VUleTTPQPQQ"),
        ("lecture 4 ", "BQACAgQAAxkBAAIE9GrpjoK5tF2OIvtlAa9jC5GO16MlAALxGwACOxtQUyRfec63IWaTPQQ"),
        ("lecture 5", "BQACAgQAAxkBAAIE9WrpjoL9-ZJ4anbimlQvOK7Cn49xAALyGwACOxtQU4uk7LVooScKPQQ"),  
        ("lecture 6", "BQACAgQAAxkBAAIE9mrpjoIXLurYrAGLJanaXAfwEzKwAALzGwACOxtQU5yYL2FTwiWxPQQ"),
        ("lecture 7", "BQACAgQAAxkBAAIE8WrpjoKZxVN4KP1H2NY62KejJ3daAALuGwACOxtQU7--BrjjBRQBPQQ"),
        ("lecture 8", "BQACAgQAAxkBAAIE8mrpjoLz02xBRfVjcHZzZM5kmIZOAALvGwACOxtQU7ySJ7IzYb9gPQQ"),   
        ("lecture 9", "BQACAgQAAxkBAAIE82rpjoK-ZVDrSLfOpH96-4eNYCgqAALwGwACOxtQU5hJUXqMp1vDPQQ"),

], 

        "solved": [
            ("book 1", "BQACAgQAAxkBAAICK2rPGty4YXLYcLpyZMItzWZQbAiQAAKnHAACPmd4UjgPvrdmr-SNPQQ"),
            ("book 2", "BQACAgQAAxkBAAICNGrPGyH9atTgYuQ6igABlDCw-zRcrQACqBwAAj5neFICJwq76vCB5D0E"),

        ],
          "summaries": [
              ("summary 1", "BQACAgQAAxkBAAIB9mrPFbmfvS763gABu8Fysw8tZNXCKQACnRwAAj5neFJNCQQo54G7rT0E"),
              ("summary 2", "BQACAgQAAxkBAAIB9mrPFbmfvS763gABu8Fysw8tZNXCKQACnRwAAj5neFJNCQQo54G7rT0E"),
              ("summary 3", "BQACAgQAAxkBAAIB-GrPFbzxlhtgLGgXpmkJPzu3bzLTAAKeHAACPmd4UidVmJ3lKQWiPQQ")
              
          ]
          },
}


# =========================================================
# 4) القائمة الرئيسية
# =========================================================

def main_menu():

    keyboard = [
        [InlineKeyboardButton(SUBJECTS["math"], callback_data="subject_math")],
        [InlineKeyboardButton(SUBJECTS["electricity"], callback_data="subject_electricity")],
        [InlineKeyboardButton(SUBJECTS["programming"], callback_data="subject_programming")],
        [InlineKeyboardButton(SUBJECTS["special_functions"], callback_data="subject_special_functions")],
        [InlineKeyboardButton(SUBJECTS["statistics"], callback_data="subject_statistics")],
    ]

    return InlineKeyboardMarkup(keyboard)


# =========================================================
# 5) أمر /start
# =========================================================
START_BUTTON = "Start"
START_IMAGE = (Path(__file__).resolve().with_name("start.png") / "Screenshot 2026-10-16 024457.png")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton(START_BUTTON)]],
        resize_keyboard=True,
        is_persistent=True,
    )

    if START_IMAGE.is_file():
        with START_IMAGE.open("rb") as image:
            await update.message.reply_photo(photo=image, reply_markup=keyboard)
    else:
        await update.message.reply_text(
            "Welcome image not found. Place start.jpg beside bot.py.",
            reply_markup=keyboard,
        )

async def show_subjects(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[KeyboardButton(name)] for name in SUBJECTS.values()]
    await update.message.reply_text(
        "📚",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            is_persistent=True,
        ),
    )

async def keyboard_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == START_BUTTON:
        await show_subjects(update, context)
        return

    for code, name in SUBJECTS.items():
        if text == name:
            subject_name, keyboard = subject_menu(code)
            await update.message.reply_text(subject_name, reply_markup=keyboard)
            return

    await start(update, context)
# =========================================================
# 6) قائمة المادة
# =========================================================

def subject_menu(subject_code):
    if subject_code == "statistics":
        keyboard = [
            [InlineKeyboardButton(name, callback_data=f"topic_{code}")]
            for code, name in STATISTICS_TOPICS.items()
        ]
        keyboard.append([InlineKeyboardButton("Back", callback_data="home")])
        return SUBJECTS[subject_code], InlineKeyboardMarkup(keyboard)

    subject_name = STATISTICS_TOPICS.get(subject_code, SUBJECTS.get(subject_code))
    if subject_name is None:
        raise ValueError(f"Unknown subject: {subject_code}")

    back_data = "subject_statistics" if subject_code in STATISTICS_TOPICS else "home"
    keyboard = [
        [InlineKeyboardButton("Lecture", callback_data=f"section_{subject_code}_lectures")],
        [InlineKeyboardButton("Other files", callback_data=f"section_{subject_code}_solved")],
        [InlineKeyboardButton("Summary", callback_data=f"section_{subject_code}_summaries")],
        [InlineKeyboardButton("Back", callback_data=back_data)],
    ]
    return subject_name, InlineKeyboardMarkup(keyboard)

def files_menu(subject_code, section):

    files = FILES.get(subject_code, {}).get(section, [])

    keyboard = []

    for index, (file_name, file_id) in enumerate(files):

        keyboard.append([
            InlineKeyboardButton(
                f"📄 {file_name}",
                callback_data=f"file_{subject_code}_{section}_{index}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            "Back",
            callback_data=f"subject_{subject_code}"
        )
    ])

    return InlineKeyboardMarkup(keyboard)


# =========================================================
# 8) التعامل مع الأزرار
# =========================================================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data or ""
    print("BUTTON PRESSED:", data)
    await query.answer()

    if data == "home":
        await query.edit_message_text("📚", reply_markup=main_menu())
        return

    if data.startswith("subject_"):
        subject_code = data[len("subject_"):]
        if subject_code not in SUBJECTS and subject_code not in STATISTICS_TOPICS:
            return
        subject_name, keyboard = subject_menu(subject_code)
        await query.edit_message_text(subject_name, reply_markup=keyboard)
        return

    if data.startswith("topic_"):
        subject_code = data[len("topic_"):]
        if subject_code not in STATISTICS_TOPICS:
            return
        subject_name, keyboard = subject_menu(subject_code)
        await query.edit_message_text(subject_name, reply_markup=keyboard)
        return

    sections = {"lectures", "solved", "summaries"}

    if data.startswith("section_"):
        payload = data[len("section_"):]
        subject_code = next(
            (code for code in sorted(FILES, key=len, reverse=True)
             if payload.startswith(f"{code}_")),
            None,
        )
        if subject_code is None:
            return
        section = payload[len(subject_code) + 1:]
        if section not in sections:
            return

        files = FILES.get(subject_code, {}).get(section, [])
        if not files:
            await query.edit_message_text(
                f"{section.title()}\n\nNo files have been added yet.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("Back", callback_data=f"subject_{subject_code}")
                ]]),
            )
            return

        await query.edit_message_text(
            f"{section.title()}",
            reply_markup=files_menu(subject_code, section),
        )
        return

    if data.startswith("file_"):
        payload = data[len("file_"):]
        parsed = None
        for code in sorted(FILES, key=len, reverse=True):
            marker = f"{code}_"
            if not payload.startswith(marker):
                continue
            remainder = payload[len(marker):]
            for section in sections:
                section_marker = f"{section}_"
                if remainder.startswith(section_marker):
                    try:
                        index = int(remainder[len(section_marker):])
                    except ValueError:
                        parsed = None
                    else:
                        parsed = (code, section, index)
                    break
            if parsed is not None:
                break

        if parsed is None:
            return
        subject_code, section, index = parsed
        files = FILES.get(subject_code, {}).get(section, [])
        if not 0 <= index < len(files):
            await query.message.reply_text("File not found.")
            return

        file_name, file_id = files[index]
        if not file_id:
            await query.message.reply_text("This file has no file_id yet.")
            return

        print("Sending file:", file_name, file_id)
        await context.bot.send_document(
            chat_id=query.from_user.id,
            document=file_id,
            caption=f"📄 {file_name}",
        )
async def get_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    await update.message.reply_text(
        f"✅ تم استقبال الملف\n\n📄 اسم الملف:\n{document.file_name}\n\n🆔 File ID:\n{document.file_id}\n\nانسخ الـ File ID وضعه في قائمة FILES في الكود.",
        reply_markup=ReplyKeyboardMarkup(
            [[KeyboardButton(START_BUTTON)]],
            resize_keyboard=True,
            is_persistent=True
        )
    )

# =========================================================
# 10) تشغيل البوت
# =========================================================

async def setup_commands(app):
    await app.bot.set_my_commands([])

async def log_application_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Write handler exceptions to the console and bot_errors.log."""
    logger.error(
        "Unhandled error while processing an update",
        exc_info=context.error,
    )

def run_bot():

    app = Application.builder().token(TOKEN).post_init(setup_commands).build()

    # /start
    app.add_handler(
        CommandHandler("start", start)
    )
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, keyboard_handler))

    # الأزرار
    app.add_handler(
        CallbackQueryHandler(button_handler)
    )

    # استقبال ملفات PDF
    app.add_handler(
        MessageHandler(
            filters.Document.ALL,
            get_file_id
        )
    )
    app.add_handler(MessageHandler(filters.ALL, start))
    app.add_error_handler(log_application_error)
    logger.info("Bot is starting; error log: %s", LOG_FILE)

    app.run_polling()


def main():
    while True:
        try:
            run_bot()
            logger.warning("Polling stopped; restarting in 5 seconds...")
        except KeyboardInterrupt:
            logger.info("Bot stopped manually.")
            break
        except Exception:
            logger.exception("Bot stopped unexpectedly; restarting in 5 seconds...")

        time.sleep(5)


# =========================================================
# 11) Start
# =========================================================

if __name__ == "__main__":
    main()
