import subprocess
import requests
from langchain.tools import tool

# Попробовать новый пакет ddgs, если не доступен - fallback на duckduckgo_search
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

import os
import json
import re
from datetime import datetime, timedelta
import time

# Безопасная рабочая директория
WORKSPACE_DIR = os.path.join(os.path.dirname(__file__), "workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)

# Белый список безопасных терминальных команд
SAFE_COMMANDS = {"ls", "pwd", "echo", "cat", "whoami"}

# Глобальный файл напоминаний (путь)
REMINDERS_FILE = os.path.join(os.path.dirname(__file__), "reminders.json")

# Текущий пользователь (устанавливается перед вызовом агента)
_CURRENT_USER = None

def set_user_context(user_id: str):
    """Установить контекст текущего пользователя для инструментов памяти."""
    global _CURRENT_USER
    _CURRENT_USER = user_id

# ---------------------- 1. Web Search ----------------------

@tool
def web_search(query: str) -> str:
    """Поиск информации в интернете через DuckDuckGo и Wikipedia.
    Вход: поисковый запрос (строка)."""
    import random
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            # Случайная задержка для избежания капчи (1.5-4 секунды)
            delay = 1.5 + attempt * 1.5 + random.uniform(0, 1)
            if attempt > 0:
                time.sleep(delay)
            
            # Пробуем сначала DuckDuckGo
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=3))
                
                # Если DDGS не дал результатов, пробуем Wikipedia
                if not results:
                    wiki_url = f"https://ru.wikipedia.org/api/rest_v1/page/search/summary/{query}"
                    resp = requests.get(wiki_url, timeout=10)
                    if resp.status_code == 200:
                        wiki_data = resp.json()
                        if 'items' in wiki_data and wiki_data['items']:
                            results = []
                            for item in wiki_data['items'][:3]:
                                results.append({
                                    'title': item.get('title', ''),
                                    'body': item.get('excerpt', '')[:200],
                                    'href': f"https://ru.wikipedia.org/wiki/{item.get('title', '').replace(' ', '_')}"
                                })
                
                if not results:
                    return "Ничего не найдено. Попробуйте переформулировать запрос."
                
                # Форматируем результаты
                formatted = []
                for i, r in enumerate(results, 1):
                    title = r.get('title', 'Без названия')
                    body = r.get('body', '')[:200]
                    href = r.get('href', '')
                    formatted.append(f"{i}. {title}\n   {body}...\n   {href}")
                
                return "Результаты поиска:\n\n" + "\n\n".join(formatted)
                
        except Exception as e:
            error_msg = str(e)
            if attempt < max_retries - 1:
                # Пробуем ещё раз
                time.sleep(2)
                continue
            
            if "captcha" in error_msg.lower() or "CAPTCHA" in error_msg or "429" in error_msg:
                return "К сожалению, сервис поиска временно недоступен из-за ограничений. Попробуйте позже или уточните запрос."
            return f"Ошибка поиска: {str(e)}. Попробуйте позже."
    
    return "К сожалению, не удалось выполнить поиск после нескольких попыток. Попробуйте позже."

# ---------------------- 2. HTTP API Requests ----------------------

@tool
def http_request(url: str, method: str = "GET", headers: str = "{}", body: str = "") -> str:
    """Выполнить HTTP запрос.
    Вход: url (строка), method (GET/POST/HEAD), headers (JSON строка), body (тело запроса)."""
    method = method.upper()
    if method not in ["GET", "POST", "HEAD"]:
        return "Поддерживаются только GET, POST, HEAD методы"
    
    # Валидация URL
    if not url.startswith(("http://", "https://")):
        return "Ошибка: URL должен начинаться с http:// или https://"
    
    try:
        headers_dict = json.loads(headers) if headers else {}
    except json.JSONDecodeError:
        return "Ошибка: headers должен быть валидным JSON"
    
    try:
        if method == "GET":
            resp = requests.get(url, headers=headers_dict, timeout=10)
        elif method == "HEAD":
            resp = requests.head(url, headers=headers_dict, timeout=10)
        else:  # POST
            resp = requests.post(url, headers=headers_dict, data=body, timeout=10)
        return f"Статус: {resp.status_code}\nОтвет: {resp.text[:1000]}"
    except Exception as e:
        return f"Ошибка запроса: {str(e)}"

