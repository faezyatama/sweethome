"""YAML-backed Research ID registry — config/research/."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

import yaml

from lpr.core.errors import ErrorCode
from lpr.core.result import DomainError, Result
from lpr.domain.enums import ResearchExperimentStatus
from lpr.domain.research.research_experiment import ResearchExperiment
from lpr.infrastructure.research_config_loader import (
    config_to_experiment,
    experiment_to_yaml_dict,
    load_research_experiment_config,
    load_research_registry_index,
)


class YamlResearchRegistry:
    """
    File-based experiment registry.

    Index: config/research/registry.yaml
    Entries: config/research/experiments/RID-XXX.yaml
    """

    def __init__(self, registry_root: Path) -> None:
        self._root = registry_root
        self._index_path = registry_root / "registry.yaml"
        self._experiments_dir = registry_root / "experiments"

    def save(self, experiment: ResearchExperiment) -> Result[None]:
        path = self._experiments_dir / f"{experiment.research_id}.yaml"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = experiment_to_yaml_dict(experiment)
            path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
            self._ensure_index_entry(experiment.research_id)
            return Result.ok(None)
        except OSError as exc:
            return Result.err(
                DomainError(ErrorCode.CONFIG_INVALID_YAML, f"Cannot save RID: {exc}")
            )

    def find_by_id(self, research_id: str) -> Result[ResearchExperiment]:
        path = self._experiments_dir / f"{research_id}.yaml"
        loaded = load_research_experiment_config(path)
        if loaded.is_err:
            return Result.err(loaded.error)  # type: ignore[arg-type]
        assert loaded.value is not None
        exp = config_to_experiment(loaded.value)
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            sample = raw.get("sample_count", 0)
            result = raw.get("primary_result")
            return Result.ok(
                replace(
                    exp,
                    sample_count=int(sample or 0),
                    primary_result=str(result) if result else None,
                )
            )
        return Result.ok(exp)

    def list_all(self) -> Result[Sequence[ResearchExperiment]]:
        index = load_research_registry_index(self._index_path)
        if index.is_err:
            return Result.err(index.error)  # type: ignore[arg-type]
        assert index.value is not None
        out: list[ResearchExperiment] = []
        for rel in index.value.experiments:
            rid_path = self._root / rel
            if not rid_path.is_file():
                rid_path = self._experiments_dir / Path(rel).name
            if not rid_path.is_file():
                continue
            loaded = load_research_experiment_config(rid_path)
            if loaded.is_err or loaded.value is None:
                continue
            exp = config_to_experiment(loaded.value)
            raw = yaml.safe_load(rid_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                exp = replace(
                    exp,
                    sample_count=int(raw.get("sample_count", 0) or 0),
                    primary_result=str(raw["primary_result"])
                    if raw.get("primary_result")
                    else None,
                )
            out.append(exp)
        return Result.ok(tuple(out))

    def update_run_result(
        self,
        research_id: str,
        *,
        sample_count: int,
        primary_result: str | None,
        status: str,
    ) -> Result[None]:
        found = self.find_by_id(research_id)
        if found.is_err:
            return Result.err(found.error)  # type: ignore[arg-type]
        assert found.value is not None
        status_map = {
            "draft": ResearchExperimentStatus.DRAFT,
            "running": ResearchExperimentStatus.RUNNING,
            "complete": ResearchExperimentStatus.COMPLETE,
            "inconclusive": ResearchExperimentStatus.INCONCLUSIVE,
            "failed": ResearchExperimentStatus.FAILED,
        }
        updated = replace(
            found.value,
            sample_count=sample_count,
            primary_result=primary_result,
            status=status_map.get(status, found.value.status),
            last_run_at=datetime.now(timezone.utc),
        )
        return self.save(updated)

    def _ensure_index_entry(self, research_id: str) -> None:
        rel = f"experiments/{research_id}.yaml"
        if self._index_path.is_file():
            index = load_research_registry_index(self._index_path)
            if index.is_ok and index.value is not None:
                exps = list(index.value.experiments)
                if rel not in exps:
                    exps.append(rel)
                    payload = {"version": index.value.version, "experiments": exps}
                    self._index_path.write_text(
                        yaml.safe_dump(payload, sort_keys=False), encoding="utf-8"
                    )
                return
        payload = {"version": "1.0.0", "experiments": [rel]}
        self._index_path.parent.mkdir(parents=True, exist_ok=True)
        self._index_path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
