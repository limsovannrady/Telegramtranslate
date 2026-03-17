import os
import logging
from telegram import Update
from telegram.constants import ChatAction as CA
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from deep_translator import GoogleTranslator

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

SUPPORTED_LANGUAGES = {
    "khmer": "km",
    "english": "en",
    "french": "fr",
    "spanish": "es",
    "german": "de",
    "japanese": "ja",
    "korean": "ko",
    "chinese": "zh-CN",
    "thai": "th",
    "vietnamese": "vi",
    "arabic": "ar",
    "russian": "ru",
    "portuguese": "pt",
    "italian": "it",
    "hindi": "hi",
    "indonesian": "id",
    "malay": "ms",
    "turkish": "tr",
    "dutch": "nl",
    "polish": "pl",
}

user_languages: dict[int, str] = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    name = user.first_name or user.username or "អ្នកប្រើប្រាស់"
    await update.message.reply_text(
        f"សួស្តី {name}! 👋\n\n"
        f"ខ្ញុំអាចបកប្រែសារទៅភាសាដែលអ្នកចង់បាន។\n\n"
        f"📌 Commands:\n"
        f"/language {{ភាសា}} - កំណត់ភាសាគោលដៅ\n"
        f"/all_language - មើលភាសាទាំងអស់\n\n"
        f"ឧទាហរណ៍: /language english"
    )

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id

    if not context.args:
        await update.message.reply_text(
            "❌ សូមបញ្ចូលភាសា!\n"
            "ឧទាហរណ៍: /language english\n\n"
            "ប្រើ /all_language ដើម្បីមើលភាសាទាំងអស់"
        )
        return

    lang_input = context.args[0].lower()

    if lang_input in SUPPORTED_LANGUAGES:
        lang_code = SUPPORTED_LANGUAGES[lang_input]
        user_languages[user_id] = lang_code
        await update.message.reply_text(
            f"✅ ភាសាត្រូវបានកំណត់ទៅ **{lang_input.capitalize()}** ({lang_code}) ហើយ!\n\n"
            f"ឥឡូវ ផ្ញើសារណាមួយ ហើយខ្ញុំនឹងបកប្រែឱ្យ 🌐",
            parse_mode="Markdown"
        )
    elif lang_input in SUPPORTED_LANGUAGES.values():
        user_languages[user_id] = lang_input
        name = next((k for k, v in SUPPORTED_LANGUAGES.items() if v == lang_input), lang_input)
        await update.message.reply_text(
            f"✅ ភាសាត្រូវបានកំណត់ទៅ **{name.capitalize()}** ({lang_input}) ហើយ!\n\n"
            f"ឥឡូវ ផ្ញើសារណាមួយ ហើយខ្ញុំនឹងបកប្រែឱ្យ 🌐",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            f"❌ ភាសា **{lang_input}** មិនត្រូវបានគាំទ្រទេ!\n\n"
            f"ប្រើ /all_language ដើម្បីមើលភាសាដែលអាចប្រើបាន",
            parse_mode="Markdown"
        )

async def all_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = ["🌐 *ភាសាដែលគាំទ្រទាំងអស់:*\n"]
    for name, code in SUPPORTED_LANGUAGES.items():
        lines.append(f"• `{name}` → {code}")
    lines.append("\nឧទាហរណ៍: `/language khmer`")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")

async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    text = update.message.text

    if not text:
        return

    target_lang = user_languages.get(user_id)
    if not target_lang:
        await update.message.reply_text(
            "⚠️ អ្នកមិនទាន់កំណត់ភាសាទេ!\n"
            "ប្រើ /language {{ភាសា}} ដើម្បីកំណត់\n"
            "ឧទាហរណ៍: /language english",
            quote=True
        )
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=CA.TYPING
    )

    try:
        translated = GoogleTranslator(source="auto", target=target_lang).translate(text)
        lang_name = next((k for k, v in SUPPORTED_LANGUAGES.items() if v == target_lang), target_lang)
        await update.message.reply_text(
            f"🌐 *{lang_name.capitalize()}:*\n{translated}",
            parse_mode="Markdown",
            quote=True
        )
    except Exception as e:
        logger.error(f"Translation error: {e}")
        await update.message.reply_text(
            "❌ មានបញ្ហាក្នុងការបកប្រែ! សូមព្យាយាមម្ដងទៀត",
            quote=True
        )

def main() -> None:
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN មិនបានកំណត់ទេ!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("language", set_language))
    app.add_handler(CommandHandler("all_language", all_language))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate_message))

    logger.info("Bot កំពុងដំណើរការ...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
