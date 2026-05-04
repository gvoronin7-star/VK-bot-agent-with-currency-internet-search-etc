"""
Внутренние функции инструментов (без обёртки @tool).
Используются для тестирования и прямого вызова.
"""

import subprocess
import requests
from duckduckgo_search import DDGS
import os
import json
from datetime import datetime
import time

# Безопасная рабочая директория
WORKSPACE_DIR = os.path.join(os.path.dirname(__file__), "workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)

# Белый список безопасных терминальных команд
SAFE_COMMANDS = {"ls", "pwd", "echo", "cat", "whoami"}

# Глобальный файл напоминаний
REMINDERS_FILE = os.path.join(os.path.dirname(__file__), "reminders.json")

# Текущий пользователь
_CURRENT_USER = None


def set_user_context(user_id: str):
    """Установить контекст текущего пользователя."""
    global _CURRENT_USER
    _CURRENT_USER = user_id


# ---------------------- 1. Web Search ----------------------

def web_search_internal(query: str) -> str:
    """Поиск информации в интернете через DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if not results:
                return "Ничего не найдено."
            return "\n\n".join([f"{r['title']}\n{r['body']}" for r in results])
    except Exception as e:
        return f"Ошибка поиска: {str(e)}"


# ---------------------- 2. HTTP API Requests ----------------------

def http_request_internal(url: str, method: str = "GET", headers: str = "{}", body: str = "") -> str:
    """Выполнить HTTP запрос."""
    method = method.upper()
    if method not in ["GET", "POST", "HEAD"]:
        return "Поддерживаются только GET, POST, HEAD методы"
    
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
        else:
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


def file_read_internal(path: str) -> str:
    """Прочитать содержимое файла."""
    try:
        full = _safe_path(path)
        with open(full, 'r', encoding='utf-8') as f:
            return f.read()
    except PermissionError as e:
        return f"Ошибка доступа: {str(e)}"
    except Exception as e:
        return f"Ошибка чтения файла: {str(e)}"


def file_write_internal(path: str, content: str) -> str:
    """Записать содержимое в файл."""
    try:
        full = _safe_path(path)
        dir_path = os.path.dirname(full) if os.path.dirname(full) else WORKSPACE_DIR
        os.makedirs(dir_path, exist_ok=True)
        with open(full, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Файл {path} успешно записан."
    except PermissionError as e:
        return f"Ошибка доступа: {str(e)}"
    except Exception as e:
        return f"Ошибка записи файла: {str(e)}"


# ---------------------- 4. Терминальные команды ----------------------

def terminal_command_internal(command: str) -> str:
    """Выполнить безопасную команду терминала."""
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


# ---------------------- 6. Курс обычных валют ----------------------

def get_currency_rate_internal(base: str = "USD", target: str = "RUB") -> str:
    """Получить курс одной валюты к другой."""
    try:
        url = f"https://api.exchangerate.host/latest?base={base.upper()}&symbols={target.upper()}"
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


def add_reminder_internal(user_id: str, text: str, datetime_str: str) -> str:
    """Добавить напоминание для пользователя."""
    try:
        target_time = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
        timestamp = target_time.timestamp()
    except ValueError:
        return "Ошибка: неверный формат даты/времени. Используйте 'ГГГГ-ММ-ДД ЧЧ:ММ'"
    
    reminders = load_reminders()
    reminders.append({
        "user_id": str(user_id),
        "text": text,
        "timestamp": timestamp,
        "created": time.time()
    })
    save_reminders(reminders)
    return f"Напоминание установлено на {datetime_str}: {text}"


# ---------------------- 8. Погода (Open-Meteo) ----------------------

def get_weather_internal(city: str) -> str:
    """Получить текущую погоду в городе."""
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=ru"
        geo_resp = requests.get(geo_url, timeout=10).json()
        if not geo_resp.get("results"):
            return f"Город '{city}' не найден."
        
        location = geo_resp["results"][0]
        lat = location["latitude"]
        lon = location["longitude"]
        city_name = location.get("name", city)
        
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

def get_crypto_price_internal(coin: str, currency: str = "usd") -> str:
    """Получить цену криптовалюты."""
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
            return f"Криптовалюта '{coin}' не найдена."
        
        price = resp[coin_key][currency.lower()]
        return f"1 {coin_key.capitalize()} = {price} {currency.upper()}"
    except Exception as e:
        return f"Ошибка получения цены криптовалюты: {str(e)}"


# Экспорт всех внутренних функций
__all__ = [
    'web_search_internal',
    'http_request_internal',
    'file_read_internal',
    'file_write_internal',
    'terminal_command_internal',
    'get_currency_rate_internal',
    'add_reminder_internal',
    'get_weather_internal',
    'get_crypto_price_internal',
    'load_facts',
    'save_facts',
    'get_memory_file',
    'load_reminders',
    'save_reminders',
    'set_user_context',
    'WORKSPACE_DIR',
    'SAFE_COMMANDS',
    '_safe_path'
]
