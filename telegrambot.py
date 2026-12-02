import asyncio
import os

from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from dotenv import load_dotenv


def load_token() -> str:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError("Не найден токен бота. Добавьте BOT_TOKEN в файл .env")

    return token.strip()


feedback_router = Router()
dp = Dispatcher()

# Подключаем роутер до общего обработчика сообщений
dp.include_router(feedback_router)


@feedback_router.message(
    lambda message: message.text is not None
    and message.text.casefold().startswith("отзыв:")
)
async def feedback_handler(message: Message) -> None:
    feedback_text = message.text[len("отзыв:"):].strip()

    if not feedback_text:
        await message.answer("Отзыв принят, но вы не добавили его текст.")
        return

    await message.answer(f"Отзыв принят:\n{feedback_text}")


@feedback_router.message(
    lambda message: message.text is not None
    and message.text.casefold() == "спасибо"
)
async def thanks_handler(message: Message) -> None:
    await message.answer("Пожалуйста! 😊")


@dp.message(CommandStart())
async def start_handler(message: Message) -> None:
    name = message.from_user.first_name if message.from_user else "друг"
    await message.answer(
        f"Привет, {name}! Я учебный бот на aiogram.\n"
        "Напишите любое сообщение — я отвечу.\n"
        "Команды: /help, /about, /contact\n"
        "Для отзыва напишите: отзыв: ваш текст"
    )


@dp.message(Command("help"))
async def help_handler(message: Message) -> None:
    await message.answer(
        "Доступные команды:\n"
        "/start — начать\n"
        "/help — помощь\n"
        "/about — о боте\n"
        "/contact — контакты\n"
        "Отзыв отправляется так: отзыв: ваш текст"
    )


@dp.message(Command("about"))
async def about_handler(message: Message) -> None:
    await message.answer(
        "Я учебный Telegram-бот на Python и aiogram. "
        "Пока я умею отвечать на команды, принимать отзывы и повторять текстовые сообщения."
    )


@dp.message(Command("contact"))
async def contact_handler(message: Message) -> None:
    await message.answer(
        "Связаться с автором бота можно по адресу: example@example.com"
    )


@dp.message()
async def echo_handler(message: Message) -> None:
    if message.text:
        await message.answer(f"Получил текст: {message.text}")
    else:
        await message.answer(
            "Пока умею отвечать только на текстовые сообщения."
        )


async def main() -> None:
    bot = Bot(token=load_token())

    async with bot:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
