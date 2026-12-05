import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from dotenv import load_dotenv


def load_token() -> str:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError("Не найден токен бота. Добавьте BOT_TOKEN в файл .env")

    return token.strip()


dp = Dispatcher()


# Главное меню
def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📚 Курсы", callback_data="courses")],
            [InlineKeyboardButton(text="🗓️ Расписание", callback_data="schedule")],
            [InlineKeyboardButton(text="👩‍🏫 Преподаватели", callback_data="teachers")],
            [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")],
        ]
    )


# Кнопка возврата в главное меню
def back_to_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")]
        ]
    )


# Каталог курсов
def courses_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Python", callback_data="course_python")],
            [InlineKeyboardButton(text="Веб-разработка", callback_data="course_web")],
            [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")],
        ]
    )


@dp.message(CommandStart())
async def start_handler(message: Message) -> None:
    await message.answer("Выберите раздел:", reply_markup=main_menu())


@dp.callback_query()
async def callback_handler(callback: CallbackQuery) -> None:
    data = callback.data

    if data == "menu":
        await callback.answer()
        await callback.message.edit_text(
            "Главное меню. Выберите раздел:",
            reply_markup=main_menu(),
        )

    elif data == "courses":
        await callback.answer()
        await callback.message.edit_text(
            "Наши курсы:",
            reply_markup=courses_menu(),
        )

    elif data == "course_python":
        await callback.answer()
        await callback.message.edit_text(
            "Курс Python\n\n"
            "Основы Python, работа с переменными, условиями, циклами "
            "и создание первых программ.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="⬅️ К курсам", callback_data="courses")]
                ]
            ),
        )

    elif data == "course_web":
        await callback.answer()
        await callback.message.edit_text(
            "Курс «Веб-разработка»\n\n"
            "Основы HTML, CSS и JavaScript. Вы научитесь создавать "
            "и оформлять простые веб-страницы.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="⬅️ К курсам", callback_data="courses")]
                ]
            ),
        )

    elif data == "schedule":
        await callback.answer()
        await callback.message.edit_text(
            "Расписание\n\nЗанятия проходят по будням. "
            "Актуальное расписание уточняйте у администратора.",
            reply_markup=back_to_menu(),
        )

    elif data == "teachers":
        await callback.answer()
        await callback.message.edit_text(
            "Преподаватели\n\nНаши преподаватели помогут освоить "
            "материал и ответят на вопросы.",
            reply_markup=back_to_menu(),
        )

    elif data == "contacts":
        await callback.answer(
            "Напишите нам: example@example.com",
            show_alert=True,
        )
        await callback.message.edit_text(
            "Контакты\n\nСвязаться с нами можно по адресу "
            "example@example.com.",
            reply_markup=back_to_menu(),
        )

    else:
        await callback.answer("Действие не найдено", show_alert=True)


async def main() -> None:
    bot = Bot(token=load_token())

    async with bot:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
