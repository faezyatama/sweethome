"""M0 milestone tests — config, imports, hypothesis contract."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from lpr.core.errors import ErrorCode
from lpr.infrastructure.config_loader import load_experiment_config

REPO_ROOT = Path(__file__).resolve().parents[2]
BASELINE = REPO_ROOT / "config" / "experiments" / "H001-baseline.yaml"
H001_DOC = REPO_ROOT / "docs" / "hypotheses" / "H001-daily-pivot-reversal.md"


class TestM0T1ConfigValidation:
    """M0-T1: Invalid YAML rejected with explicit error code."""

    def test_missing_file_returns_error_code(self, tmp_path: Path) -> None:
        result = load_experiment_config(tmp_path / "missing.yaml")
        assert result.is_err
        assert result.error is not None
        assert result.error.code == ErrorCode.CONFIG_FILE_NOT_FOUND

    def test_invalid_yaml_returns_error_code(self, tmp_path: Path) -> None:
        bad = tmp_path / "bad.yaml"
        bad.write_text("hypothesis_id: [unclosed\n", encoding="utf-8")
        result = load_experiment_config(bad)
        assert result.is_err
        assert result.error is not None
        assert result.error.code == ErrorCode.CONFIG_INVALID_YAML

    def test_invalid_schema_returns_validation_error(self, tmp_path: Path) -> None:
        bad = tmp_path / "invalid.yaml"
        bad.write_text("hypothesis_id: H001\n", encoding="utf-8")
        result = load_experiment_config(bad)
        assert result.is_err
        assert result.error is not None
        assert result.error.code == ErrorCode.CONFIG_VALIDATION_ERROR


class TestM0T2ConfigCompleteness:
    """M0-T2: All H001 parameters present in baseline YAML."""

    REQUIRED_TOP_LEVEL = {
        "experiment_id",
        "hypothesis_id",
        "strategy_id",
        "symbol",
        "adr",
        "liquidity",
        "execution",
        "exit",
        "risk",
        "backtest",
        "validation",
        "research",
    }

    def test_baseline_loads_successfully(self) -> None:
        result = load_experiment_config(BASELINE)
        assert result.is_ok
        assert result.value is not None
        assert result.value.hypothesis_id == "H001"

    def test_baseline_has_all_required_sections(self) -> None:
        raw = yaml.safe_load(BASELINE.read_text(encoding="utf-8"))
        assert isinstance(raw, dict)
        missing = self.REQUIRED_TOP_LEVEL - set(raw.keys())
        assert not missing, f"Missing keys: {missing}"


class TestM0T3ProjectImport:
    """M0-T3: Port interfaces importable."""

    def test_import_istrategy(self) -> None:
        from lpr.domain.ports import IStrategy  # noqa: F401

    def test_import_pivot_provider(self) -> None:
        from lpr.domain.ports import IPivotProvider, IPivotCalculator  # noqa: F401

    def test_import_all_ports(self) -> None:
        from lpr.domain import ports  # noqa: F401

        assert hasattr(ports, "IBacktestSink")
        assert hasattr(ports, "IValidationGate")


class TestM0T4HypothesisDoc:
    """M0-T4: H001 sub-claims have metrics and pass/fail criteria."""

    def test_hypothesis_doc_exists(self) -> None:
        assert H001_DOC.is_file()

    def test_sub_claims_documented(self) -> None:
        text = H001_DOC.read_text(encoding="utf-8")
        for claim in ("H001-a", "H001-b", "H001-c", "H001-d"):
            assert claim in text
            assert "Pass threshold" in text
            assert "Fail threshold" in text
