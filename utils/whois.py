import whois
import asyncio
import requests

async def whois_lookup(domain: str) -> str:
    """
    Выполняет WHOIS запрос
    
    Args:
        domain: доменное имя или IP
    
    Returns:
        Отформатированный результат WHOIS
    """
    try:
        loop = asyncio.get_event_loop()
        w = await loop.run_in_executor(None, lambda: whois.whois(domain))
        
        result_text = f" <b>WHOIS информация для {domain}</b>\n\n"
        
        if w.domain_name:
            if isinstance(w.domain_name, list):
                result_text += f" Домен: {w.domain_name[0]}\n"
            else:
                result_text += f" Домен: {w.domain_name}\n"
        
        if w.registrar:
            result_text += f" Регистратор: {w.registrar}\n"
        
        if w.creation_date:
            date = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
            result_text += f" Дата создания: {date.strftime('%Y-%m-%d')}\n"
        
        if w.expiration_date:
            date = w.expiration_date[0] if isinstance(w.expiration_date, list) else w.expiration_date
            result_text += f" Дата истечения: {date.strftime('%Y-%m-%d')}\n"
        
        if w.name_servers:
            result_text += f"\n Name серверы:\n"
            servers = w.name_servers[:5] if isinstance(w.name_servers, list) else [w.name_servers]
            for ns in servers:
                result_text += f"  • {ns}\n"
        
        if w.status:
            result_text += f"\n Статус:\n"
            statuses = w.status[:3] if isinstance(w.status, list) else [w.status]
            for status in statuses:
                result_text += f"  • {status}\n"
        
        return result_text
        
    except Exception as e:
        return f"<b>Ошибка WHOIS запроса:</b>\n{str(e)[:200]}"


async def ip_info(ip: str) -> str:
    """
    Получает информацию об IP адресе через API
    
    Args:
        ip: IP адрес
    
    Returns:
        Отформатированная информация об IP
    """
    try:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
        )
        
        if response.status_code != 200:
            return f"<b>Не удалось получить информацию об IP {ip}</b>"
        
        data = response.json()
        
        if data.get('status') == 'fail':
            return f"<b>Ошибка:</b> {data.get('message', 'Неизвестная ошибка')}"
        
        result_text = f"<b>Информация об IP {ip}</b>\n\n"
        
        if data.get('country'):
            result_text += f"Страна: {data['country']}\n"
        
        if data.get('regionName'):
            result_text += f"Регион: {data['regionName']}\n"
        
        if data.get('city'):
            result_text += f"Город: {data['city']}\n"
        
        if data.get('zip'):
            result_text += f"Индекс: {data['zip']}\n"
        
        if data.get('lat') and data.get('lon'):
            result_text += f"Координаты: {data['lat']}, {data['lon']}\n"
        
        if data.get('isp'):
            result_text += f"\nПровайдер: {data['isp']}\n"
        
        if data.get('org'):
            result_text += f"Организация: {data['org']}\n"
        
        if data.get('as'):
            result_text += f"AS: {data['as']}\n"
        
        if data.get('timezone'):
            result_text += f"Часовой пояс: {data['timezone']}\n"
        
        return result_text
        
    except requests.Timeout:
        return f"<b>Превышено время ожидания</b>"
    except Exception as e:
        return f"<b>Ошибка:</b>\n{str(e)}"