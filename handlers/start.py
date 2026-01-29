from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from keyboards.main import get_main_keyboard

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    await message.answer(
        "Привет! Я бот для сетевой диагностики.\n\n"
        "Доступные функции:\n"
        "Ping - проверка доступности\n"
        "Traceroute - трассировка маршрута\n"
        "DNS Lookup - DNS записи\n"
        "WHOIS - информация о домене\n"
        "Port Scan - сканирование портов\n"
        "IP Info - геолокация IP\n\n"
        "Выбери функцию из меню или введи команду.\n"
        "Например: <code>ping google.com</code>",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )