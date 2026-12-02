from collections.abc import Iterator
from pathlib import Path

import pytest

from aab import __version__
from aab.cli import main
from aab.settings import Settings, get_settings


@pytest.fixture(autouse=True)
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Run each test in an empty folder with no secrets in the environment or a .env file."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("HF_TOKEN", raising=False)
    get_settings.cache_clear()
    yield tmp_path
    get_settings.cache_clear()


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == f"aab {__version__}"


def test_info_reports_versions_but_never_secret_values(
    isolated_env: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (isolated_env / ".env").write_text("GEMINI_API_KEY=not-a-real-key-123\n")
    assert main(["info"]) == 0
    out = capsys.readouterr().out
    assert "agentdojo 0.1.35" in out
    assert "GEMINI_API_KEY set: True" in out
    assert "HF_TOKEN set: False" in out
    assert "not-a-real-key-123" not in out


def test_empty_values_copied_from_env_example_count_as_unset(isolated_env: Path) -> None:
    (isolated_env / ".env").write_text("GEMINI_API_KEY=\nHF_TOKEN=\n")
    settings = Settings()
    assert settings.gemini_api_key is None
    assert settings.hf_token is None


def test_secret_is_masked_in_repr(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "not-a-real-key-456")
    settings = Settings()
    assert "not-a-real-key-456" not in repr(settings)
    assert settings.gemini_api_key is not None
    assert settings.gemini_api_key.get_secret_value() == "not-a-real-key-456"


def test_check_suites_exit_code_reflects_result() -> None:
    assert main(["check-suites", "-v", "v1.2.2", "-s", "banking"]) == 0
