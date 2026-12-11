import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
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


class Application(StatesGroup):
    name = State()
    course = State()
    python_level = State()


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📚 Курсы", callback_data="courses")],
            [InlineKeyboardButton(text="📝 Оставить заявку", callback_data="apply")],
            [InlineKeyboardButton(text="🗓️ Расписание", callback_data="schedule")],
            [InlineKeyboardButton(text="👩‍🏫 Преподаватели", callback_data="teachers")],
            [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")],
        ]
    )


def back_to_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")]
        ]
    )


def courses_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Python", callback_data="course_python")],
            [InlineKeyboardButton(text="Веб-разработка", callback_data="course_web")],
            [InlineKeyboardButton(text="📝 Оставить заявку", callback_data="apply")],
            [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")],
        ]
    )


@dp.message(CommandStart())
async def start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Выберите раздел:", reply_markup=main_menu())


@dp.message(Command("cancel"), StateFilter("*"))
async def cancel_handler(message: Message, state: FSMContext) -> None:
    if await state.get_state() is None:
        await message.answer("Сейчас нет активной заявки.")
        return

    await state.clear()
    await message.answer(
        "Заполнение заявки отменено.",
        reply_markup=main_menu(),
    )


@dp.message(Command("restart"), StateFilter("*"))
async def restart_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Application.name)
    await message.answer("Начнём заново. Как вас зовут?")


@dp.callback_query()
async def callback_handler(callback: CallbackQuery, state: FSMContext) -> None:
    data = callback.data

    if data == "apply":
        await state.clear()
        await state.set_state(Application.name)
        await callback.answer()
        await callback.message.edit_text("Как вас зовут?")
    elif data == "menu":
        await state.clear()
        await callback.answer()
        await callback.message.edit_text(
            "Главное меню. Выберите раздел:",
            reply_markup=main_menu(),
        )
    elif data == "courses":
        await callback.answer()
        await callback.message.edit_text("Наши курсы:", reply_markup=courses_menu())
    elif data == "course_python":
        await callback.answer()
        await callback.message.edit_text(
            "Курс Python\n\n"
            "Основы Python, работа с переменными, условиями, циклами "
            "и создание первых программ.",
            reply_markup=courses_menu(),
        )
    elif data == "course_web":
        await callback.answer()
        await callback.message.edit_text(
            "Курс «Веб-разработка»\n\n"
            "Основы HTML, CSS и JavaScript. Вы научитесь создавать "
            "и оформлять простые веб-страницы.",
            reply_markup=courses_menu(),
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


@dp.message(Application.name)
async def name_handler(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if not name:
        await message.answer("Введите имя текстом.")
        return

    await state.update_data(name=name)
    await state.set_state(Application.course)
    await message.answer("На какой курс хотите записаться?")


@dp.message(Application.course)
async def course_handler(message: Message, state: FSMContext) -> None:
    course = (message.text or "").strip()
    if not course:
        await message.answer("Введите название курса текстом.")
        return

    await state.update_data(course=course)
    await state.set_state(Application.python_level)
    await message.answer(
        "Какой у вас уровень Python: начинающий, средний или продвинутый?"
    )


@dp.message(Application.python_level)
async def python_level_handler(message: Message, state: FSMContext) -> None:
    level = (message.text or "").strip().casefold()
    allowed_levels = {"начинающий", "средний", "продвинутый"}

    if level not in allowed_levels:
        await message.answer(
            "Пожалуйста, выберите один из вариантов: "
            "начинающий, средний или продвинутый."
        )
        return

    await state.update_data(python_level=level)
    data = await state.get_data()

    await message.answer(
        "Заявка заполнена!\n\n"
        f"Имя: {data['name']}\n"
        f"Курс: {data['course']}\n"
        f"Уровень Python: {data['python_level']}",
        reply_markup=main_menu(),
    )
    await state.clear()


async def main() -> None:
    bot = Bot(token=load_token())

    async with bot:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