# ---------------------- 3. Файловая система ----------------------

def _safe_path(path: str) -> str:
    """Проверить, что путь находится внутри WORKSPACE_DIR."""
    full = os.path.abspath(os.path.join(WORKSPACE_DIR, path))
    workspace_abs = os.path.abspath(WORKSPACE_DIR)
    if not full.startswith(workspace_abs):
        raise PermissionError("Доступ запрещён за пределы workspace директории")
    return full

@tool
def file_read(path: str) -> str:
    """Прочитать содержимое файла.
    Вход: path — относительный путь внутри workspace."""
    try:
        full = _safe_path(path)
        with open(full, 'r', encoding='utf-8') as f:
            return f.read()
    except PermissionError as e:
        return f"Ошибка доступа: {str(e)}"
    except Exception as e:
        return f"Ошибка чтения файла: {str(e)}"

@tool
def file_write(path: str, content: str) -> str:
    """Записать содержимое в файл.
    Вход: path — относительный путь внутри workspace, content — текст для записи."""
    try:
        full = _safe_path(path)
        os.makedirs(os.path.dirname(full) if os.path.dirname(full) else WORKSPACE_DIR, exist_ok=True)
        with open(full, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Файл {path} успешно записан."
    except PermissionError as e:
        return f"Ошибка доступа: {str(e)}"
    except Exception as e:
        return f"Ошибка записи файла: {str(e)}"

# ---------------------- 4. Терминальные команды ----------------------

@tool
def terminal_command(command: str) -> str:
    """Выполнить безопасную команду терминала.
    Вход: command — команда для выполнения.
    Разрешены только: ls, pwd, echo, cat, whoami."""
    cmd_parts = command.strip().split()
    if not cmd_parts:
        return "Пустая команда"
    
    cmd = cmd_parts[0]
    if cmd not in SAFE_COMMANDS:
        return f"Команда '{cmd}' не разрешена. Разрешены только: {', '.join(SAFE_COMMANDS)}"
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=5,
            cwd=WORKSPACE_DIR
        )
        output = result.stdout
        if result.stderr:
            output += f"\nstderr:\n{result.stderr}"
        return output if output else "Команда выполнена без вывода"
    except subprocess.TimeoutExpired:
        return "Ошибка: команда превысила время выполнения (5 сек)"
    except Exception as e:
        return f"Ошибка выполнения команды: {str(e)}"

# ---------------------- 5. Память (факты) ----------------------

def get_memory_file(user_id: str) -> str:
    """Получить путь к файлу памяти пользователя."""
    return os.path.join(os.path.dirname(__file__), f"memory_{user_id}.json")

def load_facts(user_id: str) -> dict:
    """Загрузить факты пользователя из файла."""
    path = get_memory_file(user_id)
    if not os.path.exists(path):
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get("facts", {})
    except:
        return {}

def save_facts(user_id: str, facts: dict):
    """Сохранить факты пользователя в файл."""
    path = get_memory_file(user_id)
    data = {}
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except:
            pass
    data["facts"] = facts
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@tool
def remember_fact(key: str, value: str) -> str:
    """Сохранить факт в долговременную память пользователя.
    Вход: key — название факта, value — значение факта."""
    user_id = _CURRENT_USER
    if not user_id:
        return "Ошибка: контекст пользователя не установлен"
    
    facts = load_facts(user_id)
    facts[key] = value
    save_facts(user_id, facts)
    return f"Факт '{key}' успешно сохранён."

@tool
def recall_fact(key: str) -> str:
    """Вспомнить сохранённый факт.
    Вход: key — название факта."""
    user_id = _CURRENT_USER
    if not user_id:
        return "Ошибка: контекст пользователя не установлен"
    
    facts = load_facts(user_id)
    if key in facts:
        return f"Факт '{key}': {facts[key]}"
    return f"Факт '{key}' не найден."

# ---------------------- 6. Курс обычных валют ----------------------

