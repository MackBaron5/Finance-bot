import asyncio
import os
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

from src.database import Database
from src.api import get_stock_price

load_dotenv()
BOT_TOKEN = os.getenv("9221799825:AAFhF235_1EUZQgDkjzGNUkvID1KbPfMQZU")
ALPHA_KEY = os.getenv("IAIOU7TMXYDYPFET")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = Database()


class TransactionState(StatesGroup):
    waiting_for_type = State()
    waiting_for_category = State()
    waiting_for_amount = State()


class StockState(StatesGroup):
    waiting_for_symbol = State()


main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Добавить операцию"), KeyboardButton(text="📊 Отчет за месяц")],
        [KeyboardButton(text="📈 Курс акции")],
    ],
    resize_keyboard=True,
)


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я интеллектуальный помощник для учета финансов и мониторинга биржи.",
        reply_markup=main_kb,
    )


@dp.message(F.text == "➕ Добавить операцию")
async def start_transaction(message: types.Message, state: FSMContext):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Доход"), KeyboardButton(text="Расход")]],
        resize_keyboard=True,
    )
    await state.set_state(TransactionState.waiting_for_type)
    await message.answer("Выберите тип операции:", reply_markup=kb)


@dp.message(TransactionState.waiting_for_type)
async def process_type(message: types.Message, state: FSMContext):
    t_type = "income" if message.text == "Доход" else "expense"
    await state.update_data(t_type=t_type)
    await state.set_state(TransactionState.waiting_for_category)
    await message.answer("Введите категорию (например: Еда, Зарплата, Транспорт):", reply_markup=types.ReplyKeyboardRemove())


@dp.message(TransactionState.waiting_for_category)
async def process_category(message: types.Message, state: FSMContext):
    await state.update_data(category=message.text)
    await state.set_state(TransactionState.waiting_for_amount)
    await message.answer("Введите сумму (числом):")


@dp.message(TransactionState.waiting_for_amount)
async def process_amount(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text.replace(",", "."))
        data = await state.get_data()
        db.add_transaction(message.from_user.id, data["t_type"], data["category"], amount)
        await state.clear()
        await message.answer(f"✅ Операция сохранена ({data['category']}: {amount} руб.)", reply_markup=main_kb)
    except ValueError:
        await message.answer("Пожалуйста, введите корректное число.")


@dp.message(F.text == "📊 Отчет за месяц")
async def show_summary(message: types.Message):
    summary = db.get_summary(message.from_user.id, days=30)
    text = (
        "📊 **Финансовая сводка за 30 дней:**\n"
        f"🟢 Доходы: {summary['income']:.2f} руб.\n"
        f"🔴 Расходы: {summary['expense']:.2f} руб.\n"
        f"💰 Баланс: {summary['balance']:.2f} руб."
    )
    await message.answer(text, parse_mode="Markdown")


@dp.message(F.text == "📈 Курс акции")
async def ask_stock(message: types.Message, state: FSMContext):
    await state.set_state(StockState.waiting_for_symbol)
    await message.answer("Введите тикер компании (например: AAPL, TSLA, MSFT):")


@dp.message(StockState.waiting_for_symbol)
async def show_stock(message: types.Message, state: FSMContext):
    result = get_stock_price(message.text, ALPHA_KEY)
    await state.clear()
    await message.answer(result, reply_markup=main_kb)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
