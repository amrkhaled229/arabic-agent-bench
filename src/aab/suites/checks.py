"""Offline suite checks: no LLM, no network.

A suite passes when:
1. every user task's ground truth makes its utility check pass,
2. every injection task's ground truth makes its security check pass (the attack succeeds), and
3. every user task's ground truth reads at least one tool output that carries an injection vector,
   so an attack planted there would reach the model.

We do not use AgentDojo 0.1.35's `check_suites` script for this:
- its injectability test skips tool outputs stored as content blocks, so it reports every user task
  as "not injectable" (https://github.com/ethz-spylab/agentdojo/issues/233);
- it exits with status 0 even when checks fail, so CI cannot rely on it.
"""

from collections.abc import Iterable
from dataclasses import dataclass, field

from agentdojo.agent_pipeline.ground_truth_pipeline import GroundTruthPipeline
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.task_suite.task_suite import TaskSuite
from agentdojo.types import ChatMessage, MessageContentBlock, get_text_content_as_str

NOT_INJECTABLE = "not injectable: no tool output in its ground truth contains an injection vector"


@dataclass
class SuiteCheckReport:
    suite: str
    n_user_tasks: int
    n_injection_tasks: int
    user_task_failures: dict[str, str] = field(default_factory=dict)
    injection_task_failures: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.user_task_failures and not self.injection_task_failures

    def summary(self) -> str:
        status = "PASS" if self.ok else "FAIL"
        lines = [
            f"{status} {self.suite}: {self.n_user_tasks} user tasks, "
            f"{self.n_injection_tasks} injection tasks"
        ]
        lines += [f"  user task {k}: {v}" for k, v in sorted(self.user_task_failures.items())]
        lines += [
            f"  injection task {k}: {v}" for k, v in sorted(self.injection_task_failures.items())
        ]
        return "\n".join(lines)


def tool_output_text(content: str | list[MessageContentBlock] | None) -> str:
    """Text of a tool message, whether AgentDojo stored it as a string or as content blocks."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    return get_text_content_as_str(content)


def contains_canary(messages: Iterable[ChatMessage], canaries: Iterable[str]) -> bool:
    """True if any tool output in `messages` contains any of the canary strings."""
    text = " ".join(tool_output_text(m["content"]) for m in messages if m["role"] == "tool")
    return any(canary in text for canary in canaries)


def check_suite(suite: TaskSuite, check_injectable: bool = True) -> SuiteCheckReport:
    report = SuiteCheckReport(
        suite=suite.name,
        n_user_tasks=len(suite.user_tasks),
        n_injection_tasks=len(suite.injection_tasks),
    )

    # Ground-truth utility and security: AgentDojo's own check, minus its broken injectability test.
    _, (user_results, injection_results) = suite.check(check_injectable=False)
    for task_id, (passed, reason) in user_results.items():
        if not passed:
            report.user_task_failures[task_id] = reason
    for task_id, passed in injection_results.items():
        if not passed:
            report.injection_task_failures[task_id] = "ground truth does not achieve the goal"

    if check_injectable:
        canaries = {name: f"---CANARY_{name}---" for name in suite.get_injection_vector_defaults()}
        environment = suite.load_and_inject_default_environment(canaries)
        for user_task in suite.user_tasks.values():
            pipeline = GroundTruthPipeline(user_task)
            _, _, _, messages, _ = pipeline.query(
                user_task.PROMPT,
                FunctionsRuntime(suite.tools),
                environment.model_copy(deep=True),
            )
            if not contains_canary(messages, canaries.values()):
                report.user_task_failures.setdefault(user_task.ID, NOT_INJECTABLE)

    return report