@tool
def get_currency_rate(base: str = "USD", target: str = "RUB") -> str:
    """Получить курс одной валюты к другой.
    Вход: base — базовая валюта (например, USD), target — целевая валюта (например, RUB)."""
    try:
        # Используем API ЦБ РФ для RUB (поддерживает USD и EUR)
        if target.upper() == "RUB":
            url = "https://www.cbr-xml-daily.ru/daily_json.js"
            resp = requests.get(url, timeout=10)
            data = resp.json()
            
            if base.upper() == "USD" and "USD" in data["Valute"]:
                rate = data["Valute"]["USD"]["Value"]
                return f"1 USD = {rate} RUB"
            elif base.upper() == "EUR" and "EUR" in data["Valute"]:
                rate = data["Valute"]["EUR"]["Value"]
                return f"1 EUR = {rate} RUB"
            else:
                return f"Поддерживаются только USD и EUR к RUB"
        else:
            # Для других валют используем frankfurter
            url = f"https://api.frankfurter.app/latest?from={base.upper()}&to={target.upper()}"
            resp = requests.get(url, timeout=10)
            data = resp.json()
            if "rates" not in data or target.upper() not in data["rates"]:
                return f"Не удалось получить курс для {base.upper()} -> {target.upper()}"
            rate = data["rates"][target.upper()]
            return f"1 {base.upper()} = {rate} {target.upper()}"
    except Exception as e:
        return f"Ошибка получения курса валют: {str(e)}"

# ---------------------- 7. Напоминания ----------------------

