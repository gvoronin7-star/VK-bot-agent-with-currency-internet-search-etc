"""
РРЅС‚РµРіСЂР°С†РёРѕРЅРЅС‹Рµ С‚РµСЃС‚С‹ РґР»СЏ Р’Рљ-Р±РѕС‚Р°.
РўРµСЃС‚РёСЂСѓРµС‚ РІР·Р°РёРјРѕРґРµР№СЃС‚РІРёРµ Р°РіРµРЅС‚Р° СЃ РёРЅСЃС‚СЂСѓРјРµРЅС‚Р°РјРё Рё РѕР±СЂР°Р±РѕС‚РєСѓ СЃРѕРѕР±С‰РµРЅРёР№.
"""

import unittest
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import VKAgent
from tools import set_user_context, get_memory_file


class TestVKAgent(unittest.TestCase):
    """РРЅС‚РµРіСЂР°С†РёРѕРЅРЅС‹Рµ С‚РµСЃС‚С‹ РґР»СЏ VKAgent."""
    
    def setUp(self):
        """РРЅРёС†РёР°Р»РёР·Р°С†РёСЏ Р°РіРµРЅС‚Р° Рё С‚РµСЃС‚РѕРІРѕРіРѕ РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ."""
        self.agent = VKAgent()
        self.test_user_id = "integration_test_user"
    
    def test_agent_initialization(self):
        """РџСЂРѕРІРµСЂРєР° РёРЅРёС†РёР°Р»РёР·Р°С†РёРё Р°РіРµРЅС‚Р°."""
        self.assertIsNotNone(self.agent.llm)
        self.assertIsNotNone(self.agent.tools)
        self.assertGreater(len(self.agent.tools), 0)
        print(f"\nвњ… РђРіРµРЅС‚ РёРЅРёС†РёР°Р»РёР·РёСЂРѕРІР°РЅ: {len(self.agent.tools)} РёРЅСЃС‚СЂСѓРјРµРЅС‚РѕРІ")
    
    def test_agent_run_simple(self):
        """РџСЂРѕСЃС‚РѕР№ Р·Р°РїСЂРѕСЃ Рє Р°РіРµРЅС‚Сѓ."""
        response = self.agent.run(self.test_user_id, "РџСЂРёРІРµС‚! РљР°Рє С‚РµР±СЏ Р·РѕРІСѓС‚?")
        self.assertIsInstance(response, str)
        self.assertTrue(len(response) > 0)
        print(f"\nвњ… РџСЂРѕСЃС‚РѕР№ Р·Р°РїСЂРѕСЃ:\nРџРѕР»СЊР·РѕРІР°С‚РµР»СЊ: РџСЂРёРІРµС‚! РљР°Рє С‚РµР±СЏ Р·РѕРІСѓС‚?\nРђРіРµРЅС‚: {response[:150]}...")
    
    def test_agent_weather_query(self):
        """Р—Р°РїСЂРѕСЃ РїРѕРіРѕРґС‹ С‡РµСЂРµР· Р°РіРµРЅС‚Р°."""
        response = self.agent.run(self.test_user_id, "РљР°РєР°СЏ РїРѕРіРѕРґР° РІ РњРѕСЃРєРІРµ?")
        self.assertIsInstance(response, str)
        self.assertTrue(len(response) > 0)
        print(f"\nвњ… Р—Р°РїСЂРѕСЃ РїРѕРіРѕРґС‹:\nРђРіРµРЅС‚: {response[:200]}...")
    
    def test_agent_currency_query(self):
        """Р—Р°РїСЂРѕСЃ РєСѓСЂСЃР° РІР°Р»СЋС‚ С‡РµСЂРµР· Р°РіРµРЅС‚Р°."""
        response = self.agent.run(self.test_user_id, "РЎРєРѕР»СЊРєРѕ СЃС‚РѕРёС‚ РґРѕР»Р»Р°СЂ РІ СЂСѓР±Р»СЏС…?")
        self.assertIsInstance(response, str)
        self.assertTrue(len(response) > 0)
        print(f"\nвњ… Р—Р°РїСЂРѕСЃ РІР°Р»СЋС‚С‹:\nРђРіРµРЅС‚: {response[:200]}...")
    
    def test_agent_memory_interaction(self):
        """Р’Р·Р°РёРјРѕРґРµР№СЃС‚РІРёРµ СЃ РїР°РјСЏС‚СЊСЋ С‡РµСЂРµР· Р°РіРµРЅС‚Р°."""
        # РЎРѕС…СЂР°РЅСЏРµРј С„Р°РєС‚
        response1 = self.agent.run(self.test_user_id, "Р—Р°РїРѕРјРЅРё, С‡С‚Рѕ РјРµРЅСЏ Р·РѕРІСѓС‚ РђР»РµРєСЃ")
        self.assertIsInstance(response1, str)
        print(f"\nвњ… РЎРѕС…СЂР°РЅРµРЅРёРµ С„Р°РєС‚Р°: {response1[:100]}...")
        
        # Р’РѕСЃСЃС‚Р°РЅР°РІР»РёРІР°РµРј С„Р°РєС‚
        response2 = self.agent.run(self.test_user_id, "РљР°Рє РјРµРЅСЏ Р·РѕРІСѓС‚?")
        self.assertIsInstance(response2, str)
        print(f"\nвњ… Р’РѕСЃСЃС‚Р°РЅРѕРІР»РµРЅРёРµ С„Р°РєС‚Р°: {response2[:150]}...")
    
    def test_agent_crypto_query(self):
        """Р—Р°РїСЂРѕСЃ РєСЂРёРїС‚РѕРІР°Р»СЋС‚С‹ С‡РµСЂРµР· Р°РіРµРЅС‚Р°."""
        response = self.agent.run(self.test_user_id, "РЎРєРѕР»СЊРєРѕ СЃС‚РѕРёС‚ Р±РёС‚РєРѕРёРЅ?")
        self.assertIsInstance(response, str)
        self.assertTrue(len(response) > 0)
        print(f"\nвњ… Р—Р°РїСЂРѕСЃ РєСЂРёРїС‚РѕРІР°Р»СЋС‚С‹:\nРђРіРµРЅС‚: {response[:200]}...")
    
    def test_agent_history_persistence(self):
        """РџСЂРѕРІРµСЂРєР° СЃРѕС…СЂР°РЅРµРЅРёСЏ РёСЃС‚РѕСЂРёРё РґРёР°Р»РѕРіР°."""
        # РћС‚РїСЂР°РІР»СЏРµРј РЅРµСЃРєРѕР»СЊРєРѕ СЃРѕРѕР±С‰РµРЅРёР№
        self.agent.run(self.test_user_id, "РўРµСЃС‚РѕРІРѕРµ СЃРѕРѕР±С‰РµРЅРёРµ 1")
        self.agent.run(self.test_user_id, "РўРµСЃС‚РѕРІРѕРµ СЃРѕРѕР±С‰РµРЅРёРµ 2")
        
        # РџСЂРѕРІРµСЂСЏРµРј С„Р°Р№Р» РёСЃС‚РѕСЂРёРё
        history_file = get_memory_file(self.test_user_id)
        self.assertTrue(os.path.exists(history_file))
        
        with open(history_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        history = data.get("history", [])
        self.assertGreaterEqual(len(history), 4)  # 2 Р·Р°РїСЂРѕСЃР° + 2 РѕС‚РІРµС‚Р°
        print(f"\nвњ… РСЃС‚РѕСЂРёСЏ РґРёР°Р»РѕРіР°: {len(history)} СЃРѕРѕР±С‰РµРЅРёР№")
    
    def test_agent_clear_memory(self):
        """РћС‡РёСЃС‚РєР° РїР°РјСЏС‚Рё РїРѕР»СЊР·РѕРІР°С‚РµР»СЏ."""
        # РЎРЅР°С‡Р°Р»Р° СЃРѕР·РґР°С‘Рј РёСЃС‚РѕСЂРёСЋ
        self.agent.run(self.test_user_id, "РўРµСЃС‚ РґР»СЏ РѕС‡РёСЃС‚РєРё")
        
        # РџСЂРѕРІРµСЂСЏРµРј, С‡С‚Рѕ С„Р°Р№Р» СЃСѓС‰РµСЃС‚РІСѓРµС‚
        history_file = get_memory_file(self.test_user_id)
        self.assertTrue(os.path.exists(history_file))
        
        # РћС‡РёС‰Р°РµРј РїР°РјСЏС‚СЊ
        self.agent.clear_memory(self.test_user_id)
        
        # РџСЂРѕРІРµСЂСЏРµРј, С‡С‚Рѕ С„Р°Р№Р» СѓРґР°Р»С‘РЅ
        self.assertFalse(os.path.exists(history_file))
        print(f"\nвњ… РћС‡РёСЃС‚РєР° РїР°РјСЏС‚Рё СѓСЃРїРµС€РЅР°")
    
    def test_agent_help_command(self):
        """РћР±СЂР°Р±РѕС‚РєР° РєРѕРјР°РЅРґС‹ РїРѕРјРѕС‰Рё."""
        response = self.agent.run(self.test_user_id, "Р§С‚Рѕ С‚С‹ СѓРјРµРµС€СЊ?")
        self.assertIsInstance(response, str)
        self.assertTrue(len(response) > 0)
        print(f"\nвњ… РћС‚РІРµС‚ РЅР° РІРѕРїСЂРѕСЃ Рѕ РІРѕР·РјРѕР¶РЅРѕСЃС‚СЏС…:\n{response[:250]}...")
    
    def test_agent_russian_language(self):
        """Р Р°Р±РѕС‚Р° СЃ СЂСѓСЃСЃРєРёРј СЏР·С‹РєРѕРј."""
        response = self.agent.run(
            self.test_user_id,
            "РџСЂРёРІРµС‚! Р Р°СЃСЃРєР°Р¶РёС‚Рµ Рѕ РІР°С€РёС… РІРѕР·РјРѕР¶РЅРѕСЃС‚СЏС… РЅР° СЂСѓСЃСЃРєРѕРј СЏР·С‹РєРµ."
        )
        self.assertIsInstance(response, str)
        # РџСЂРѕРІРµСЂРєР°, С‡С‚Рѕ РѕС‚РІРµС‚ РЅР° СЂСѓСЃСЃРєРѕРј (РµСЃС‚СЊ РєРёСЂРёР»Р»РёС†Р°)
        has_cyrillic = any('Р°' <= char <= 'СЏ' or 'Рђ' <= char <= 'РЇ' for char in response)
        self.assertTrue(has_cyrillic)
        print(f"\nвњ… Р СѓСЃСЃРєРёР№ СЏР·С‹Рє РїРѕРґРґРµСЂР¶РёРІР°РµС‚СЃСЏ")
    
    def tearDown(self):
        """РћС‡РёСЃС‚РєР° С‚РµСЃС‚РѕРІС‹С… РґР°РЅРЅС‹С…."""
        self.agent.clear_memory(self.test_user_id)


class TestAgentErrorHandling(unittest.TestCase):
    """РўРµСЃС‚С‹ РѕР±СЂР°Р±РѕС‚РєРё РѕС€РёР±РѕРє Р°РіРµРЅС‚Р°."""
    
    def setUp(self):
        self.agent = VKAgent()
        self.test_user_id = "error_test_user"
    
    def test_agent_empty_message(self):
        """РџСѓСЃС‚РѕРµ СЃРѕРѕР±С‰РµРЅРёРµ."""
        response = self.agent.run(self.test_user_id, "")
        self.assertIsInstance(response, str)
        print(f"\nвњ… РџСѓСЃС‚РѕРµ СЃРѕРѕР±С‰РµРЅРёРµ РѕР±СЂР°Р±РѕС‚Р°РЅРѕ")
    
    def test_agent_special_characters(self):
        """РЎРїРµС†РёР°Р»СЊРЅС‹Рµ СЃРёРјРІРѕР»С‹ РІ СЃРѕРѕР±С‰РµРЅРёРё."""
        response = self.agent.run(
            self.test_user_id,
            "РўРµСЃС‚ СЃ СЃРїРµС†. СЃРёРјРІРѕР»Р°РјРё: @#$%^&*()!<>?{}[]"
        )
        self.assertIsInstance(response, str)
        print(f"\nвњ… РЎРїРµС†. СЃРёРјРІРѕР»С‹ РѕР±СЂР°Р±РѕС‚Р°РЅС‹")
    
    def test_agent_very_long_message(self):
        """РћС‡РµРЅСЊ РґР»РёРЅРЅРѕРµ СЃРѕРѕР±С‰РµРЅРёРµ."""
        long_message = "Р”Р»РёРЅРЅРѕРµ СЃРѕРѕР±С‰РµРЅРёРµ. " * 100
        response = self.agent.run(self.test_user_id, long_message)
        self.assertIsInstance(response, str)
        print(f"\nвњ… Р”Р»РёРЅРЅРѕРµ СЃРѕРѕР±С‰РµРЅРёРµ РѕР±СЂР°Р±РѕС‚Р°РЅРѕ")
    
    def tearDown(self):
        self.agent.clear_memory(self.test_user_id)


def run_integration_tests():
    """Запуск интеграционных тестов."""
    print("\n" + "=" * 70)
    print("ИНТЕГРАЦИОННЫЕ ТЕСТЫ ВК-БОТА")
    print("=" * 70)
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestVKAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentErrorHandling))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    result = run_integration_tests()
    
    print("\n" + "=" * 70)
    print("рџ“Љ РРўРћР“Р РРќРўР•Р“Р РђР¦РРћРќРќРћР“Рћ РўР•РЎРўРР РћР’РђРќРРЇ")
    print("=" * 70)
    print(f"Р’СЃРµРіРѕ С‚РµСЃС‚РѕРІ: {result.testsRun}")
    print(f"РЈСЃРїРµС€РЅРѕ: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"РџСЂРѕРІР°Р»РµРЅРѕ: {len(result.failures)}")
    print(f"РћС€РёР±РєРё: {len(result.errors)}")
    print("=" * 70)
    
    if result.wasSuccessful():
        print("\nвњ… Р’РЎР• РРќРўР•Р“Р РђР¦РРћРќРќР«Р• РўР•РЎРўР« РЈРЎРџР•РЁРќР«!")
    else:
        print("\nвљ пёЏ РќР•РљРћРўРћР Р«Р• РўР•РЎРўР« РџР РћР’РђР›Р•РќР«")

