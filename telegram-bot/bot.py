import os
import logging
from telegram import Update, ReplyParameters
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

LANGUAGE_NAMES_KH = {
    "khmer": "ខ្មែរ",
    "english": "អង់គ្លេស",
    "french": "បារាំង",
    "spanish": "អេស្បាញ",
    "german": "អាល្លឺម៉ង់",
    "japanese": "ជប៉ុន",
    "korean": "កូរ៉េ",
    "chinese": "ចិន",
    "thai": "ថៃ",
    "vietnamese": "វៀតណាម",
    "arabic": "អារ៉ាប់",
    "russian": "រុស្ស៊ី",
    "portuguese": "ព័រទុយហ្គាល់",
    "italian": "អ៊ីតាលី",
    "hindi": "ហិណ្ឌូ",
    "indonesian": "អ៊ីនដូនេស៊ី",
    "malay": "មាឡេស៊ី",
    "turkish": "តួកគី",
    "dutch": "ហូឡង់",
    "polish": "ប៉ូឡូញ",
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
        kh_name = LANGUAGE_NAMES_KH.get(lang_input, lang_input)
        await update.message.reply_text(
            f"✅ ភាសាត្រូវបានកំណត់ទៅ *{kh_name}* ({lang_code}) ហើយ!\n\n"
            f"ឥឡូវ ផ្ញើសារណាមួយ ហើយខ្ញុំនឹងបកប្រែឱ្យ 🌐",
            parse_mode="Markdown"
        )
    elif lang_input in SUPPORTED_LANGUAGES.values():
        user_languages[user_id] = lang_input
        key = next((k for k, v in SUPPORTED_LANGUAGES.items() if v == lang_input), lang_input)
        kh_name = LANGUAGE_NAMES_KH.get(key, key)
        await update.message.reply_text(
            f"✅ ភាសាត្រូវបានកំណត់ទៅ *{kh_name}* ({lang_input}) ហើយ!\n\n"
            f"ឥឡូវ ផ្ញើសារណាមួយ ហើយខ្ញុំនឹងបកប្រែឱ្យ 🌐",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            f"❌ ភាសា *{lang_input}* មិនត្រូវបានគាំទ្រទេ!\n\n"
            f"ប្រើ /all_language ដើម្បីមើលភាសាដែលអាចប្រើបាន",
            parse_mode="Markdown"
        )


async def all_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = ["🌐 *ភាសាដែលគាំទ្រទាំងអស់:*\n"]
    for name, code in SUPPORTED_LANGUAGES.items():
        kh_name = LANGUAGE_NAMES_KH.get(name, name)
        lines.append(f"• `{name}` → {kh_name}")
    lines.append("\nឧទាហរណ៍: `/language khmer`")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    text = update.message.text

    if not text:
        return

    reply_params = ReplyParameters(message_id=update.message.message_id)

    target_lang = user_languages.get(user_id)
    if not target_lang:
        await update.message.reply_text(
            "⚠️ អ្នកមិនទាន់កំណត់ភាសាទេ!\n"
            "ប្រើ /language {ភាសា} ដើម្បីកំណត់\n"
            "ឧទាហរណ៍: /language english",
            reply_parameters=reply_params
        )
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=CA.TYPING
    )

    try:
        translated = GoogleTranslator(source="auto", target=target_lang).translate(text)
        lang_key = next((k for k, v in SUPPORTED_LANGUAGES.items() if v == target_lang), target_lang)
        kh_name = LANGUAGE_NAMES_KH.get(lang_key, lang_key)
        await update.message.reply_text(
            f"🌐 *{kh_name}:*\n{translated}",
            parse_mode="Markdown",
            reply_parameters=reply_params
        )
    except Exception as e:
        logger.error(f"Translation error: {e}")
        await update.message.reply_text(
            "❌ មានបញ្ហាក្នុងការបកប្រែ! សូមព្យាយាមម្ដងទៀត",
            reply_parameters=reply_params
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