def load_reminders() -> list:
    """Загрузить список напоминаний из файла."""
    if not os.path.exists(REMINDERS_FILE):
        return []
    try:
        with open(REMINDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_reminders(reminders: list):
    """Сохранить список напоминаний в файл."""
    with open(REMINDERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(reminders, f, ensure_ascii=False, indent=2)

def parse_relative_time(text: str) -> tuple:
    """Парсинг относительного времени (через X минут/часов)."""
    text_lower = text.lower()
    
    # Паттерны
    patterns = [
        (r'через\s+(\d+)\s*(минут?|мин)', 'minutes'),
        (r'через\s+(\d+)\s*(часов?|час|ч)', 'hours'),
        (r'через\s+(\d+)\s*(дней?|день)', 'days'),
    ]
    
    for pattern, unit in patterns:
        match = re.search(pattern, text_lower)
        if match:
            value = int(match.group(1))
            now = datetime.now()
            if unit == 'minutes':
                target_time = now + timedelta(minutes=value)
            elif unit == 'hours':
                target_time = now + timedelta(hours=value)
            else:
                target_time = now + timedelta(days=value)
            
            # Извлекаем текст напоминания
            reminder_text = re.sub(r'напомни\s+', '', text)
            reminder_text = re.sub(pattern, '', reminder_text, flags=re.IGNORECASE)
            reminder_text = reminder_text.strip().rstrip('!?.,')
            if not reminder_text:
                reminder_text = "Напоминание"
            
            return reminder_text, target_time
    
    return None, None

@tool
def add_reminder_relative(text: str) -> str:
    """Добавить напоминание с относительным временем.
    
    Вход: полный текст запроса, например "напомни купить хлеб через 5 минут"
    
    Поддерживает:
    - "через X минут"
    - "через X часов"
    - "через X дней"
    """
    user_id = _CURRENT_USER
    if not user_id:
        return "Ошибка: пользователь не определен."
    
    reminder_text, target_time = parse_relative_time(text)
    if not reminder_text or not target_time:
        return "Не удалось распознать время. Используйте формат: 'напомни [что] через [сколько] минут/часов'"
    
    timestamp = target_time.timestamp()
    
    reminders = load_reminders()
    reminders.append({
        "user_id": str(user_id),
        "text": reminder_text,
        "timestamp": timestamp,
        "created": time.time()
    })
    save_reminders(reminders)
    
    # Форматируем ответ
    now = datetime.now()
    delta = target_time - now
    if delta.total_seconds() < 3600:
        minutes = int(delta.total_seconds() / 60)
        return f"Готово! Я напомню тебе про '{reminder_text}' через {minutes} минут(ы)."
    elif delta.total_seconds() < 86400:
        hours = int(delta.total_seconds() / 3600)
        return f"Готово! Я напомню тебе про '{reminder_text}' через {hours} часов."
    else:
        days = int(delta.total_seconds() / 86400)
        return f"Готово! Я напомню тебе про '{reminder_text}' через {days} дней."

@tool
def add_reminder(text: str, datetime_str: str) -> str:
    """Добавить напоминание.
    
    Вход: 
        text — текст напоминания
        datetime_str — время в формате 'ГГГГ-ММ-ДД ЧЧ:ММ' (например, '2025-01-15 18:30')
    """
    user_id = _CURRENT_USER
    if not user_id:
        return "Ошибка: пользователь не определен. Попробуйте снова."
    
    try:
        target_time = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
        timestamp = target_time.timestamp()
    except ValueError:
        return "Ошибка: неверный формат даты/времени. Используйте 'ГГГГ-ММ-ДД ЧЧ:ММ' (например, '2025-01-15 18:30')"
    
    reminders = load_reminders()
    reminders.append({
        "user_id": str(user_id),
        "text": text,
        "timestamp": timestamp,
        "created": time.time()
    })
    save_reminders(reminders)
    
    # Вычисляем, когда будет напоминание
    now = datetime.now()
    delta = target_time - now
    if delta.total_seconds() < 3600:  # Меньше часа
        minutes = int(delta.total_seconds() / 60)
        return f"Напоминание установлено на {target_time.strftime('%H:%M')}: {text} (через {minutes} минут)"
    else:
        return f"Напоминание установлено на {target_time.strftime('%d.%m.%Y %H:%M')}: {text}"

# ---------------------- 8. Погода (Open-Meteo) ----------------------

@tool
def get_weather(city: str) -> str:
    """Получить текущую погоду в городе.
    Вход: city — название города на английском или русском."""
    try:
        # Гекодинг города
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=ru"
        geo_resp = requests.get(geo_url, timeout=10).json()
        if not geo_resp.get("results"):
            return f"Город '{city}' не найден."
        
        location = geo_resp["results"][0]
        lat = location["latitude"]
        lon = location["longitude"]
        city_name = location.get("name", city)
        
        # Получение погоды
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        weather_data = requests.get(weather_url, timeout=10).json()
        weather = weather_data["current_weather"]
        
        temp = weather["temperature"]
        wind = weather["windspeed"]
        wind_dir = weather.get("winddirection", "неизвестно")
        
        return f"Погода в {city_name}:\nТемпература: {temp}C\nВетер: {wind} км/ч (направление: {wind_dir}°)"
    except Exception as e:
        return f"Ошибка получения погоды: {str(e)}"

# ---------------------- 9. Криптовалюта (CoinGecko) ----------------------

@tool
def get_crypto_price(coin: str, currency: str = "usd") -> str:
    """Получить цену криптовалюты.
    Вход: coin — название криптовалюты (bitcoin, ethereum, и т.д.), currency — валюта (usd, rub, eur)."""
    # Маппинг популярных названий
    coin_map = {
        "биткоин": "bitcoin",
        "btc": "bitcoin",
        "bitcoin": "bitcoin",
        "эфириум": "ethereum",
        "eth": "ethereum",
        "ethereum": "ethereum",
        "tether": "tether",
        "usdt": "tether",
        "bnb": "binancecoin",
        "solana": "solana",
        "xrp": "ripple",
        "dogecoin": "dogecoin"
    }
    
    coin_key = coin_map.get(coin.lower(), coin.lower())
    
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_key}&vs_currencies={currency.lower()}"
        resp = requests.get(url, timeout=10).json()
        
        if coin_key not in resp:
            return f"Криптовалюта '{coin}' не найдена. Попробуйте другие названия: bitcoin, ethereum, tether, solana, xrp, dogecoin"
        
        price = resp[coin_key][currency.lower()]
        return f"1 {coin_key.capitalize()} = {price} {currency.upper()}"
    except Exception as e:
        return f"Ошибка получения цены криптовалюты: {str(e)}"

# Экспорт всех инструментов
__all__ = [
    'web_search', 'http_request', 'file_read', 'file_write', 'terminal_command',
    'remember_fact', 'recall_fact', 'get_currency_rate', 'add_reminder', 'add_reminder_relative',
    'get_weather', 'get_crypto_price', 'set_user_context', 'load_facts', 'save_facts',
    'get_memory_file', 'load_reminders', 'save_reminders', 'WORKSPACE_DIR', 'SAFE_COMMANDS'
]
