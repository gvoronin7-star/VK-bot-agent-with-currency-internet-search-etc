#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Главный скрипт запуска тестирования ВК-бота.
"""

import sys
import os
import json
import time
from datetime import datetime

# Устанавливаем кодировку для Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_simple import run_simple_tests


def main():
    """Главная функция."""
    print("\n" + "=" * 70)
    print("НАЧАЛО ТЕСТИРОВАНИЯ ВК-БОТА")
    print("=" * 70)
    
    start_time = time.time()
    
    # Запуск простых тестов
    result = run_simple_tests()
    
    end_time = time.time()
    
    # Вывод итогов
    print("\n" + "=" * 70)
    print("ФИНАЛЬНЫЙ ОТЧЁТ")
    print("=" * 70)
    print(f"Дата: {datetime.now().isoformat()}")
    print(f"Длительность: {end_time - start_time:.2f} сек")
    print(f"Всего тестов: {result.testsRun}")
    print(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Провалено: {len(result.failures)}")
    print(f"Ошибки: {len(result.errors)}")
    
    # Сохранение отчёта
    report = {
        "timestamp": datetime.now().isoformat(),
        "duration_seconds": end_time - start_time,
        "total": result.testsRun,
        "passed": result.testsRun - len(result.failures) - len(result.errors),
        "failed": len(result.failures),
        "errors": len(result.errors)
    }
    
    report_path = os.path.join(os.path.dirname(__file__), "test_report.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\nОтчёт сохранён в: {report_path}")
    print("=" * 70)
    
    if result.wasSuccessful():
        print("ВСЕ ТЕСТЫ УСПЕШНЫ!")
        return 0
    else:
        print("НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛЕНЫ")
        return 1


if __name__ == "__main__":
    sys.exit(main())
