"""
РњРѕРґСѓР»СЊ С‚РµСЃС‚РёСЂРѕРІР°РЅРёСЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚РѕРІ Р’Рљ-Р±РѕС‚Р°.
РўРµСЃС‚РёСЂСѓРµС‚ РІСЃРµ 9 РёРЅСЃС‚СЂСѓРјРµРЅС‚РѕРІ: web_search, http_request, file_io, terminal, memory,
currency, reminders, weather, crypto.
"""

import unittest
import os
import json
import sys
import time

# Р”РѕР±Р°РІР»СЏРµРј СЂРѕРґРёС‚РµР»СЊСЃРєСѓСЋ РґРёСЂРµРєС‚РѕСЂРёСЋ РІ РїСѓС‚СЊ
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import (
    web_search, http_request, file_read, file_write, terminal_command,
    remember_fact, recall_fact, get_currency_rate, add_reminder,
    get_weather, get_crypto_price,
    set_user_context, load_facts, save_facts, get_memory_file,
    load_reminders, save_reminders, WORKSPACE_DIR, SAFE_COMMANDS
)


class TestWebSearch(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° web_search."""
    
    def test_search_basic(self):
        """Р‘Р°Р·РѕРІС‹Р№ РїРѕРёСЃРє РёРЅС„РѕСЂРјР°С†РёРё."""
        result = web_search("Python РїСЂРѕРіСЂР°РјРјРёСЂРѕРІР°РЅРёРµ")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)
        print(f"\n[OK] web_search СЂРµР·СѓР»СЊС‚Р°С‚:\n{result[:200]}...")
    
    def test_search_empty_result(self):
        """РџРѕРёСЃРє СЃ РѕС‡РµРЅСЊ СЃРїРµС†РёС„РёС‡РЅС‹Рј Р·Р°РїСЂРѕСЃРѕРј."""
        result = web_search("xzvbmqw 12345 РЅРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰Р°СЏ СЃС‚СЂР°РЅРёС†Р°")
        self.assertIsInstance(result, str)
        print(f"\n[OK] web_search (РїСѓСЃС‚РѕР№ СЂРµР·СѓР»СЊС‚Р°С‚): {result}")
    
    def test_search_russian(self):
        """РџРѕРёСЃРє РЅР° СЂСѓСЃСЃРєРѕРј СЏР·С‹РєРµ."""
        result = web_search("РїРѕРіРѕРґР° СЃРµРіРѕРґРЅСЏ РњРѕСЃРєРІР°")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)
        print(f"\n[OK] web_search (СЂСѓСЃСЃРєРёР№):\n{result[:200]}...")


class TestHTTPRequest(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° http_request."""
    
    def test_http_get_valid(self):
        """GET Р·Р°РїСЂРѕСЃ Рє РїСѓР±Р»РёС‡РЅРѕРјСѓ API."""
        result = http_request(
            url="https://jsonplaceholder.typicode.com/posts/1",
            method="GET"
        )
        self.assertIsInstance(result, str)
        self.assertIn("СЃС‚Р°С‚СѓСЃ", result.lower())
        print(f"\nвњ… http_request GET:\n{result}")
    
    def test_http_get_invalid_url(self):
        """GET Р·Р°РїСЂРѕСЃ СЃ РЅРµРІР°Р»РёРґРЅС‹Рј URL."""
        result = http_request(
            url="not-a-url",
            method="GET"
        )
        self.assertIn("РѕС€РёР±РєР°", result.lower())
        print(f"\nвњ… http_request (РЅРµРІР°Р»РёРґРЅС‹Р№ URL): {result}")
    
    def test_http_unsupported_method(self):
        """РџРѕРґРґРµСЂР¶РєР° С‚РѕР»СЊРєРѕ GET/POST/HEAD."""
        result = http_request(
            url="https://example.com",
            method="DELETE"
        )
        self.assertIn("РїРѕРґРґРµСЂР¶РёРІР°СЋС‚СЃСЏ", result.lower())
        print(f"\nвњ… http_request (РЅРµРїРѕРґРґРµСЂР¶РёРІР°РµРјС‹Р№ РјРµС‚РѕРґ): {result}")
    
    def test_http_invalid_headers(self):
        """Р’Р°Р»РёРґР°С†РёСЏ JSON РІ headers."""
        result = http_request(
            url="https://example.com",
            method="GET",
            headers="invalid json"
        )
        self.assertIn("РѕС€РёР±РєР°", result.lower())
        print(f"\nвњ… http_request (РЅРµРІР°Р»РёРґРЅС‹Рµ headers): {result}")


class TestFileSystem(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚РѕРІ file_read Рё file_write."""
    
    def setUp(self):
        """РџРѕРґРіРѕС‚РѕРІРєР° С‚РµСЃС‚РѕРІРѕРіРѕ С„Р°Р№Р»Р°."""
        self.test_filename = "test_file.txt"
        self.test_content = "РўРµСЃС‚РѕРІРѕРµ СЃРѕРґРµСЂР¶РёРјРѕРµ С„Р°Р№Р»Р° РґР»СЏ РїСЂРѕРІРµСЂРєРё СЂР°Р±РѕС‚С‹ Р’Рљ-Р±РѕС‚Р°.\nРўРµСЃС‚ в„–1: СѓСЃРїРµС€РЅРѕ!"
    
    def test_file_write(self):
        """Р—Р°РїРёСЃСЊ С„Р°Р№Р»Р° РІ workspace."""
        result = file_write(self.test_filename, self.test_content)
        self.assertIn("СѓСЃРїРµС€РЅРѕ", result.lower())
        print(f"\nвњ… file_write: {result}")
    
    def test_file_read(self):
        """Р§С‚РµРЅРёРµ С„Р°Р№Р»Р° РёР· workspace."""
        # РЎРЅР°С‡Р°Р»Р° Р·Р°РїРёСЃС‹РІР°РµРј
        file_write(self.test_filename, self.test_content)
        # Р—Р°С‚РµРј С‡РёС‚Р°РµРј
        result = file_read(self.test_filename)
        self.assertEqual(result.strip(), self.test_content.strip())
        print(f"\nвњ… file_read: {result}")
    
    def test_file_security(self):
        """Р‘РµР·РѕРїР°СЃРЅРѕСЃС‚СЊ: РґРѕСЃС‚СѓРї С‚РѕР»СЊРєРѕ Рє workspace."""
        result = file_read("../secret.txt")
        self.assertIn("РґРѕСЃС‚СѓРї Р·Р°РїСЂРµС‰С‘РЅ", result.lower())
        print(f"\nвњ… file_security (Р·Р°С‰РёС‚Р° РѕС‚ РІС‹С…РѕРґР° Р·Р° workspace): {result}")
    
    def tearDown(self):
        """РћС‡РёСЃС‚РєР° С‚РµСЃС‚РѕРІРѕРіРѕ С„Р°Р№Р»Р°."""
        filepath = os.path.join(WORKSPACE_DIR, self.test_filename)
        if os.path.exists(filepath):
            os.remove(filepath)


class TestTerminalCommand(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° terminal_command."""
    
    def test_terminal_ls(self):
        """Р’С‹РїРѕР»РЅРµРЅРёРµ РєРѕРјР°РЅРґС‹ ls."""
        result = terminal_command("ls")
        self.assertIsInstance(result, str)
        print(f"\nвњ… terminal_command ls:\n{result}")
    
    def test_terminal_pwd(self):
        """Р’С‹РїРѕР»РЅРµРЅРёРµ РєРѕРјР°РЅРґС‹ pwd."""
        result = terminal_command("pwd")
        self.assertIsInstance(result, str)
        self.assertIn(WORKSPACE_DIR, result)
        print(f"\nвњ… terminal_command pwd: {result}")
    
    def test_terminal_echo(self):
        """Р’С‹РїРѕР»РЅРµРЅРёРµ РєРѕРјР°РЅРґС‹ echo."""
        result = terminal_command("echo РџСЂРёРІРµС‚, РјРёСЂ!")
        self.assertIn("РџСЂРёРІРµС‚", result)
        print(f"\nвњ… terminal_command echo: {result}")
    
    def test_terminal_whoami(self):
        """Р’С‹РїРѕР»РЅРµРЅРёРµ РєРѕРјР°РЅРґС‹ whoami."""
        result = terminal_command("whoami")
        self.assertIsInstance(result, str)
        print(f"\nвњ… terminal_command whoami: {result}")
    
    def test_terminal_blocked_command(self):
        """Р‘Р»РѕРєРёСЂРѕРІРєР° РѕРїР°СЃРЅС‹С… РєРѕРјР°РЅРґ."""
        result = terminal_command("rm -rf /")
        self.assertIn("РЅРµ СЂР°Р·СЂРµС€РµРЅР°", result)
        print(f"\nвњ… terminal_blocked (rm): {result}")
        
        result = terminal_command("sudo apt-get update")
        self.assertIn("РЅРµ СЂР°Р·СЂРµС€РµРЅР°", result)
        print(f"\nвњ… terminal_blocked (sudo): {result}")
        
        result = terminal_command("curl http://example.com")
        self.assertIn("РЅРµ СЂР°Р·СЂРµС€РµРЅР°", result)
        print(f"\nвњ… terminal_blocked (curl): {result}")


class TestMemory(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚РѕРІ remember_fact Рё recall_fact."""
    
    def setUp(self):
        """РЈСЃС‚Р°РЅРѕРІРєР° С‚РµСЃС‚РѕРІРѕРіРѕ РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ."""
        self.test_user_id = "test_user_12345"
        set_user_context(self.test_user_id)
        remember_fact._user_id = self.test_user_id
        recall_fact._user_id = self.test_user_id
    
    def test_remember_fact(self):
        """РЎРѕС…СЂР°РЅРµРЅРёРµ С„Р°РєС‚Р°."""
        result = remember_fact("Р»СЋР±РёРјС‹Р№_С†РІРµС‚", "СЃРёРЅРёР№")
        self.assertIn("СЃРѕС…СЂР°РЅС‘РЅ", result)
        print(f"\nвњ… remember_fact: {result}")
    
    def test_recall_fact(self):
        """Р§С‚РµРЅРёРµ С„Р°РєС‚Р°."""
        # РЎРЅР°С‡Р°Р»Р° СЃРѕС…СЂР°РЅСЏРµРј
        remember_fact("Р»СЋР±РёРјС‹Р№_РіРѕСЂРѕРґ", "РњРѕСЃРєРІР°")
        # Р—Р°С‚РµРј С‡РёС‚Р°РµРј
        result = recall_fact("Р»СЋР±РёРјС‹Р№_РіРѕСЂРѕРґ")
        self.assertIn("РњРѕСЃРєРІР°", result)
        print(f"\nвњ… recall_fact: {result}")
    
    def test_recall_nonexistent(self):
        """Р§С‚РµРЅРёРµ РЅРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰РµРіРѕ С„Р°РєС‚Р°."""
        result = recall_fact("РЅРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰РёР№_РєР»СЋС‡")
        self.assertIn("РЅРµ РЅР°Р№РґРµРЅ", result.lower())
        print(f"\nвњ… recall_nonexistent: {result}")
    
    def test_memory_isolation(self):
        """РР·РѕР»СЏС†РёСЏ РїР°РјСЏС‚Рё РјРµР¶РґСѓ РїРѕР»СЊР·РѕРІР°С‚РµР»СЏРјРё."""
        user1_id = "user_A"
        user2_id = "user_B"
        
        # РЈСЃС‚Р°РЅР°РІР»РёРІР°РµРј РєРѕРЅС‚РµРєСЃС‚ РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ 1
        set_user_context(user1_id)
        remember_fact._user_id = user1_id
        remember_fact("С‚РµСЃС‚", "РїРѕР»СЊР·РѕРІР°С‚РµР»СЊ_1")
        
        # РџРµСЂРµРєР»СЋС‡Р°РµРјСЃСЏ РЅР° РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ 2
        set_user_context(user2_id)
        recall_fact._user_id = user2_id
        result = recall_fact("С‚РµСЃС‚")
        
        self.assertIn("РЅРµ РЅР°Р№РґРµРЅ", result.lower())
        print(f"\nвњ… memory_isolation: РїР°РјСЏС‚СЊ СЂР°Р·РЅС‹С… РїРѕР»СЊР·РѕРІР°С‚РµР»РµР№ РёР·РѕР»РёСЂРѕРІР°РЅР°")
        
        # Р’РѕР·РІСЂР°С‰Р°РµРј РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ 1
        set_user_context(user1_id)
        recall_fact._user_id = user1_id
        result = recall_fact("С‚РµСЃС‚")
        self.assertIn("РїРѕР»СЊР·РѕРІР°С‚РµР»СЊ_1", result)
    
    def tearDown(self):
        """РћС‡РёСЃС‚РєР° С‚РµСЃС‚РѕРІС‹С… РґР°РЅРЅС‹С…."""
        mem_file = get_memory_file(self.test_user_id)
        if os.path.exists(mem_file):
            os.remove(mem_file)


class TestCurrency(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° get_currency_rate."""
    
    def test_usd_to_rub(self):
        """РљСѓСЂСЃ USD Рє RUB."""
        result = get_currency_rate("USD", "RUB")
        self.assertIsInstance(result, str)
        self.assertIn("USD", result)
        print(f"\nвњ… get_currency_rate USD->RUB: {result}")
    
    def test_eur_to_rub(self):
        """РљСѓСЂСЃ EUR Рє RUB."""
        result = get_currency_rate("EUR", "RUB")
        self.assertIsInstance(result, str)
        self.assertIn("EUR", result)
        print(f"\nвњ… get_currency_rate EUR->RUB: {result}")
    
    def test_invalid_currency(self):
        """РќРµРІР°Р»РёРґРЅР°СЏ РІР°Р»СЋС‚Р°."""
        result = get_currency_rate("XXX", "YYY")
        self.assertIn("РЅРµ СѓРґР°Р»РѕСЃСЊ", result.lower())
        print(f"\nвњ… get_currency_rate (РЅРµРІР°Р»РёРґРЅР°СЏ): {result}")


class TestReminders(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° add_reminder."""
    
    def setUp(self):
        """РџРѕРґРіРѕС‚РѕРІРєР° С‚РµСЃС‚РѕРІС‹С… РґР°РЅРЅС‹С…."""
        self.test_user_id = "reminder_test_user"
    
    def test_add_reminder(self):
        """Р”РѕР±Р°РІР»РµРЅРёРµ РЅР°РїРѕРјРёРЅР°РЅРёСЏ."""
        future_time = time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + 3600))
        result = add_reminder(self.test_user_id, "РўРµСЃС‚РѕРІРѕРµ РЅР°РїРѕРјРёРЅР°РЅРёРµ", future_time)
        self.assertIn("СѓСЃС‚Р°РЅРѕРІР»РµРЅРѕ", result)
        print(f"\nвњ… add_reminder: {result}")
    
    def test_add_reminder_invalid_format(self):
        """РќРµРІР°Р»РёРґРЅС‹Р№ С„РѕСЂРјР°С‚ РґР°С‚С‹."""
        result = add_reminder(self.test_user_id, "РўРµСЃС‚", "РЅРµРїСЂР°РІРёР»СЊРЅС‹Р№ С„РѕСЂРјР°С‚")
        self.assertIn("РѕС€РёР±РєР°", result.lower())
        print(f"\nвњ… add_reminder (РЅРµРІР°Р»РёРґРЅС‹Р№ С„РѕСЂРјР°С‚): {result}")
    
    def test_reminder_storage(self):
        """РҐСЂР°РЅРµРЅРёРµ РЅР°РїРѕРјРёРЅР°РЅРёР№ РІ С„Р°Р№Р»Рµ."""
        future_time = time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + 7200))
        add_reminder(self.test_user_id, "РўРµСЃС‚ С…СЂР°РЅРµРЅРёСЏ", future_time)
        
        reminders = load_reminders()
        self.assertIsInstance(reminders, list)
        matching = [r for r in reminders if r["user_id"] == self.test_user_id]
        self.assertGreater(len(matching), 0)
        print(f"\nвњ… reminder_storage: {len(matching)} РЅР°РїРѕРјРёРЅР°РЅРёР№ РґР»СЏ РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ")
    
    def tearDown(self):
        """РћС‡РёСЃС‚РєР° С‚РµСЃС‚РѕРІС‹С… РЅР°РїРѕРјРёРЅР°РЅРёР№."""
        reminders = load_reminders()
        filtered = [r for r in reminders if r["user_id"] != self.test_user_id]
        save_reminders(filtered)


class TestWeather(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° get_weather."""
    
    def test_weather_moscow(self):
        """РџРѕРіРѕРґР° РІ РњРѕСЃРєРІРµ."""
        result = get_weather("Moscow")
        self.assertIsInstance(result, str)
        self.assertIn("РїРѕРіРѕРґР°", result.lower())
        print(f"\nвњ… get_weather Moscow:\n{result}")
    
    def test_weather_saint_petersburg(self):
        """РџРѕРіРѕРґР° РІ РЎР°РЅРєС‚-РџРµС‚РµСЂР±СѓСЂРіРµ."""
        result = get_weather("Saint Petersburg")
        self.assertIsInstance(result, str)
        self.assertIn("РїРѕРіРѕРґР°", result.lower())
        print(f"\nвњ… get_weather Saint Petersburg:\n{result}")
    
    def test_weather_invalid_city(self):
        """РќРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰РёР№ РіРѕСЂРѕРґ."""
        result = get_weather("xyzabc_nonexistent_city_12345")
        self.assertIn("РЅРµ РЅР°Р№РґРµРЅ", result.lower())
        print(f"\nвњ… get_weather (РЅРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰РёР№ РіРѕСЂРѕРґ): {result}")


class TestCrypto(unittest.TestCase):
    """РўРµСЃС‚С‹ РґР»СЏ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р° get_crypto_price."""
    
    def test_bitcoin_usd(self):
        """Р¦РµРЅР° Bitcoin РІ USD."""
        result = get_crypto_price("bitcoin", "usd")
        self.assertIsInstance(result, str)
        self.assertIn("bitcoin", result.lower())
        print(f"\nвњ… get_crypto_price Bitcoin USD: {result}")
    
    def test_ethereum_rub(self):
        """Р¦РµРЅР° Ethereum РІ RUB."""
        result = get_crypto_price("ethereum", "rub")
        self.assertIsInstance(result, str)
        self.assertIn("ethereum", result.lower())
        print(f"\nвњ… get_crypto_price Ethereum RUB: {result}")
    
    def test_bitcoin_russian_name(self):
        """Bitcoin РЅР° СЂСѓСЃСЃРєРѕРј СЏР·С‹РєРµ."""
        result = get_crypto_price("Р±РёС‚РєРѕРёРЅ", "usd")
        self.assertIsInstance(result, str)
        print(f"\nвњ… get_crypto_price Р‘РёС‚РєРѕРёРЅ (СЂСѓСЃ): {result}")
    
    def test_invalid_crypto(self):
        """РќРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰Р°СЏ РєСЂРёРїС‚РѕРІР°Р»СЋС‚Р°."""
        result = get_crypto_price("nonexistent_coin_xyz", "usd")
        self.assertIn("РЅРµ РЅР°Р№РґРµРЅР°", result.lower())
        print(f"\nвњ… get_crypto_price (РЅРµ СЃСѓС‰РµСЃС‚РІСѓРµС‚): {result}")


class TestSecurity(unittest.TestCase):
    """РўРµСЃС‚С‹ Р±РµР·РѕРїР°СЃРЅРѕСЃС‚Рё."""
    
    def test_safe_commands_list(self):
        """РџСЂРѕРІРµСЂРєР° Р±РµР»РѕРіРѕ СЃРїРёСЃРєР° РєРѕРјР°РЅРґ."""
        expected = {"ls", "pwd", "echo", "cat", "whoami"}
        self.assertEqual(SAFE_COMMANDS, expected)
        print(f"\nвњ… SAFE_COMMANDS: {SAFE_COMMANDS}")
    
    def test_workspace_directory_exists(self):
        """РџСЂРѕРІРµСЂРєР° СЃСѓС‰РµСЃС‚РІРѕРІР°РЅРёСЏ workspace."""
        self.assertTrue(os.path.exists(WORKSPACE_DIR))
        self.assertTrue(os.path.isdir(WORKSPACE_DIR))
        print(f"\nвњ… WORKSPACE_DIR СЃСѓС‰РµСЃС‚РІСѓРµС‚: {WORKSPACE_DIR}")
    
    def test_file_path_traversal_protection(self):
        """Р—Р°С‰РёС‚Р° РѕС‚ traversal Р°С‚Р°Рє."""
        dangerous_paths = [
            "../../etc/passwd",
            "..\\..\\windows\\system32",
            "/etc/shadow"
        ]
        
        for path in dangerous_paths:
            result = file_read(path)
            self.assertIn("РґРѕСЃС‚СѓРї Р·Р°РїСЂРµС‰С‘РЅ", result.lower(), f"Р”Р»СЏ РїСѓС‚Рё {path}")
        
        print(f"\nвњ… File path traversal protection: РІСЃРµ РїСѓС‚Рё Р·Р°Р±Р»РѕРєРёСЂРѕРІР°РЅС‹")


def run_all_tests():
    """Р—Р°РїСѓСЃРє РІСЃРµС… С‚РµСЃС‚РѕРІ."""
    print("=" * 70)
    print("рџ§Є Р—РђРџРЈРЎРљ РўР•РЎРўРћР’ Р’Рљ-Р‘РћРўРђ")
    print("=" * 70)
    print(f"Р Р°Р±РѕС‡Р°СЏ РґРёСЂРµРєС‚РѕСЂРёСЏ: {WORKSPACE_DIR}")
    print(f"Р‘РµР·РѕРїР°СЃРЅС‹Рµ РєРѕРјР°РЅРґС‹: {SAFE_COMMANDS}")
    print("=" * 70)
    
    # РЎРѕР·РґР°РµРј С‚РµСЃС‚РѕРІС‹Р№ suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Р”РѕР±Р°РІР»СЏРµРј РІСЃРµ С‚РµСЃС‚РѕРІС‹Рµ РєР»Р°СЃСЃС‹
    suite.addTests(loader.loadTestsFromTestCase(TestWebSearch))
    suite.addTests(loader.loadTestsFromTestCase(TestHTTPRequest))
    suite.addTests(loader.loadTestsFromTestCase(TestFileSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestTerminalCommand))
    suite.addTests(loader.loadTestsFromTestCase(TestMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestCurrency))
    suite.addTests(loader.loadTestsFromTestCase(TestReminders))
    suite.addTests(loader.loadTestsFromTestCase(TestWeather))
    suite.addTests(loader.loadTestsFromTestCase(TestCrypto))
    suite.addTests(loader.loadTestsFromTestCase(TestSecurity))
    
    # Р—Р°РїСѓСЃРєР°РµРј С‚РµСЃС‚С‹ СЃ РїРѕРґСЂРѕР±РЅС‹Рј РІС‹РІРѕРґРѕРј
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    result = run_all_tests()
    
    # Р’С‹РІРѕРґ РёС‚РѕРіРѕРІ
    print("\n" + "=" * 70)
    print("рџ“Љ РРўРћР“Р РўР•РЎРўРР РћР’РђРќРРЇ")
    print("=" * 70)
    print(f"Р’СЃРµРіРѕ С‚РµСЃС‚РѕРІ: {result.testsRun}")
    print(f"РЈСЃРїРµС€РЅРѕ: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"РџСЂРѕРІР°Р»РµРЅРѕ: {len(result.failures)}")
    print(f"РћС€РёР±РєРё: {len(result.errors)}")
    print("=" * 70)
    
    if result.failures:
        print("\nвќЊ РџР РћР’РђР›Р•РќРќР«Р• РўР•РЎРўР«:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback[:200]}...")
    
    if result.errors:
        print("\nвљ пёЏ РћРЁРР‘РљР:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback[:200]}...")
    
    if result.wasSuccessful():
        print("\nвњ… Р’РЎР• РўР•РЎРўР« РЈРЎРџР•РЁРќР«!")
    else:
        print("\nвљ пёЏ РќР•РљРћРўРћР Р«Р• РўР•РЎРўР« РџР РћР’РђР›Р•РќР« - РїСЂРѕРІРµСЂСЊС‚Рµ Р»РѕРіРё РІС‹С€Рµ")

