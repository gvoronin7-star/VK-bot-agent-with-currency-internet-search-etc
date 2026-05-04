#!/usr/bin/env python
"""
Главный файл для запуска всех тестов ВК-бота.
Запускает unit-тесты, интеграционные тесты и генерирует отчёт.
"""

import unittest
import sys
import os
import json
import time
from datetime import datetime

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_tools import run_all_tests
from tests.test_agent_integration import run_integration_tests
from tests.test_questions import print_test_questions


def generate_test_report(results, start_time, end_time):
    """Генерация отчёта о тестировании."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "duration_seconds": (end_time - start_time).total_seconds(),
        "summary": {
            "total_tests": results["total"],
            "passed": results["passed"],
            "failed": results["failed"],
            "errors": results["errors"],
            "success_rate": f"{(results['passed'] / results['total'] * 100):.1f}%" if results["total"] > 0 else "0%"
        },
        "categories": results["categories"],
        "failures": results["failures"],
        "errors": results["errors_list"]
    }
    
    # Сохраняем отчёт в файл
    report_path = os.path.join(os.path.dirname(__file__), "test_report.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    return report, report_path


def print_report(report):
    """Вывод отчёта в консоль."""
    print("\n" + "=" * 80)
    print("ФИНАЛЬНЫЙ ОТЧЁТ О ТЕСТИРОВАНИИ ВК-БОТА")
    print("=" * 80)
    
    print(f"\nДата: {report['timestamp']}")
    print(f"Длительность: {report['duration_seconds']:.2f} сек")
    
    print("\nОБЩИЕ РЕЗУЛЬТАТЫ:")
    print(f"   Всего тестов:      {report['summary']['total_tests']}")
    print(f"   Успешно:           {report['summary']['passed']}")
    print(f"   Провалено:         {report['summary']['failed']}")
    print(f"   Ошибки:            {report['summary']['errors']}")
    print(f"   Процент успеха:    {report['summary']['success_rate']}")
    
    print("\nПО КАТЕГОРИЯМ:")
    for category, stats in report['categories'].items():
        status = "OK" if stats['failed'] == 0 else "FAIL"
        print(f"   [{status}] {category}: {stats['passed']}/{stats['total']}")
    
    if report['failures'] or report['errors']:
        print("\nДЕТАЛИ НЕУДАЧ:")
        for failure in report['failures']:
            print(f"   [FAIL] {failure}")
        for error in report['errors']:
            print(f"   [ERROR] {error}")
    
    print("\n" + "=" * 80)
    if report['summary']['failed'] == 0 and report['summary']['errors'] == 0:
        print("ВСЕ ТЕСТЫ УСПЕШНЫ! Бот готов к работе!")
    else:
        print("НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛЕНЫ - проверьте детали выше")
    print("=" * 80)
    
    return report


def main():
    """Главная функция запуска тестирования."""
    print("\n" + "=" * 80)
    print("НАЧАЛО ПОЛНОГО ТЕСТИРОВАНИЯ ВК-БОТА")
    print("=" * 80)
    
    start_time = time.time()
    
    all_results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "categories": {},
        "failures": [],
        "errors_list": []
    }
    
    # ==================== 1. Unit-тесты ====================
    print("\n" + "=" * 80)
    print("ЧАСТЬ 1: UNIT-ТЕСТЫ ИНСТРУМЕНТОВ")
    print("=" * 80)
    
    unit_result = run_all_tests()
    
    all_results["categories"]["Unit-тесты инструментов"] = {
        "total": unit_result.testsRun,
        "passed": unit_result.testsRun - len(unit_result.failures) - len(unit_result.errors),
        "failed": len(unit_result.failures),
        "errors": len(unit_result.errors)
    }
    
    all_results["total"] += unit_result.testsRun
    all_results["passed"] += all_results["categories"]["Unit-тесты инструментов"]["passed"]
    all_results["failed"] += len(unit_result.failures)
    all_results["errors"] += len(unit_result.errors)
    
    for test, traceback in unit_result.failures:
        all_results["failures"].append(f"Unit: {test}")
    for test, traceback in unit_result.errors:
        all_results["errors_list"].append(f"Unit: {test}")
    
    # ==================== 2. Интеграционные тесты ====================
    print("\n" + "=" * 80)
    print("ЧАСТЬ 2: ИНТЕГРАЦИОННЫЕ ТЕСТЫ АГЕНТА")
    print("=" * 80)
    
    integration_result = run_integration_tests()
    
    all_results["categories"]["Интеграционные тесты"] = {
        "total": integration_result.testsRun,
        "passed": integration_result.testsRun - len(integration_result.failures) - len(integration_result.errors),
        "failed": len(integration_result.failures),
        "errors": len(integration_result.errors)
    }
    
    all_results["total"] += integration_result.testsRun
    all_results["passed"] += all_results["categories"]["Интеграционные тесты"]["passed"]
    all_results["failed"] += len(integration_result.failures)
    all_results["errors"] += len(integration_result.errors)
    
    for test, traceback in integration_result.failures:
        all_results["failures"].append(f"Integration: {test}")
    for test, traceback in integration_result.errors:
        all_results["errors_list"].append(f"Integration: {test}")
    
    end_time = time.time()
    
    # ==================== 3. Генерация отчёта ====================
    report, report_path = generate_test_report(all_results, start_time, end_time)
    print_report(report)
    
    # ==================== 4. Тестовые вопросы ====================
    print("\n" + "=" * 80)
    print("📝 ЧАСТЬ 3: ТЕСТОВЫЕ ВОПРОСЫ ДЛЯ РУЧНОЙ ПРОВЕРКИ")
    print("=" * 80)
    print_test_questions()
    
    # ==================== 5. Итог ====================
    print("\n" + "=" * 80)
    print("💾 ОТЧЁТ СОХРАНЁН В: tests/test_report.json")
    print("=" * 80)
    
    return all_results


if __name__ == "__main__":
    results = main()
    
    # Возвращаем код выхода
    if results["failed"] == 0 and results["errors"] == 0:
        sys.exit(0)
    else:
        sys.exit(1)
