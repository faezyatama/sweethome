"""Longevity and plugin architecture self-review tests (M0)."""

from __future__ import annotations


class TestLongevityPorts:
    """Verify ports required for multi-strategy, multi-broker, AI-ready architecture."""

    def test_strategy_registry_port(self) -> None:
        from lpr.domain.ports import IStrategyRegistry  # noqa: F401

    def test_broker_registry_port(self) -> None:
        from lpr.domain.ports import IBrokerRegistry, IBrokerAdapter  # noqa: F401

    def test_execution_adapter_port(self) -> None:
        from lpr.domain.ports import IExecutionAdapter, IPlatformAdapter  # noqa: F401

    def test_ai_feature_provider_port(self) -> None:
        from lpr.domain.ports import IFeatureProvider, IFilter  # noqa: F401

    def test_portfolio_provider_port(self) -> None:
        from lpr.domain.ports import IPortfolioProvider  # noqa: F401

    def test_strategy_has_stable_identity(self) -> None:
        from lpr.domain.ports.strategy import IStrategy

        assert hasattr(IStrategy, "strategy_id")
        assert hasattr(IStrategy, "hypothesis_id")


class TestLongevityValueObjects:
    def test_feature_vector_is_data_only(self) -> None:
        from lpr.domain.value_objects import FeatureVector

        fields = {f.name for f in FeatureVector.__dataclass_fields__.values()}
        assert fields == {"symbol", "timestamp", "provider_id", "features"}

    def test_strategy_metadata_exists(self) -> None:
        from lpr.domain.value_objects import StrategyMetadata  # noqa: F401

    def test_broker_identity_exists(self) -> None:
        from lpr.domain.value_objects import BrokerIdentity  # noqa: F401


class TestCompositionRootRegistries:
    def test_plugin_registries_skeleton(self) -> None:
        from lpr.cli.composition_root import CompositionRoot, PluginRegistries, build_composition_root

        root = build_composition_root()
        assert isinstance(root, CompositionRoot)
        assert isinstance(root.registries, PluginRegistries)
        assert root.registries.strategies is None
