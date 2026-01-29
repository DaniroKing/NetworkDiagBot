import socket
import asyncio
import logging

logger = logging.getLogger(__name__)

async def scan_ports(host: str, ports_arg: str) -> str:
    """
    Сканирует порты хоста
    Args:
        host: IP или домен
        ports_arg: порты в формате "80,443" или "1-100"
    Returns:
        Результат сканирования
    """
    try:
        # Парсим порты
        ports = []
        if '-' in ports_arg:
            parts = ports_arg.split('-')
            if len(parts) != 2:
                return "<b>Неверный формат диапазона!</b>\nИспользуй: 1-100"
            start, end = map(int, parts)
            if end - start > 1000:
                return "<b>Слишком большой диапазон!</b>\nМаксимум 1000 портов."
            if start < 1 or end > 65535:
                return "<b>Порты должны быть в диапазоне 1-65535</b>"
            ports = list(range(start, end + 1))
        else:
            try:
                ports = [int(p.strip()) for p in ports_arg.split(',')]
            except ValueError:
                return "<b>Неверный формат портов!</b>\nИспользуй: 80,443 или 1-100"
        
        if len(ports) > 100:
            return f"<b>Слишком много портов!</b>\nМаксимум 100 портов за раз.\nУ вас: {len(ports)}"
        
        logger.info(f"Сканирование {host}, портов: {len(ports)}")
        
        # Резолвим хост в IP
        try:
            loop = asyncio.get_event_loop()
            ip = await loop.run_in_executor(None, socket.gethostbyname, host)
            logger.info(f"Хост {host} -> IP {ip}")
        except socket.gaierror:
            return f"<b>Не удалось разрешить хост {host}</b>"
        
        # Сканируем порты
        open_ports = []
        
        async def check_port(port):
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=2
                )
                writer.close()
                await writer.wait_closed()
                logger.info(f"Порт {port} открыт")
                return port
            except:
                return None
        
        tasks = [check_port(port) for port in ports]
        results = await asyncio.gather(*tasks)
        
        open_ports = [port for port in results if port is not None]
        
        if not open_ports:
            return f"<b>Результаты сканирования {host}</b>\n\n❌ Открытых портов не найдено среди проверенных"
        
        # Словарь известных портов
        known_ports = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
            53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
            443: "HTTPS", 445: "SMB", 3306: "MySQL", 3389: "RDP",
            5432: "PostgreSQL", 6379: "Redis", 8080: "HTTP-Alt",
            27017: "MongoDB", 5000: "Flask", 8000: "Django"
        }
        
        result_text = f"<b>Результаты сканирования {host}</b>\n"
        result_text += f"IP: {ip}\n\n"
        result_text += f"Проверено портов: {len(ports)}\n"
        result_text += f"Открытых портов: {len(open_ports)}\n\n"
        result_text += "<b>Открытые порты:</b>\n"
        
        for port in sorted(open_ports):
            service = known_ports.get(port, "Unknown")
            result_text += f"  • {port} - {service}\n"
        
        return result_text
        
    except ValueError as e:
        return f"<b>Неверный формат портов!</b>\nИспользуй: 80,443 или 1-100\nОшибка: {str(e)}"
    except Exception as e:
        logger.error(f"Ошибка сканирования: {e}")
        import traceback
        error_details = traceback.format_exc()
        return f"<b>Ошибка сканирования:</b>\n{str(e)}\n\n<code>{error_details[:200]}</code>"