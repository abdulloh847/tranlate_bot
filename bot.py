import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from deep_translator import GoogleTranslator

API_TOKEN = "8535936103:AAFswjVvcySH-jTCjVTXMAAGNQfz5tpFM1w"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# State larni aniqlash
class TranslationStates(StatesGroup):
    choose_source_lang = State()
    choose_target_lang = State()
    enter_text = State()

# Tillar lug'ati
LANGUAGES = {
    "uz": "🇺🇿 O‘zbek",
    "ru": "🇷🇺 Русский", 
    "en": "🇬🇧 English",
    "tr": "🇹🇷 Türkçe",
    "ar": "🇸🇦 العربية",
    "es": "🇪🇸 Español",
    "de": "🇩🇪 Deutsch",
    "fr": "🇫🇷 Français",
    "ko": "🇰🇷 한국어",
    "ja": "🇯🇵 日本語",
    "zh": "🇨🇳 中文"
}

# Inline keyboard yaratish funksiyasi
def create_lang_keyboard(exclude_lang=None):
    buttons = []
    row = []
    
    for lang_code, lang_name in LANGUAGES.items():
        if lang_code == exclude_lang:
            continue
            
        row.append(InlineKeyboardButton(text=lang_name, callback_data=lang_code))
        
        if len(row) == 2:  # Har bir qatorda 2 ta tugma
            buttons.append(row)
            row = []
    
    if row:  # Qolgan tugmalarni qo'shish
        buttons.append(row)
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@dp.message(CommandStart())
async def start(msg: types.Message, state: FSMContext):
    await state.clear()
    await msg.answer(
        "🌐 *Tarjimon Bot*\n\n"
        "🔄 *Qaysi tildan tarjima qilmoqchisiz?*\n"
        "👇 Quyidagi tillardan birini tanlang:",
        reply_markup=create_lang_keyboard(),
        parse_mode="Markdown"
    )
    await state.set_state(TranslationStates.choose_source_lang)

@dp.callback_query(TranslationStates.choose_source_lang)
async def set_source_lang(call: types.CallbackQuery, state: FSMContext):
    source_lang = call.data
    
    if source_lang not in LANGUAGES:
        await call.answer("❌ Noto'g'ri til kodi", show_alert=True)
        return
    
    await state.update_data(source_lang=source_lang)
    
    await call.message.edit_text(
        f"✅ *Manba til tanlandi:* {LANGUAGES[source_lang]}\n\n"
        f"🎯 *Qaysi tilga tarjima qilmoqchisiz?*\n"
        f"👇 Quyidagi tillardan birini tanlang:",
        reply_markup=create_lang_keyboard(exclude_lang=source_lang),
        parse_mode="Markdown"
    )
    await state.set_state(TranslationStates.choose_target_lang)
    await call.answer()

@dp.callback_query(TranslationStates.choose_target_lang)
async def set_target_lang(call: types.CallbackQuery, state: FSMContext):
    target_lang = call.data
    
    if target_lang not in LANGUAGES:
        await call.answer("❌ Noto'g'ri til kodi", show_alert=True)
        return
    
    await state.update_data(target_lang=target_lang)
    
    data = await state.get_data()
    source_lang = data['source_lang']
    
    await call.message.edit_text(
        f"✅ *Manba til:* {LANGUAGES[source_lang]}\n"
        f"✅ *Nishon til:* {LANGUAGES[target_lang]}\n\n"
        f"📝 *Endi tarjima qilinadigan matnni kiriting:*",
        parse_mode="Markdown"
    )
    await state.set_state(TranslationStates.enter_text)
    await call.answer()

@dp.message(TranslationStates.enter_text)
async def translate_text(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    source_lang = data.get('source_lang')
    target_lang = data.get('target_lang')
    
    if not source_lang or not target_lang:
        await msg.answer("❌ Til tanlanmagan. /start bilan qaytadan boshlang")
        await state.clear()
        return
    
    try:
        # Tarjima qilish
        translated = GoogleTranslator(source=source_lang, target=target_lang).translate(msg.text)
        
        await msg.answer(
            f"🌐 *Tarjima Natijasi*\n\n"
            f"📥 *Asl matn ({LANGUAGES[source_lang]}):*\n`{msg.text}`\n\n"
            f"📤 *Tarjima ({LANGUAGES[target_lang]}):*\n`{translated}`\n\n"
            f"🔄 Boshqa matn tarjima qilish uchun matn yuboring\n"
            f"🔁 Yangi tarjima uchun /start ni bosing",
            parse_mode="Markdown"
        )
        
        # Holatni saqlab qolish, yangi matn kiritish uchun
        await state.set_state(TranslationStates.enter_text)
        
    except Exception as e:
        logging.error(f"Tarjima xatosi: {e}")
        await msg.answer(
            "❌ *Tarjima qilishda xatolik yuz berdi*\n"
            "📝 Iltimos, matnni qayta kiriting yoki\n"
            "🔄 /start bilan yangi tarjima boshlang",
            parse_mode="Markdown"
        )

@dp.message()
async def handle_other_messages(msg: types.Message, state: FSMContext):
    current_state = await state.get_state()
    
    if current_state is None:
        await msg.answer(
            "👋 *Tarjimon botiga xush kelibsiz!*\n\n"
            "Tarjima qilish uchun /start ni bosing",
            parse_mode="Markdown"
        )
    else:
        await msg.answer(
            "⚠️ *Noto'g'ri amal*\n\n"
            "Tarjima qilish uchun avval /start ni bosing",
            parse_mode="Markdown"
        )

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
