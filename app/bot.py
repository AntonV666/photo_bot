import asyncio
from io import BytesIO
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.client.default import DefaultBotProperties

from .config import get_settings
from .openai_client import OpenAIClient
from .formatter import format_result_for_user


logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode="HTML")  # ← было Markdown
    )
    dp = Dispatcher()

    openai_client = OpenAIClient(settings)

    logger.info("🤖 TG Makeup Bot запущен и готов к работе. Модель: %s", settings.openai_model)

    @dp.message(CommandStart())
    async def cmd_start(message: Message):
        await message.answer(
            "Привет! 😊\n\n"
            "Пришли мне <b>фото лица</b> без фильтров при дневном свете — "
            "и я подберу 3 подходящих варианта минеральной основы."
        )

    @dp.message(F.photo)
    async def handle_photo(message: Message, bot: Bot):
        logger.info("📸 Получено фото от пользователя %s (%s)", message.from_user.id, message.from_user.username)

        photo = message.photo[-1]

        waiting_msg = await message.answer("📸 Фото получено, анализирую...")

        buf: BytesIO = await bot.download(photo)
        image_bytes = buf.getvalue()

        logger.info("🔍 Начинаю отправку изображения в модель GPT (%s)...", settings.openai_model)

        try:
            result = openai_client.analyze_face_image(image_bytes)
            logger.info("✅ Модель ответила. JSON:\n%s", result)
        except Exception as e:
            logger.error("❌ Ошибка при вызове модели: %s", e)
            await waiting_msg.edit_text(
                "⚠️ Ошибка при обращении к модели. Попробуйте позже."
            )
            return

        text = format_result_for_user(result)
        await waiting_msg.edit_text(text)
        logger.info("💄 Ответ отправлен пользователю %s", message.from_user.id)

    @dp.message()
    async def fallback(message: Message):
        await message.answer(
            "Пожалуйста, пришли <b>фото лица</b>.\n"
            "Мне нужно изображение, чтобы подобрать оттенки. 💄"
        )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())



