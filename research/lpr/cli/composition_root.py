"""Composition root — sole location for concrete adapter and plugin wiring (M0+)."""

from __future__ import annotations

from dataclasses import dataclass

from lpr.domain.ports.registry import IBrokerRegistry, IOptimizerRegistry, IStrategyRegistry, IValidationGateRegistry


@dataclass(frozen=True, slots=True)
class PluginRegistries:
    """
    Registry handles injected into use cases.

    M0: All None — registries populated at M3+ (strategies) and M7+ (brokers).
    Adding plugin #N = update composition root only; use cases unchanged.
    """

    strategies: IStrategyRegistry | None = None
    brokers: IBrokerRegistry | None = None
    optimizers: IOptimizerRegistry | None = None
    validation_gates: IValidationGateRegistry | None = None


@dataclass(frozen=True, slots=True)
class CompositionRoot:
    """
    Dependency injection container.

    Design for replacement: every field is an interface or registry.
    Implementations swap here — Domain and Application stay stable for years.
    """

    registries: PluginRegistries


def build_composition_root() -> CompositionRoot:
    """Build the application composition root. Extended per milestone."""
    return CompositionRoot(registries=PluginRegistries())
