# Strategy Plugins

Each strategy is an **isolated plugin** — never modify an existing strategy to add a new one.

## Layout (M3+)

```
strategies/
├── README.md                          ← this file
├── daily_pivot_reversal_v1/           ← H001 (M3)
│   ├── __init__.py
│   └── strategy.py                    ← implements IStrategy
├── h002_example_v1/                   ← future strategy
│   └── strategy.py
└── ...
```

## Contract

Every strategy MUST:

1. Implement `IStrategy` from `lpr.domain.ports`
2. Expose stable `strategy_id` and `hypothesis_id` properties
3. Live in its own package — no shared mutable state between strategies
4. Depend on Domain value objects and ports only — no adapters, no MT5
5. Register in `composition_root.py` via `IStrategyRegistry` — one line per strategy

## Adding Strategy #101

```python
# composition_root.py ONLY — no edits to RunBacktest, RunOptimization, or other strategies

STRATEGY_BUILDERS: dict[str, Callable[[], IStrategy]] = {
    "daily-pivot-reversal-v1": DailyPivotReversalStrategy,
    # "h101-my-strategy-v1": H101MyStrategy,  ← add this line
}
```

## What Strategies Must NOT Do

- Import `MetaTrader5`, `sqlite3`, `pandas`, or any adapter package
- Compute pivot/ADR inline if a port exists — inject `IPivotProvider`, `IADRProvider`
- Call `OrderSend` or any broker API
- Modify global registries at import time

## AI Integration (V2+)

Strategies MAY consume `FeatureVector` from an injected `IFeatureProvider`.
They MUST NOT import PyTorch, scikit-learn, or ONNX — those live in adapter packages.

## Related

- [LONGEVITY-PRINCIPLES.md](../../docs/architecture/LONGEVITY-PRINCIPLES.md)
- [ARCHITECTURE.md §4 Plugin Architecture](../../docs/architecture/ARCHITECTURE.md#4-plugin-architecture)
