import os
import json
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

from tools import (
    web_search, http_request, file_read, file_write, terminal_command,
    remember_fact, recall_fact, get_currency_rate, add_reminder, add_reminder_relative,
    get_weather, get_crypto_price, set_user_context, load_facts, save_facts,
    get_memory_file
)

load_dotenv()


class VKAgent:
    """AI-агент для ВК-бота с поддержкой инструментов и долговременной памяти."""
    
    def __init__(self):
        """Инициализация агента с LLM и инструментами."""
        # Инициализация ChatOpenAI через ProxyAPI
        self.llm = ChatOpenAI(
            model="gpt-4o",
            openai_api_key=os.getenv("PROXYAPI_API_KEY"),
            base_url="https://api.proxyapi.ru/openai/v1",
            temperature=0.2
        )
        
        # Список всех доступных инструментов
        self.tools = [
            web_search,
            http_request,
            file_read,
            file_write,
            terminal_command,
            remember_fact,
            recall_fact,
            get_currency_rate,
            add_reminder,
            add_reminder_relative,
            get_weather,
            get_crypto_price
        ]
        
        # Системный промпт с описанием возможностей агента
        system_prompt = """Ты — AI-помощник для ВК-бота. У тебя есть доступ к следующим инструментам:

1. web_search(query) — поиск информации в интернете через DuckDuckGo и Wikipedia
2. http_request(url, method, headers, body) — выполнение HTTP запросов (GET/POST/HEAD)
3. file_read(path), file_write(path, content) — чтение и запись файлов в workspace
4. terminal_command(command) — выполнение безопасных команд терминала (ls, pwd, echo, cat, whoami)
5. remember_fact(key, value), recall_fact(key) — сохранение и получение фактов о пользователе
6. get_currency_rate(base, target) — получение курса валют (USD, EUR, RUB и др.)
7. add_reminder(text, datetime_str) — добавление напоминания на конкретное время (формат: 'ГГГГ-ММ-ДД ЧЧ:ММ')
8. add_reminder_relative(text) — добавление напоминания с относительным временем (например, "напомни купить хлеб через 5 минут")
9. get_weather(city) — получение погоды в городе
10. get_crypto_price(coin, currency) — получение цены криптовалюты

Правила работы:
- Пользователь пишет на русском языке, отвечай на русском
- Сначала вызови нужный инструмент, затем дай ответ на основе результата
- НЕ отвечай напрямую, если можешь использовать инструмент
- Для напоминаний: 
  * "напомни через X минут/часов" — вызови add_reminder_relative с полным текстом
  * "напомни завтра/сегодня в ЧЧ:ММ" — вызови add_reminder с датой в формате 'ГГГГ-ММ-ДД ЧЧ:ММ'
- Для курсов валют используй get_currency_rate, для криптовалют — get_crypto_price
- Сохраняй важные факты о пользователе через remember_fact
- Если инструмент вернул результат — обязательно покажи его пользователю
- Если инструмент вернул ошибку или "ничего не найдено" — скажи об этом честно
- НЕ говори "не удалось найти", если инструмент вернул результаты
- Отвечай кратко и по делу, без лишних приветствий и фраз
- НЕ используй эмодзи в ответах"""
        
        # Создание промпта с поддержкой истории диалога
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Создание агента и исполнителя
        self.agent = create_openai_tools_agent(self.llm, self.tools, self.prompt)
        self.executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=False,
            handle_parsing_errors=True
        )
    
    def _load_chat_history(self, user_id: str) -> List[Dict]:
        """Загрузить историю диалога пользователя из файла."""
        path = get_memory_file(user_id)
        if not os.path.exists(path):
            return []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get("history", [])
        except:
            return []
    
    def _save_chat_history(self, user_id: str, history: List[Dict]):
        """Сохранить историю диалога пользователя в файл."""
        path = get_memory_file(user_id)
        data = {}
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except:
                pass
        data["history"] = history
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _convert_history_to_langchain(self, history: List[Dict]) -> List:
        """Преобразовать историю из JSON в сообщения LangChain."""
        messages = []
        for msg in history:
            role = msg.get('role', '')
            content = msg.get('content', '')
            if role == 'user':
                messages.append(HumanMessage(content=content))
            elif role == 'assistant':
                messages.append(AIMessage(content=content))
        return messages
    
    def clear_memory(self, user_id: str):
        """Очистить память пользователя (история и факты)."""
        path = get_memory_file(user_id)
        if os.path.exists(path):
            os.remove(path)
    
    def run(self, user_id: str, message: str) -> str:
        """
        Обработать сообщение пользователя и вернуть ответ агента.
        
        Args:
            user_id: ID пользователя ВКонтакте
            message: Текст сообщения
            
        Returns:
            Ответ агента
        """
        # Устанавливаем контекст пользователя для инструментов памяти
        set_user_context(str(user_id))
        
        # Загружаем историю диалога
        history_dict = self._load_chat_history(user_id)
        langchain_history = self._convert_history_to_langchain(history_dict)
        
        # Запускаем агента с обработкой
        try:
            result = self.executor.invoke({
                "input": message,
                "chat_history": langchain_history,
            })
            output = result["output"]
            # Убираем эмодзи из ответа (проблема с кодировкой в Windows)
            output = ''.join(c for c in output if ord(c) < 128 or c not in '\U0001f600-\U0001f64f\U0001f300-\U0001f5ff\U0001f680-\U0001f6ff\U0001f1e0-\U0001f1ff')
        except Exception as e:
            output = f"Извините, произошла ошибка при обработке запроса: {str(e)}"
        
        # Сохраняем новую пару сообщений в историю
        history_dict.append({"role": "user", "content": message})
        history_dict.append({"role": "assistant", "content": output})
        
        # Ограничиваем историю (последние 50 сообщений)
        if len(history_dict) > 50:
            history_dict = history_dict[-50:]
        
        self._save_chat_history(user_id, history_dict)
        
        return output
