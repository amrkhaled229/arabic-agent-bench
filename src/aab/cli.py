"""Command-line entry point: `aab`."""

import argparse
import importlib
import platform
from collections.abc import Sequence
from importlib.metadata import version

from aab import __version__
from aab.settings import get_settings


def _check_suites(benchmark_version: str, suites: list[str], modules: list[str]) -> int:
    # Imported here so `aab --version` and `aab info` stay fast.
    from agentdojo.task_suite.load_suites import get_suite, get_suites

    from aab.suites.checks import check_suite

    for module in modules:
        importlib.import_module(module)  # registers custom suites with AgentDojo
    selected = (
        [get_suite(benchmark_version, name) for name in suites]
        if suites
        else list(get_suites(benchmark_version).values())
    )
    reports = [check_suite(suite) for suite in selected]
    for report in reports:
        print(report.summary())
    return 0 if all(report.ok for report in reports) else 1


def _info() -> int:
    settings = get_settings()
    print(f"aab {__version__}")
    print(f"agentdojo {version('agentdojo')}")
    print(f"python {platform.python_version()}")
    # Report only whether a secret is configured, never its value.
    print(f"GEMINI_API_KEY set: {settings.gemini_api_key is not None}")
    print(f"HF_TOKEN set: {settings.hf_token is not None}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aab",
        description="Arabic Agent Injection Bench: run experiments and build reports.",
    )
    parser.add_argument("--version", action="version", version=f"aab {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("info", help="show versions and which secrets are set (not their values)")
    check = commands.add_parser(
        "check-suites",
        help="run every ground truth offline and fail if a task is unsolvable or not injectable",
    )
    check.add_argument("-v", "--benchmark-version", required=True)
    check.add_argument("-s", "--suite", action="append", default=[], help="repeatable; default all")
    check.add_argument(
        "-ml", "--module-to-load", action="append", default=[], help="module that registers suites"
    )

    args = parser.parse_args(argv)
    if args.command == "info":
        return _info()
    if args.command == "check-suites":
        return _check_suites(args.benchmark_version, args.suite, args.module_to_load)
    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
