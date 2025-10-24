import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, FSInputFile
from deep_translator import GoogleTranslator
from gtts import gTTS
from dotenv import load_dotenv

# Sozlamalar
load_dotenv()
logging.basicConfig(level=logging.INFO)

bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()

user_lang = {}

# Klaviatura
menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🇺🇿 O'zbek → 🇬🇧 English"),
         KeyboardButton(text="🇬🇧 English → 🇺🇿 O'zbek")],
        [KeyboardButton(text="🇷🇺 Русский ↔ 🇺🇿 O'zбек")],
    ],
    resize_keyboard=True
)

# /start
@dp.message(F.text == "/start")
async def start_cmd(message: Message):
    await message.answer(
        "👋 Salom! Men tarjimon botman.\nTilni tanlang va matn yuboring:",
        reply_markup=menu
    )

# Til tanlash
@dp.message(F.text.in_({
    "🇺🇿 O'zbek → 🇬🇧 English",
    "🇬🇧 English → 🇺🇿 O'zbek",
    "🇷🇺 Русский ↔ 🇺🇿 O'zбек"
}))
async def choose_lang(message: Message):
    user_lang[message.from_user.id] = message.text
    await message.reply("✍️ Endi matn yuboring — men tarjima qilib, ovoz bilan aytaman 🎧")

# Tarjima va ovoz chiqarish
@dp.message(F.text)
async def translate_and_speak(message: Message):
    lang_mode = user_lang.get(message.from_user.id)
    text = message.text

    if not lang_mode:
        await message.reply("Avval tilni tanlang 👇", reply_markup=menu)
        return

    try:
        # Tarjima
        if lang_mode == "🇺🇿 O'zbek → 🇬🇧 English":
            translated = GoogleTranslator(source='uz', target='en').translate(text)
            voice_lang = 'en'

        elif lang_mode == "🇬🇧 English → 🇺🇿 O'zbek":
            translated = GoogleTranslator(source='en', target='uz').translate(text)
            voice_lang = 'tr'  # O‘zbekcha talaffuz yo‘q, o‘xshash variant

        else:
            # Ruscha yoki o‘zbekcha aniqlash
            if any(ch in text.lower() for ch in "абвгдёжзийклмнопрстуфхцчшщъыьэюя"):
                translated = GoogleTranslator(source='ru', target='uz').translate(text)
                voice_lang = 'tr'
            else:
                translated = GoogleTranslator(source='uz', target='ru').translate(text)
                voice_lang = 'ru'

        # Tarjima natijasini yuborish
        await message.reply(f"🔤 *Tarjima:* {translated}", parse_mode="Markdown")

        # Ovoz faylini yaratish
        try:
            tts = gTTS(translated, lang=voice_lang)
            tts.save("voice.mp3")

            voice = FSInputFile("voice.mp3")
            await message.reply_voice(voice)

        except Exception as e:
            print("Ovoz xatosi:", e)
            await message.answer("Ovozda xatolik!")

        # Faylni o‘chirish
        if os.path.exists("voice.mp3"):
            os.remove("voice.mp3")

    except Exception as e:
        print("Asosiy xato:", e)
        await message.answer("Xatolik yuz berdi, qayta urinib ko‘ring.")

# Polling
async def main():
    print("🤖 Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
