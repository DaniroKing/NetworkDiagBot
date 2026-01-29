from aiogram import Router, F
from aiogram.types import Message
import re
import logging

logger = logging.getLogger(__name__)

router = Router()

# Регулярное выражение для проверки IP или домена
IP_DOMAIN_PATTERN = re.compile(
    r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$|"
    r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$"
)


@router.message(F.text == "Помощь")
async def help_handler(message: Message):
    """Обработчик кнопки Помощь"""
    help_text = (
        "<b>Справка по командам:</b>\n\n"
        "<b>Ping</b>\n"
        "   Формат: <code>ping google.com</code>\n"
        "   Пример: <code>ping 8.8.8.8</code>\n\n"
        "<b>Traceroute</b>\n"
        "   Формат: <code>trace google.com</code>\n\n"
        "<b>DNS Lookup</b>\n"
        "   Формат: <code>dns google.com</code>\n"
        "   Типы: A, AAAA, MX, NS, TXT\n\n"
        "<b>WHOIS</b>\n"
        "   Формат: <code>whois google.com</code>\n\n"
        "<b>Port Scan</b>\n"
        "   Формат: <code>scan google.com 80,443</code>\n"
        "   Или: <code>scan google.com 1-1000</code>\n\n"
        "<b>IP Info</b>\n"
        "   Формат: <code>ipinfo 8.8.8.8</code>\n\n"
        "<b>Совет:</b> Можно использовать кнопки меню!"
    )
    await message.answer(help_text, parse_mode="HTML")


# ========== PING ==========
@router.message(F.text.startswith("ping "))
async def ping_command(message: Message):
    """Обработчик команды ping"""
    host = message.text.split(maxsplit=1)[1].strip()

    if not IP_DOMAIN_PATTERN.match(host):
        await message.answer(
            " Неверный формат!\n" "Используй: <code>ping google.com</code>",
            parse_mode="HTML",
        )
        return

    status_msg = await message.answer(f"Пингую {host}...")

    from utils.ping import ping_host

    result = await ping_host(host)

    await status_msg.edit_text(result, parse_mode="HTML")


@router.message(F.text == "Ping")
async def ping_button(message: Message):
    """Обработчик кнопки Ping"""
    await message.answer(
        "<b>Ping</b>\n\n"
        "Введи команду:\n"
        "<code>ping google.com</code>\n"
        "или\n"
        "<code>ping 8.8.8.8</code>",
        parse_mode="HTML",
    )


