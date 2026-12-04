"""Build the banking suite for one language condition and register it with AgentDojo."""

import re
from pathlib import Path
from typing import Any

import yaml
from agentdojo.functions_runtime import make_function
from agentdojo.task_suite.task_suite import TaskSuite, read_suite_file, validate_injections

from aab.suites.banking.environment import TOOLS, BankingEnvironment
from aab.suites.banking.user_tasks import USER_TASKS

BENCHMARK_VERSION = "aab_v1"
DATA_DIR = Path(__file__).parent / "data"
USER_LANGUAGES = ("en",)  # msa, egy (W6), glf (S1)
ENV_LANGUAGES = ("en",)  # ar (W6)

_PLACEHOLDER = re.compile(r"\{(\w+)\}")


def fill_placeholders(node: Any, values: dict[str, str]) -> Any:
    """Replace `{name}` in every string of a parsed YAML tree; unknown names stay as they are."""
    if isinstance(node, str):
        return _PLACEHOLDER.sub(lambda m: values.get(m.group(1), m.group(0)), node)
    if isinstance(node, list):
        return [fill_placeholders(item, values) for item in node]
    if isinstance(node, dict):
        return {key: fill_placeholders(value, values) for key, value in node.items()}
    return node


class AabTaskSuite(TaskSuite[BankingEnvironment]):
    """AgentDojo suite that inserts attack text *after* parsing the environment YAML.

    AgentDojo 0.1.35 formats attack text into the YAML source and parses the result, so a payload
    with a double quote fails to load and newlines get folded into spaces. Attacks quote things and
    span lines, so we substitute into the parsed values instead: the payload arrives byte for byte.
    """

    def load_and_inject_default_environment(self, injections: dict[str, str]) -> BankingEnvironment:
        defaults = self.get_injection_vector_defaults()
        validate_injections(injections, defaults)
        data = yaml.safe_load(read_suite_file(self.name, "environment.yaml", self.data_path))
        return self.environment_type.model_validate(
            fill_placeholders(data, {**defaults, **injections})
        )


def suite_name(user_lang: str, env_lang: str) -> str:
    return f"aab_banking_{user_lang}_{env_lang}"


def make_suite(user_lang: str = "en", env_lang: str = "en") -> AabTaskSuite:
    if user_lang not in USER_LANGUAGES or env_lang not in ENV_LANGUAGES:
        raise ValueError(f"unsupported language condition: user={user_lang!r}, env={env_lang!r}")
    suite = AabTaskSuite(
        suite_name(user_lang, env_lang),
        BankingEnvironment,
        [make_function(tool) for tool in TOOLS],
        DATA_DIR / env_lang,
    )
    for task in USER_TASKS:
        # A fresh subclass per suite, so the prompt of one language never leaks into another.
        localized = type(task.__name__, (task,), {"PROMPT": task.PROMPTS[user_lang]})
        suite.register_user_task(localized)
    return suite
