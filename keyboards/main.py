from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_keyboard():
# Клавитатура с основными кнопками
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="Ping"),
                KeyboardButton(text="Traceroute")
            ],
            [
                KeyboardButton(text="DNS Lookup"),
                KeyboardButton(text="WHOIS")
            ],
            [
                KeyboardButton(text="Port Scan"),
                KeyboardButton(text="IP Info")
            ],
            [
                KeyboardButton(text="Помощь")
            ]
        ],
        resize_keyboard=True
    )
    return keyboard