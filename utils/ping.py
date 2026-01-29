import html
from pythonping import ping as py_ping
import asyncio
import subprocess
import platform
import logging

logger = logging.getLogger(__name__)

async def ping_host(host: str, count: int = 4) -> str:
    """
    Выполняет ping хоста
    
    Args:
        host: IP-адрес или домен
        count: количество пакетов
    
    Returns:
        Отформатированный результат ping
    """
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, 
            lambda: py_ping(host, count=count, timeout=2)
        )
        
        response_times = [r.time_elapsed_ms for r in result if r.success]
        
        if not response_times:
            return f"<b>Хост {host} недоступен</b>"
        
        avg_time = sum(response_times) / len(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        packet_loss = ((count - len(response_times)) / count) * 100
        
        result_text = (
            f"<b>Результаты ping для {host}:</b>\n\n"
            f"Отправлено пакетов: {count}\n"
            f"Получено ответов: {len(response_times)}\n"
            f"Потеряно: {packet_loss:.0f}%\n\n"
            f"<b>Время отклика:</b>\n"
            f"  Минимальное: {min_time:.2f} мс\n"
            f"  Максимальное: {max_time:.2f} мс\n"
            f"  Среднее: {avg_time:.2f} мс"
        )
        
        return result_text
        
    except Exception as e:
        return f"<b>Ошибка при выполнении ping:</b>\n{str(e)}"


async def traceroute_host(host: str, max_hops: int = 15) -> str:
    """
    Выполняет traceroute к хосту
    
    Args:
        host: IP-адрес или домен
        max_hops: максимальное количество хопов
    
    Returns:
        Отформатированный результат traceroute
    """
    try:
        system = platform.system()
        logger.info(f"Запуск traceroute для {host} на системе {system}")
        
        if system == "Windows":
            cmd = ["tracert", "-h", str(max_hops), "-w", "500", host]
        else:
            cmd = ["traceroute", "-m", str(max_hops), "-w", "1", host]
        
        logger.info(f"Команда: {' '.join(cmd)}")
        
        loop = asyncio.get_event_loop()
        
        # Запускаем процесс
        process = await loop.run_in_executor(
            None,
            lambda: subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=40,
                encoding='cp866' if system == "Windows" else 'utf-8',
                errors='ignore'  # Игнорируем ошибки кодировки
            )
        )
        
        logger.info(f"Код возврата: {process.returncode}")
        
        output = process.stdout
        stderr = process.stderr
        
        if stderr:
            logger.warning(f"stderr: {stderr[:200]}")
        
        if not output or len(output.strip()) == 0:
            if stderr:
                error_text = html.escape(stderr[:300])
                return f"<b>Ошибка traceroute:</b>\n<pre>{error_text}</pre>"
            return f"<b>Не удалось выполнить traceroute до {host}</b>"
        
        logger.info(f"Получен вывод длиной {len(output)} символов")
        
        lines = output.split('\n')
        
        # Берём только строки с хопами
        result_lines = []
        hop_count = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Пропускаем заголовки (русские и английские)
            lower_line = line.lower()
            if any(keyword in lower_line for keyword in [
                'трассировка', 'tracing', 'route', 'максимальное', 'maximum', 
                'over a', 'через', 'hops:'
            ]):
                continue
            
            # Строки с хопами обычно начинаются с числа и пробела
            if line and len(line) > 1 and line[0].isdigit() and (line[1].isdigit() or line[1] == ' '):
                hop_count += 1
                if hop_count <= 15:
                    # Экранируем HTML и обрезаем
                    clean_line = html.escape(line[:120])
                    result_lines.append(clean_line)
        
        logger.info(f"Найдено хопов: {hop_count}")
        
        if not result_lines:
            # Показываем первые 10 строк для отладки
            debug_lines = [html.escape(l[:100]) for l in lines[:10] if l.strip()]
            debug_output = '\n'.join(debug_lines)
            return (
                f"<b>Не удалось распарсить результат traceroute</b>\n\n"
                f"Первые строки вывода:\n<pre>{debug_output}</pre>"
            )
        
        result_text = f"🗺 <b>Traceroute до {host}:</b>\n\n<pre>"
        result_text += '\n'.join(result_lines)
        result_text += "</pre>"
        
        if hop_count > 15:
            result_text += f"\n\n... и ещё {hop_count - 15} хопов"
        
        return result_text
        
    except subprocess.TimeoutExpired:
        logger.error(f"Timeout при traceroute до {host}")
        return f"<b>Превышено время ожидания при traceroute до {host}</b>\n\nПопробуй хост поближе или проверь соединение."
    except FileNotFoundError:
        logger.error("Команда traceroute/tracert не найдена")
        return f"<b>Команда traceroute не найдена в системе</b>\n\nУбедись, что tracert доступен в командной строке."
    except Exception as e:
        logger.error(f"Ошибка traceroute: {e}", exc_info=True)
        import traceback
        error_details = html.escape(traceback.format_exc()[:400])
        return f"<b>Ошибка:</b>\n<pre>{html.escape(str(e))}</pre>\n\nДетали:\n<pre>{error_details}</pre>"