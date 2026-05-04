#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Проверка прав токена.
"""

import vk_api
from dotenv import load_dotenv
import os

load_dotenv()

VK_TOKEN = os.getenv("VK_TOKEN")

def check_token():
    """Проверить права токена."""
    print("=" * 70)
    print("ПРОВЕРКА ПРАВ ТОКЕНА")
    print("=" * 70)
    
    try:
        vk_session = vk_api.VkApi(token=VK_TOKEN)
        vk = vk_session.get_api()
        
        # Проверяем доступ к сообщениям
        convs = vk.messages.getConversations(count=1)
        print(f"[OK] Сообщения: доступ есть")
        print(f"    Всего диалогов: {convs['count']}")
        
        # Проверяем группы
        groups = vk.groups.get()
        print(f"[OK] Группы: {groups['count']}")
        
        if groups['count'] > 0:
            for g in groups['items'][:3]:
                print(f"    - {g.get('name', 'N/A')} (ID: {g['id']})")
        
        print("\n[OK] Токен работает корректно!")
        print("\nДля тестирования:")
        print("1. Откройте сообщество ВКонтакте")
        print("2. Напишите сообщение в диалог сообщества")
        print("3. Бот автоматически ответит")
        
    except Exception as e:
        print(f"[ERROR] Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_token()
