import os
import telebot
from telebot import types
from dotenv import load_dotenv

from src.database import Database
from src.api import get_stock_price

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ALPHA_KEY = os.getenv("ALPHA_VANTAGE_KEY")

bot = telebot.TeleBot(BOT_TOKEN)
db = Database()
user_data = {}

def get_main_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("➕ Добавить операцию", "📊 Отчет за месяц")
    kb.row("📈 Курс акции")
    return kb

@bot.message_handler(commands=["start"])
def cmd_start(message):
    bot.send_message(
        message.chat.id,
        "Привет! Я интеллектуальный помощник для учета финансов и мониторинга биржи.",
        reply_markup=get_main_kb(),
    )

@bot.message_handler(func=lambda m: m.text == "➕ Добавить операцию")
def start_transaction(message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("Доход", "Расход")
    msg = bot.send_message(message.chat.id, "Выберите тип операции:", reply_markup=kb)
    bot.register_next_step_handler(msg, process_type)

def process_type(message):
    t_type = "income" if message.text == "Доход" else "expense"
    user_data[message.from_user.id] = {"t_type": t_type}
    msg = bot.send_message(
        message.chat.id,
        "Введите категорию (например: Еда, Зарплата, Транспорт):",
        reply_markup=types.ReplyKeyboardRemove(),
    )
    bot.register_next_step_handler(msg, process_category)

def process_category(message):
    user_data[message.from_user.id]["category"] = message.text
    msg = bot.send_message(message.chat.id, "Введите сумму (числом):")
    bot.register_next_step_handler(msg, process_amount)

def process_amount(message):
    try:
        amount = float(message.text.replace(",", "."))
        data = user_data[message.from_user.id]
        db.add_transaction(message.from_user.id, data["t_type"], data["category"], amount)
        bot.send_message(
            message.chat.id,
            f"✅ Операция сохранена ({data['category']}: {amount} руб.)",
            reply_markup=get_main_kb(),
        )
    except ValueError:
        msg = bot.send_message(message.chat.id, "Пожалуйста, введите корректное число:")
        bot.register_next_step_handler(msg, process_amount)

@bot.message_handler(func=lambda m: m.text == "📊 Отчет за месяц")
def show_summary(message):
    summary = db.get_summary(message.from_user.id, days=30)
    text = (
        "📊 *Финансовая сводка за 30 дней:*\n"
        f"🟢 Доходы: {summary['income']:.2f} руб.\n"
        f"🔴 Расходы: {summary['expense']:.2f} руб.\n"
        f"💰 Баланс: {summary['balance']:.2f} руб."
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "📈 Курс акции")
def ask_stock(message):
    msg = bot.send_message(message.chat.id, "Введите тикер компании (например: AAPL, TSLA, MSFT):")
    bot.register_next_step_handler(msg, show_stock)

def show_stock(message):
    result = get_stock_price(message.text, ALPHA_KEY)
    bot.send_message(message.chat.id, result, reply_markup=get_main_kb())

if __name__ == "__main__":
    print("Бот успешно запущен!")
    bot.infinity_polling()