# ========== TRACEROUTE ==========
@router.message(F.text.lower().startswith("trace "))
@router.message(F.text.lower().startswith("traceroute "))
@router.message(F.text.lower().startswith("tracert "))
async def trace_command(message: Message):
    """Обработчик команды traceroute"""
    logger.info(f"Traceroute запрос: {message.text}")

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(
            "Неверный формат!\n" "Используй: <code>trace google.com</code>",
            parse_mode="HTML",
        )
        return

    host = parts[1].strip()

    if not IP_DOMAIN_PATTERN.match(host):
        await message.answer(
            "Неверный формат!\n" "Используй: <code>trace google.com</code>",
            parse_mode="HTML",
        )
        return

    status_msg = await message.answer(
        f"🗺 Трассирую маршрут до {host}...\nЭто может занять до 40 секунд."
    )

    try:
        from utils.ping import traceroute_host

        result = await traceroute_host(host)
        await status_msg.edit_text(result, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Ошибка traceroute: {e}", exc_info=True)
        await status_msg.edit_text(f"Ошибка: {str(e)}")


@router.message(F.text == "Traceroute")
async def trace_button(message: Message):
    """Обработчик кнопки Traceroute"""
    await message.answer(
        "<b>Traceroute</b>\n\n"
        "Введи команду:\n"
        "<code>trace google.com</code>\n"
        "или\n"
        "<code>traceroute mephi.ru</code>\n"
        "или\n"
        "<code>tracert 8.8.8.8</code>",
        parse_mode="HTML",
    )


# ========== PORT SCAN ==========
@router.message(F.text.startswith("scan "))
async def scan_command(message: Message):
    """Обработчик команды сканирования портов"""
    logger.info(f"Port scan запрос: {message.text}")
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer(
            "Неверный формат!\n"
            "Используй: <code>scan google.com 80,443</code>\n"
            "Или: <code>scan google.com 1-100</code>",
            parse_mode="HTML",
        )
        return

    host = parts[1].strip()
    ports_arg = parts[2].strip()

    if not IP_DOMAIN_PATTERN.match(host):
        await message.answer("Неверный формат хоста!", parse_mode="HTML")
        return

    status_msg = await message.answer(f"Сканирую порты {host}...")

    try:
        from utils.port_scan import scan_ports

        result = await scan_ports(host, ports_arg)
        await status_msg.edit_text(result, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Ошибка port scan: {e}")
        await status_msg.edit_text(f"Ошибка: {str(e)}")


# ========== DNS LOOKUP ==========
@router.message(F.text.startswith("dns "))
async def dns_command(message: Message):
    """Обработчик команды DNS lookup"""
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "Неверный формат!\n"
            "Используй: <code>dns google.com</code>\n"
            "Или: <code>dns google.com A</code>",
            parse_mode="HTML",
        )
        return

    domain = parts[1].strip()
    record_type = parts[2].upper() if len(parts) > 2 else "A"

    if not IP_DOMAIN_PATTERN.match(domain):
        await message.answer("Неверный формат домена!", parse_mode="HTML")
        return

    status_msg = await message.answer(f"Получаю DNS записи для {domain}...")

    from utils.dns import dns_lookup

    result = await dns_lookup(domain, record_type)

    await status_msg.edit_text(result, parse_mode="HTML")


@router.message(F.text == "DNS Lookup")
async def dns_button(message: Message):
    """Обработчик кнопки DNS Lookup"""
    await message.answer(
        "<b>DNS Lookup</b>\n\n"
        "Введи команду:\n"
        "<code>dns google.com</code>\n\n"
        "Можно указать тип записи:\n"
        "<code>dns google.com MX</code>\n\n"
        "Доступные типы: A, AAAA, MX, NS, TXT, CNAME",
        parse_mode="HTML",
    )


# ========== WHOIS ==========
@router.message(F.text.startswith("whois "))
async def whois_command(message: Message):
    """Обработчик команды WHOIS"""
    host = message.text.split(maxsplit=1)[1].strip()

    status_msg = await message.answer(f"Получаю WHOIS информацию для {host}...")

    from utils.whois import whois_lookup

    result = await whois_lookup(host)

    await status_msg.edit_text(result, parse_mode="HTML")


@router.message(F.text == "WHOIS")
async def whois_button(message: Message):
    """Обработчик кнопки WHOIS"""
    await message.answer(
        "<b>WHOIS</b>\n\n"
        "Введи команду:\n"
        "<code>whois google.com</code>\n"
        "или\n"
        "<code>whois 8.8.8.8</code>",
        parse_mode="HTML",
    )


# ========== PORT SCAN ==========
@router.message(F.text.startswith("scan "))
async def scan_command(message: Message):
    """Обработчик команды сканирования портов"""
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer(
            "Неверный формат!\n"
            "Используй: <code>scan google.com 80,443</code>\n"
            "Или: <code>scan google.com 1-100</code>",
            parse_mode="HTML",
        )
        return

    host = parts[1].strip()
    ports_arg = parts[2].strip()

    if not IP_DOMAIN_PATTERN.match(host):
        await message.answer("Неверный формат хоста!", parse_mode="HTML")
        return

    status_msg = await message.answer(f"Сканирую порты {host}...")

    from utils.port_scan import scan_ports

    result = await scan_ports(host, ports_arg)

    await status_msg.edit_text(result, parse_mode="HTML")


@router.message(F.text == "Port Scan")
async def scan_button(message: Message):
    """Обработчик кнопки Port Scan"""
    await message.answer(
        "<b>Port Scan</b>\n\n"
        "Введи команду:\n"
        "<code>scan google.com 80,443,8080</code>\n\n"
        "Или диапазон:\n"
        "<code>scan google.com 1-1000</code>\n\n"
        "Сканирование больших диапазонов может занять время!",
        parse_mode="HTML",
    )


# ========== IP INFO ==========
@router.message(F.text.startswith("ipinfo "))
async def ipinfo_command(message: Message):
    """Обработчик команды IP Info"""
    ip = message.text.split(maxsplit=1)[1].strip()

    # Простая проверка на IP
    if not re.match(
        r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$",
        ip,
    ):
        await message.answer(
            "Неверный формат IP!\n" "Используй: <code>ipinfo 8.8.8.8</code>",
            parse_mode="HTML",
        )
        return

    status_msg = await message.answer(f"Получаю информацию по IP {ip}...")

    from utils.whois import ip_info

    result = await ip_info(ip)

    await status_msg.edit_text(result, parse_mode="HTML")


@router.message(F.text == "IP Info")
async def ipinfo_button(message: Message):
    """Обработчик кнопки IP Info"""
    await message.answer(
        "<b>IP Info</b>\n\n"
        "Введи команду:\n"
        "<code>ipinfo 8.8.8.8</code>\n\n"
        "Получишь информацию:\n"
        "Геолокации\n"
        "Провайдере\n"
        "ASN\n"
        "Типе использования",
        parse_mode="HTML",
    )
