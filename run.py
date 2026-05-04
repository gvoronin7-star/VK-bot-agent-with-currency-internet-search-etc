import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
import time
import threading
import json
import os
from datetime import datetime
from dotenv import load_dotenv

from agent import VKAgent

load_dotenv()

VK_TOKEN = os.getenv("VK_TOKEN")

if not VK_TOKEN:
    print("Error: VK_TOKEN not set in .env")
    exit(1)

agent = VKAgent()
REMINDERS_FILE = os.path.join(os.path.dirname(__file__), "reminders.json")


def load_reminders():
    if not os.path.exists(REMINDERS_FILE):
        return []
    try:
        with open(REMINDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []


def save_reminders(reminders):
    with open(REMINDERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(reminders, f, ensure_ascii=False, indent=2)


def send_message(user_id: int, text: str):
    try:
        vk.messages.send(
            user_id=user_id,
            message=text,
            random_id=int(time.time() * 1000)
        )
    except Exception as e:
        print(f"Failed to send message to {user_id}: {e}")


def check_reminders():
    print("Reminder monitor started...")
    sent_reminders = set()  # Отслеживаем отправленные напоминания
    
    while True:
        try:
            reminders = load_reminders()
            now = time.time()
            active_reminders = []
            
            for reminder in reminders:
                if reminder["timestamp"] <= now:
                    user_id = reminder["user_id"]
                    text = reminder["text"]
                    reminder_key = f"{user_id}:{text}:{reminder['timestamp']}"
                    
                    # Проверяем, не отправляли ли мы это напоминание уже
                    if reminder_key not in sent_reminders:
                        print(f"Sending reminder to {user_id}: {text}")
                        send_message(user_id, f"Reminder: {text}")
                        sent_reminders.add(reminder_key)
                        # Ограничиваем размер set
                        if len(sent_reminders) > 1000:
                            # Удаляем старые (первые 500)
                            to_remove = list(sent_reminders)[:500]
                            for k in to_remove:
                                sent_reminders.discard(k)
                else:
                    active_reminders.append(reminder)
            
            if len(active_reminders) != len(reminders):
                save_reminders(active_reminders)
                print(f"Sent reminders, {len(active_reminders)} remaining")
                
        except Exception as e:
            print(f"Error in reminder thread: {e}")
        
        time.sleep(60)


def main():
    global vk
    
    print("Initializing VK bot...")
    vk_session = vk_api.VkApi(token=VK_TOKEN)
    vk = vk_session.get_api()
    longpoll = VkLongPoll(vk_session)
    
    reminder_thread = threading.Thread(target=check_reminders, daemon=True)
    reminder_thread.start()
    
    # Hash-based защита от дублирования с увеличенным TTL
    import hashlib
    processed_hashes = {}
    MAX_PROCESSED = 500
    HASH_TTL = 15  # секунд - увеличено с 5 для надёжности
    
    print("Bot started and listening for messages...")
    print("Press Ctrl+C to stop")
    
    try:
        for event in longpoll.listen():
            if event.type == VkEventType.MESSAGE_NEW and not event.from_me:
                user_id = event.user_id
                message_text = event.text.strip()
                timestamp = getattr(event, 'timestamp', int(time.time()))
                
                # Создаём уникальный хэш сообщения (учитываем user_id + текст + timestamp)
                msg_key = f"{user_id}:{timestamp}:{message_text[:80]}"
                msg_hash = hashlib.md5(msg_key.encode()).hexdigest()
                
                # Очищаем старые записи каждые 10 сообщений
                now = time.time()
                if len(processed_hashes) % 10 == 0:
                    processed_hashes = {k: v for k, v in processed_hashes.items() if now - v < HASH_TTL}
                
                # Проверка на дублирование
                if msg_hash in processed_hashes:
                    print(f"Skipping duplicate message (hash: {msg_hash[:8]})")
                    continue
                
                print(f"Message from {user_id}: {message_text}")
                
                # Добавляем в обработанные
                processed_hashes[msg_hash] = now
                if len(processed_hashes) > MAX_PROCESSED:
                    # Удаляем самые старые
                    sorted_hashes = sorted(processed_hashes.items(), key=lambda x: x[1])
                    for k, _ in sorted_hashes[:MAX_PROCESSED // 2]:
                        del processed_hashes[k]
                
                if message_text.lower() == "/reset":
                    agent.clear_memory(str(user_id))
                    send_message(user_id, "History and facts cleared.")
                    continue
                
                if message_text.lower() == "/help":
                    help_text = """Bot Commands:

/reset - clear memory
/help - show this help

Examples:
- What is the weather in Moscow?
- What is the dollar exchange rate?
- Find news about AI
- How much is Bitcoin in rubles?
- Remember my favorite color is blue
- Remind me to buy bread tomorrow at 18:00

I can:
- Search the internet
- Get weather and exchange rates
- Execute safe terminal commands
- Work with files
- Remember facts
- Set reminders"""
                    send_message(user_id, help_text)
                    continue
                
                try:
                    print("Processing with agent...")
                    answer = agent.run(str(user_id), message_text)
                    send_message(user_id, answer)
                    print("Answer sent")
                except Exception as e:
                    print(f"Agent error: {e}")
                    send_message(user_id, "Sorry, internal error. Try again later.")
                    
    except KeyboardInterrupt:
        print("\nStopping bot...")
    except Exception as e:
        print(f"Critical error: {e}")


if __name__ == "__main__":
    main()
