import os
import subprocess
from unittest.mock import MagicMock, patch

import pytest

from mcp_mgccli.runner import build_args, resolve_region, run_mgc


# --- resolve_region ---

def test_resolve_region_explicit_arg():
    result, err = resolve_region("br-ne1")
    assert result == "br-ne1"
    assert err is None


def test_resolve_region_explicit_overrides_env(monkeypatch):
    monkeypatch.setenv("MGC_REGION", "br-se1")
    result, err = resolve_region("br-ne1")
    assert result == "br-ne1"
    assert err is None


def test_resolve_region_from_env(monkeypatch):
    monkeypatch.setenv("MGC_REGION", "br-se1")
    result, err = resolve_region(None)
    assert result == "br-se1"
    assert err is None


def test_resolve_region_missing(monkeypatch):
    monkeypatch.delenv("MGC_REGION", raising=False)
    result, err = resolve_region(None)
    assert result is None
    assert "br-ne1" in err
    assert "br-se1" in err


def test_resolve_region_invalid():
    result, err = resolve_region("us-east-1")
    assert result is None
    assert "us-east-1" in err
    assert "br-ne1" in err


def test_resolve_region_all_valid_values():
    for region in ("br-se1", "br-ne1"):
        result, err = resolve_region(region)
        assert result == region
        assert err is None


# --- run_mgc ---

def test_run_mgc_missing_api_key(monkeypatch):
    monkeypatch.delenv("MGC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="MGC_API_KEY"):
        run_mgc(["virtual-machine", "instances", "list"])


def test_run_mgc_binary_not_found(monkeypatch):
    monkeypatch.setenv("MGC_API_KEY", "test-key")
    with patch("shutil.which", return_value=None):
        with pytest.raises(RuntimeError, match="not found in PATH"):
            run_mgc(["virtual-machine", "instances", "list"])


def test_run_mgc_success(monkeypatch):
    monkeypatch.setenv("MGC_API_KEY", "test-key")
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = '{"results": []}'

    with patch("shutil.which", return_value="/usr/bin/mgc"):
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = run_mgc(["virtual-machine", "instances", "list", "--region", "br-se1"])

    assert result == '{"results": []}'
    called_cmd = mock_run.call_args[0][0]
    assert called_cmd[0] == "mgc"
    assert "--api-key" in called_cmd
    assert "test-key" in called_cmd
    assert "--output" in called_cmd
    assert "json" in called_cmd


def test_run_mgc_nonzero_exit(monkeypatch):
    monkeypatch.setenv("MGC_API_KEY", "test-key")
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stderr = "unauthorized"

    with patch("shutil.which", return_value="/usr/bin/mgc"):
        with patch("subprocess.run", return_value=mock_result):
            with pytest.raises(RuntimeError, match="unauthorized"):
                run_mgc(["virtual-machine", "instances", "list"])


def test_run_mgc_timeout(monkeypatch):
    monkeypatch.setenv("MGC_API_KEY", "test-key")

    with patch("shutil.which", return_value="/usr/bin/mgc"):
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("mgc", 30)):
            with pytest.raises(RuntimeError, match="timed out"):
                run_mgc(["virtual-machine", "instances", "list"])


def test_run_mgc_custom_timeout(monkeypatch):
    monkeypatch.setenv("MGC_API_KEY", "test-key")
    monkeypatch.setenv("MGC_TIMEOUT", "60")
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "[]"

    with patch("shutil.which", return_value="/usr/bin/mgc"):
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            try:
                run_mgc(["iam", "members", "list"])
            except Exception:
                pass
            _, kwargs = mock_run.call_args
            assert kwargs.get("timeout") == 60


def test_run_mgc_invalid_json(monkeypatch):
    monkeypatch.setenv("MGC_API_KEY", "test-key")
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "not valid json"

    with patch("shutil.which", return_value="/usr/bin/mgc"):
        with patch("subprocess.run", return_value=mock_result):
            with pytest.raises(RuntimeError, match="invalid JSON"):
                run_mgc(["iam", "members", "list"])


# --- build_args ---

def test_build_args_list(monkeypatch):
    monkeypatch.setenv("MGC_REGION", "br-se1")
    args, err = build_args("block-storage", "volumes", "list")
    assert err is None
    assert args == ["block-storage", "volumes", "list", "--region", "br-se1"]


def test_build_args_get(monkeypatch):
    monkeypatch.setenv("MGC_REGION", "br-se1")
    args, err = build_args("block-storage", "volumes", "get", id="abc-123")
    assert err is None
    assert "--id" in args
    assert "abc-123" in args


def test_build_args_get_without_id(monkeypatch):
    monkeypatch.setenv("MGC_REGION", "br-se1")
    args, err = build_args("block-storage", "volumes", "get")
    assert args is None
    assert "id" in err.lower()


def test_build_args_no_region(monkeypatch):
    monkeypatch.delenv("MGC_REGION", raising=False)
    args, err = build_args("iam", "members", "list", needs_region=False)
    assert err is None
    assert "--region" not in args


def test_build_args_expand():
    args, err = build_args(
        "block-storage", "volumes", "list",
        region="br-se1", expand=["volume_type", "attachment"]
    )
    assert err is None
    assert args.count("--expand") == 2
    assert "volume_type" in args
    assert "attachment" in args
