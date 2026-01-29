import dns.resolver
import asyncio

async def dns_lookup(domain: str, record_type: str = "A") -> str:
    """
    Выполняет DNS lookup
    
    Args:
        domain: доменное имя
        record_type: тип записи (A, AAAA, MX, NS, TXT, CNAME)
    
    Returns:
        Отформатированный результат DNS запроса
    """
    try:
        loop = asyncio.get_event_loop()
        
        resolver = dns.resolver.Resolver()
        resolver.timeout = 5
        resolver.lifetime = 5
        
        result = await loop.run_in_executor(
            None,
            lambda: resolver.resolve(domain, record_type)
        )
        
        records = []
        for rdata in result:
            if record_type == "MX":
                records.append(f"{rdata.preference} {rdata.exchange}")
            elif record_type == "TXT":
                records.append(f"{rdata.to_text()}")
            else:
                records.append(str(rdata))
        
        if not records:
            return f"<b>Записи типа {record_type} не найдены для {domain}</b>"
        
        result_text = f"<b>DNS записи для {domain}</b>\n"
        result_text += f"Тип: {record_type}\n\n"
        
        for i, record in enumerate(records[:10], 1):
            result_text += f"{i}. <code>{record}</code>\n"
        
        if len(records) > 10:
            result_text += f"\n... и ещё {len(records) - 10} записей"
        
        return result_text
        
    except dns.resolver.NXDOMAIN:
        return f"<b>Домен {domain} не существует</b>"
    except dns.resolver.NoAnswer:
        return f"<b>Нет записей типа {record_type} для {domain}</b>"
    except dns.resolver.Timeout:
        return f"<b>Превышено время ожидания при запросе {domain}</b>"
    except Exception as e:
        return f"<b>Ошибка DNS запроса:</b>\n{str(e)}"