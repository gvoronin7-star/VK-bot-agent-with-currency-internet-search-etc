"""
Упрощённые тесты для инструментов ВК-бота.
Работают напрямую с функциями без @tool обёртки.
"""

import unittest
import os
import sys
import time
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Импортируем внутренние функции (не обернутые в @tool)
from tools_internal import (
    set_user_context, load_facts, save_facts, get_memory_file,
    load_reminders, save_reminders, WORKSPACE_DIR, SAFE_COMMANDS,
    _safe_path, get_weather_internal, get_crypto_price_internal, get_currency_rate_internal,
    terminal_command_internal, file_read_internal, file_write_internal, http_request_internal
)


class TestSecuritySimple(unittest.TestCase):
    """Простые тесты безопасности."""
    
    def test_safe_commands(self):
        """Проверка белого списка команд."""
        expected = {"ls", "pwd", "echo", "cat", "whoami"}
        self.assertEqual(SAFE_COMMANDS, expected)
        print(f"\n[OK] SAFE_COMMANDS: {SAFE_COMMANDS}")
    
    def test_workspace_exists(self):
        """Проверка существования workspace."""
        self.assertTrue(os.path.exists(WORKSPACE_DIR))
        print(f"\n[OK] WORKSPACE_DIR: {WORKSPACE_DIR}")
    
    def test_path_security(self):
        """Проверка защиты путей."""
        with self.assertRaises(PermissionError):
            _safe_path("../etc/passwd")
        print("\n[OK] Path security works")


class TestMemorySimple(unittest.TestCase):
    """Простые тесты памяти."""
    
    def setUp(self):
        self.test_user_id = "simple_test_user"
    
    def test_save_load_facts(self):
        """Сохранение и загрузка фактов."""
        test_facts = {"цвет": "синий", "город": "Москва"}
        save_facts(self.test_user_id, test_facts)
        loaded = load_facts(self.test_user_id)
        self.assertEqual(loaded, test_facts)
        print("\n[OK] Facts saved and loaded")
    
    def tearDown(self):
        mem_file = get_memory_file(self.test_user_id)
        if os.path.exists(mem_file):
            os.remove(mem_file)


class TestRemindersSimple(unittest.TestCase):
    """Простые тесты напоминаний."""
    
    def setUp(self):
        self.test_user_id = "reminder_simple_test"
    
    def test_reminder_storage(self):
        """Хранение напоминаний."""
        test_reminder = {
            "user_id": self.test_user_id,
            "text": "Тест",
            "timestamp": time.time() + 3600
        }
        reminders = load_reminders()
        reminders.append(test_reminder)
        save_reminders(reminders)
        
        loaded = load_reminders()
        matching = [r for r in loaded if r["user_id"] == self.test_user_id]
        self.assertGreater(len(matching), 0)
        print("\n[OK] Reminders storage works")
    
    def tearDown(self):
        reminders = load_reminders()
        filtered = [r for r in reminders if r["user_id"] != self.test_user_id]
        save_reminders(filtered)


class TestTerminalSimple(unittest.TestCase):
    """Простые тесты терминала."""
    
    def test_ls_command(self):
        """Команда ls."""
        result = terminal_command_internal("ls")
        self.assertIsInstance(result, str)
        print(f"\n[OK] ls: {result[:100]}")
    
    def test_echo_command(self):
        """Команда echo."""
        result = terminal_command_internal("echo test")
        self.assertIn("test", result)
        print("\n[OK] echo: test")
    
    def test_blocked_command(self):
        """Заблокированная команда."""
        result = terminal_command_internal("rm -rf /")
        self.assertIn("не разрешена", result)
        print("\n[OK] rm blocked")


class TestFileSimple(unittest.TestCase):
    """Простые тесты файлов."""
    
    def setUp(self):
        self.test_file = "simple_test.txt"
        self.test_content = "Тестовое содержимое"
    
    def test_write_read(self):
        """Запись и чтение файла."""
        result = file_write_internal(self.test_file, self.test_content)
        self.assertIn("успешно", result.lower())
        
        read_content = file_read_internal(self.test_file)
        self.assertEqual(read_content.strip(), self.test_content)
        print("\n[OK] File write/read works")
    
    def tearDown(self):
        filepath = os.path.join(WORKSPACE_DIR, self.test_file)
        if os.path.exists(filepath):
            os.remove(filepath)


class TestAPIsSimple(unittest.TestCase):
    """Тесты внешних API (с таймаутом)."""
    maxDiff = None
    
    def test_currency_rate(self):
        """Курс валют."""
        result = get_currency_rate_internal("USD", "RUB")
        self.assertIsInstance(result, str)
        print(f"\n[OK] Currency: {result}")
    
    def test_crypto_price(self):
        """Цена криптовалюты."""
        result = get_crypto_price_internal("bitcoin", "usd")
        self.assertIsInstance(result, str)
        print(f"\n[OK] Crypto: {result}")
    
    def test_weather(self):
        """Погода."""
        result = get_weather_internal("Moscow")
        self.assertIsInstance(result, str)
        print(f"\n[OK] Weather: {result[:100]}")


def run_simple_tests():
    """Запуск простых тестов."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestSecuritySimple))
    suite.addTests(loader.loadTestsFromTestCase(TestMemorySimple))
    suite.addTests(loader.loadTestsFromTestCase(TestRemindersSimple))
    suite.addTests(loader.loadTestsFromTestCase(TestTerminalSimple))
    suite.addTests(loader.loadTestsFromTestCase(TestFileSimple))
    suite.addTests(loader.loadTestsFromTestCase(TestAPIsSimple))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result


if __name__ == "__main__":
    result = run_simple_tests()
    
    print("\n" + "=" * 70)
    print("ИТОГИ ПРОСТЫХ ТЕСТОВ:")
    print(f"Всего: {result.testsRun}, Успешно: {result.testsRun - len(result.failures) - len(result.errors)}, "
          f"Провалено: {len(result.failures)}, Ошибки: {len(result.errors)}")
    print("=" * 70)
