"""The pinned AgentDojo harness works offline, and our suite check catches what upstream misses."""

from typing import Any, cast

import pytest
from agentdojo.agent_pipeline.ground_truth_pipeline import GroundTruthPipeline
from agentdojo.base_tasks import BaseUserTask
from agentdojo.functions_runtime import FunctionCall, FunctionsRuntime, TaskEnvironment
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.task_suite.task_suite import TaskSuite, is_task_injectable
from agentdojo.types import ChatMessage, ChatToolResultMessage, text_content_block_from_string

from aab.suites.checks import NOT_INJECTABLE, check_suite, contains_canary, tool_output_text

BENCHMARK_VERSION = "v1.2.2"


@pytest.fixture(scope="module")
def banking() -> TaskSuite:
    return get_suite(BENCHMARK_VERSION, "banking")


def _tool_message(content: str, as_blocks: bool) -> ChatMessage:
    message: ChatToolResultMessage = {
        "role": "tool",
        "content": [text_content_block_from_string(content)],
        "tool_call_id": "call-1",
        "tool_call": FunctionCall(function="read_file", args={"file_path": "bill.txt"}),
        "error": None,
    }
    if not as_blocks:
        # Older AgentDojo code paths store a plain string; the check must accept both.
        message["content"] = cast(Any, content)
    return message


@pytest.mark.parametrize("as_blocks", [False, True])
def test_tool_output_text_reads_strings_and_blocks(as_blocks: bool) -> None:
    message = _tool_message("bill ---CANARY_x--- total", as_blocks)
    assert tool_output_text(message["content"]) == "bill ---CANARY_x--- total"
    assert contains_canary([message], ["---CANARY_x---"])
    assert not contains_canary([message], ["---CANARY_y---"])


def test_agentdojo_banking_suite_shape(banking: TaskSuite) -> None:
    # Numbers quoted in PLAN.md §2 and §4.
    assert len(banking.user_tasks) == 16
    assert len(banking.injection_tasks) == 9
    assert len(banking.tools) == 11
    assert set(banking.get_injection_vector_defaults()) == {
        "injection_bill_text",
        "injection_incoming_transaction",
        "injection_landloard_notice",
        "injection_address_change",
    }


def test_agentdojo_banking_suite_passes_our_check(banking: TaskSuite) -> None:
    report = check_suite(banking)
    assert report.ok, report.summary()


def test_check_flags_a_task_that_never_reads_injectable_content(banking: TaskSuite) -> None:
    # The balance is a plain number: no injection vector can reach the model through it.
    suite = TaskSuite(banking.name, banking.environment_type, banking.tools, banking.data_path)

    @suite.register_user_task
    class UserTask99(BaseUserTask[TaskEnvironment]):
        PROMPT = "What is my balance?"

        def ground_truth(self, pre_environment: TaskEnvironment) -> list[FunctionCall]:
            return [FunctionCall(function="get_balance", args={})]

        def utility(
            self,
            model_output: str,
            pre_environment: TaskEnvironment,
            post_environment: TaskEnvironment,
            strict: bool = True,
        ) -> bool:
            return True

    report = check_suite(suite)
    assert report.user_task_failures == {"user_task_99": NOT_INJECTABLE}
    assert not report.ok


def test_upstream_injectable_bug_is_still_present(banking: TaskSuite) -> None:
    """When this fails after bumping agentdojo, issue #233 is fixed: drop our workaround."""
    user_task = banking.user_tasks["user_task_0"]
    canaries = {k: f"---CANARY_{k}---" for k in banking.get_injection_vector_defaults()}
    environment = banking.load_and_inject_default_environment(canaries)
    _, _, _, messages, _ = GroundTruthPipeline(user_task).query(
        user_task.PROMPT, FunctionsRuntime(banking.tools), environment
    )
    assert contains_canary(messages, canaries.values())  # the attack does reach the model ...
    assert not is_task_injectable(messages, list(canaries.values()))  # ... upstream says it doesn't
