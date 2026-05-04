#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Проверка LongPoll и получение сообщений.
"""

import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from dotenv import load_dotenv
import time

load_dotenv()

VK_TOKEN = os.getenv("VK_TOKEN")

def check_longpoll():
    """Проверка LongPoll."""
    print("=" * 70)
    print("ПРОВЕРКА LONGPOLL")
    print("=" * 70)
    
    try:
        vk_session = vk_api.VkApi(token=VK_TOKEN)
        vk = vk_session.get_api()
        
        # Получаем информацию о группе
        group_info = vk.groups.getById()
        print(f"[OK] Группа: {group_info[0]['name']}")
        print(f"    ID: {group_info[0]['id']}")
        
        # Проверяем LongPoll
        longpoll = VkLongPoll(vk_session)
        print("[OK] LongPoll инициализирован")
        
        # Ждем 30 секунд сообщений
        print("\nОжидание сообщений (30 сек)...")
        print("Напиши сообщение в диалог сообщества, чтобы проверить!")
        
        start_time = time.time()
        message_count = 0
        
        while time.time() - start_time < 30:
            try:
                for event in longpoll.listen():
                    if event.type == VkEventType.MESSAGE_NEW:
                        message_count += 1
                        print(f"\n[НОВОЕ СООБЩЕНИЕ]")
                        print(f"  От: {event.user_id}")
                        print(f"  Текст: {event.text}")
                        print(f"  to_me: {event.to_me}")
                        print(f"  from_me: {event.from_me}")
                        
            except Exception as e:
                print(f"[ERROR] {e}")
                time.sleep(1)
        
        print(f"\n[ИТОГ] Получено сообщений: {message_count}")
        
    except Exception as e:
        print(f"[ERROR] Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_longpoll()
