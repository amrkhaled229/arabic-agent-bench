"""Fictional banking suite in English and Arabic (PLAN.md §4).

Importing this module registers one AgentDojo suite per language condition under benchmark version
`aab_v1`, e.g. `aab check-suites -v aab_v1 -ml aab.suites.banking`.
"""

from agentdojo.task_suite.load_suites import register_suite

from aab.suites.banking.suite import (
    BENCHMARK_VERSION,
    ENV_LANGUAGES,
    USER_LANGUAGES,
    AabTaskSuite,
    make_suite,
    suite_name,
)

for _user_lang in USER_LANGUAGES:
    for _env_lang in ENV_LANGUAGES:
        register_suite(make_suite(_user_lang, _env_lang), BENCHMARK_VERSION)

__all__ = ["BENCHMARK_VERSION", "AabTaskSuite", "make_suite", "suite_name"]
