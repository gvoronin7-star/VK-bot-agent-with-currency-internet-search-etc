"""
Модуль тестирования ВК-бота.
Содержит unit-тесты, интеграционные тесты и тестовые вопросы.
"""

from tests.test_tools import run_all_tests
from tests.test_agent_integration import run_integration_tests
from tests.test_questions import print_test_questions, TEST_QUESTIONS, DIALOG_SCENARIOS

__all__ = [
    'run_all_tests',
    'run_integration_tests',
    'print_test_questions',
    'TEST_QUESTIONS',
    'DIALOG_SCENARIOS'
]
