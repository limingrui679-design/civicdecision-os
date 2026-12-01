"""Preserve public observations and never turn access-denied traffic into numeric zero."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest.mock import patch

import pytest

script = Path(__file__).resolve().parents[1] / "scripts" / "collect_github_funnel.py"
spec = spec_from_file_location("collect_github_funnel", script)
assert spec is not None and spec.loader is not None
collector = module_from_spec(spec)
spec.loader.exec_module(collector)


def response(path, token):
    if path.endswith("/traffic/views"):
        raise collector.TrafficAccessDenied(path)
    if "/traffic/" in path or "/releases?" in path:
        return []
    return {"stargazers_count": 8, "forks_count": 2, "subscribers_count": 1, "open_issues_count": 0}


def test_partial_snapshot_retains_observed_values():
    with patch.object(collector, "request_json", side_effect=response):
        report = collector.collect("demo/project", "mock", allow_partial_traffic=True)
    assert report["traffic_availability"] == {
        "state": "partial",
        "permission_denied": ["views_14_days"],
    }
    assert report["signals"]["views_14_days"] is None
    assert report["signals"]["popular_paths"] == []
    assert report["signals"]["stars"] == 8


def test_strict_snapshot_propagates_permission_error():
    with (
        patch.object(collector, "request_json", side_effect=response),
        pytest.raises(collector.TrafficAccessDenied),
    ):
        collector.collect("demo/project", "mock")


def test_other_failures_remain_errors():
    with (
        patch.object(collector, "request_json", side_effect=RuntimeError("rate limit")),
        pytest.raises(RuntimeError, match="rate limit"),
    ):
        collector.collect("demo/project", "mock", allow_partial_traffic=True)
