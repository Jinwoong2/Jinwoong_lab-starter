from pathlib import Path
import runpy


MODULE_PATH = Path(__file__).parents[1] / "5교시" / "결함샘플_publish_gate_buggy.py"
check_public_leak_buggy = runpy.run_path(str(MODULE_PATH))["check_public_leak_buggy"]


def test_check_public_leak_returns_empty_for_missing_text() -> None:
    assert check_public_leak_buggy(None, ["INTERNAL_OPS"]) == []
    assert check_public_leak_buggy("", ["INTERNAL_OPS"]) == []


def test_check_public_leak_collects_each_keyword_once_in_document_order() -> None:
    result = check_public_leak_buggy(
        "Soft-Delete policy\nQUARANTINE process\nSoft-Delete reminder",
        ["QUARANTINE", "Soft-Delete", "QUARANTINE"],
    )

    assert result == ["Soft-Delete", "QUARANTINE"]
