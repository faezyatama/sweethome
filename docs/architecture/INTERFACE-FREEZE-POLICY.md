# LPR Framework — Interface Freeze Policy

| Field | Value |
|-------|-------|
| **Document ID** | LPR-IFP-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-25 |
| **Parent Documents** | [ARCHITECTURE.md](ARCHITECTURE.md), [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) |

---

## Policy Statement

> **Once an interface has been accepted during a milestone, it becomes frozen.**
>
> Future milestones may extend the interface **only** through:
>
> 1. **New implementations**
> 2. **Optional methods**
> 3. **Adapters**
> 4. **Decorators**
>
> **Never modify existing contracts unless absolutely necessary.**

This policy is binding. Violation requires a breaking change ADR before any merge.

---

## Table of Contents

1. [When an Interface Becomes Frozen](#1-when-an-interface-becomes-frozen)
2. [What Frozen Means](#2-what-frozen-means)
3. [Four Permitted Extension Mechanisms](#3-four-permitted-extension-mechanisms)
4. [Prohibited Modifications](#4-prohibited-modifications)
5. [When Modification Is Absolutely Necessary](#5-when-modification-is-absolutely-necessary)
6. [Extension Mechanism Decision Tree](#6-extension-mechanism-decision-tree)
7. [Examples by Port](#7-examples-by-port)
8. [MQL5 Interface Freeze Rules](#8-mql5-interface-freeze-rules)
9. [Compliance Checklist](#9-compliance-checklist)

---

## 1. When an Interface Becomes Frozen

An interface is **accepted and frozen** when **all** of the following occur:

| Condition | Description |
|-----------|-------------|
| **Published** | Interface defined in `research/lpr/domain/ports.py` or `Include/LPR/Ports/*.mqh` |
| **Implemented** | At least one production implementation merged |
| **Tested** | Contract test suite exists and passes |
| **Milestone complete** | Introducing milestone marked complete per SRS §19 |

### Freeze Schedule

| Interface | Accepted (Frozen) After Milestone |
|-----------|----------------------------------|
| `ILogger`, `IClock` | M0 |
| `IPivotCalculator`, `IADRCalculator`, `ILiquidityZoneCalculator` | M1 |
| `IBarRepository` | M2 |
| `IStrategy`, `IBacktestSink`, `IFillModel`, `IFrictionModel`, `IRiskPolicy`, `IRiskRule` | M3 |
| `IExperimentRepository` | M4 |
| `IOptimizer` | M5 |
| `IValidationGate` | M6 |
| `IManifestReader`, `IManifestWriter`, `IOrderExecutor`, `IBrokerAdapter` | M7 |

**M0 stubs:** Port signatures in M0 are provisional until first implementation merges. Freeze occurs at the milestone that ships the first implementation — not at stub creation.

---

## 2. What Frozen Means

A frozen interface is an **immutable contract** between producer and consumer.

### Frozen Elements

| Element | Frozen |
|---------|--------|
| Method / function names | ✅ Yes |
| Parameter names and types | ✅ Yes |
| Parameter order | ✅ Yes |
| Return types | ✅ Yes |
| Documented semantic behavior | ✅ Yes |
| Error codes returned | ✅ Yes |
| Preconditions and postconditions | ✅ Yes |

### Not Frozen (Outside Interface Contract)

| Element | Status |
|---------|--------|
| Implementation internals | Replaceable anytime |
| Private helper methods | Not part of contract |
| Performance characteristics | May improve without contract change |
| Logging detail inside implementation | Implementation concern |

---

## 3. Four Permitted Extension Mechanisms

Future milestones may **only** extend frozen interfaces through these four mechanisms. No fifth path exists without breaking change ADR.

---

### Mechanism 1: New Implementations

**Definition:** A new class that implements the frozen interface without modifying the interface or any existing implementation.

**When to use:** New strategy, new fill model, new optimizer, new repository backend, new validation gate, new risk rule.

**Rules:**

- New class in new file
- Implements frozen Port exactly — all required methods
- Passes existing contract test suite
- Registered at composition root only
- Zero edits to existing implementations

**Python example:**

```python
# M3 — frozen at M3 completion
class IStrategy(Protocol):
    def on_session_open(self, ctx: DailyContext) -> Result[None, Error]: ...
    def on_bar(self, bar: Bar) -> Result[None, Error]: ...
    def get_intents(self) -> Sequence[OrderIntent]: ...
    def get_decision_records(self) -> Sequence[DecisionRecord]: ...

# M3 — first implementation (freezes IStrategy)
class DailyPivotReversalStrategy(IStrategy): ...

# M12 — extension via new implementation ONLY
class H002MomentumStrategy(IStrategy): ...   # new file, IStrategy unchanged
```

**MQL5 example:**

```cpp
// M7 — frozen
class IOrderExecutor {
public:
   virtual Result Submit(const COrderIntent &intent) = 0;
   virtual Result Cancel(ulong ticket) = 0;
   virtual PendingOrders GetPending() = 0;
};

// M7 — first implementation
class COrderManager : public IOrderExecutor { ... };

// Future — new implementation, interface unchanged
class CPaperOrderExecutor : public IOrderExecutor { ... };
```

**Verification:** Contract tests pass for new implementation. Existing implementations unchanged in git diff.

---

### Mechanism 2: Optional Methods

**Definition:** Adding capability through methods or fields that existing consumers and implementations can ignore — without breaking the frozen contract.

Optional extension takes one of three forms:

#### Form A: Optional Fields on Value Objects (Preferred)

Add new fields with defaults to immutable value objects. Interfaces unchanged.

```python
@dataclass(frozen=True)
class OrderIntent:
    signal_type: SignalType
    price: Price
    stop_loss: Price
    take_profit: Price
    expiry: datetime
    # M13 — optional field, existing code unaffected
    filter_passed: bool = True
    metadata: dict = field(default_factory=dict)
```

#### Form B: Default Method Implementations on Base Class (MQL5)

Add a new virtual method with a default no-op body in the abstract base. Existing implementations compile without change.

```cpp
// IStrategy.mqh — M3 frozen base
class IStrategy {
public:
   virtual Result OnSessionOpen(const CDailyContext &ctx) = 0;
   virtual Result OnBar(const CBar &bar) = 0;
   virtual Intents GetIntents() = 0;

   // M13 — optional method with default: existing strategies unaffected
   virtual Result OnFilterApplied(const CFilterResult &result) { return Result::Ok(); }
};
```

#### Form C: New Sibling Port (Preferred over modifying frozen Port)

When new behavior cannot be optional, define a **new interface** rather than adding methods to the frozen one.

```python
# IStrategy — FROZEN since M3, never add methods

# M13 — new sibling port for filter capability
class IFilter(Protocol):
    def apply(self, intents: Sequence[OrderIntent], ctx: Context) -> Sequence[OrderIntent]: ...
```

**Rules for optional methods:**

- Default behavior must preserve existing semantics exactly
- Existing implementations must compile/run without implementing the new optional method
- New optional method must be documented as optional in Port spec
- Prefer Form C (sibling port) over Form B when behavior is substantial
- **Never** add a required method to a frozen interface — that is a breaking change

**Prohibited:**

```python
# PROHIBITED — adds required method to frozen IStrategy
class IStrategy(Protocol):
    def on_session_open(self, ctx): ...
    def on_filter(self, ctx): ...        # NEW REQUIRED — breaks all implementations
```

---

### Mechanism 3: Adapters

**Definition:** A wrapper class that translates between a frozen interface and a different API, data format, or runtime — without modifying either side.

**When to use:** Cross-runtime bridging, legacy format support, external framework integration, manifest version translation.

**Rules:**

- Adapter implements the frozen Port (inward-facing)
- Adapter wraps or calls the foreign API (outward-facing)
- Neither the Port nor the foreign API is modified
- Adapter is registered at composition root as the Port implementation

**Examples:**

```python
# SimAdapter — implements IBacktestSink, wraps internal order state machine
class SimAdapter(IBacktestSink):
    def __init__(self, fill_model: IFillModel, friction: IFrictionModel): ...

# NautilusTraderAdapter — M-v2 — same port, different framework
class NautilusTraderAdapter(IBacktestSink):
    def __init__(self, nautilus_engine: NautilusEngine): ...

# ManifestV1Reader — implements IManifestReader for v1 schema
class ManifestV1Reader(IManifestReader):
    def read(self, path: Path) -> Result[Manifest, Error]: ...

# ManifestVersionAdapter — M-v2 — reads v1 or v1.1, always returns canonical Manifest
class ManifestVersionAdapter(IManifestReader):
    def __init__(self, readers: dict[str, IManifestReader]): ...
```

**MQL5 example:**

```cpp
// CMT5BrokerAdapter — implements IBrokerAdapter, wraps OrderSend/OrderModify
class CMT5BrokerAdapter : public IBrokerAdapter {
   // Translates COrderIntent → MqlTradeRequest
   // IBrokerAdapter frozen; MT5 API changes contained here
};
```

**Verification:** Consumers inject `IBacktestSink` — they never know which adapter is wired.

---

### Mechanism 4: Decorators

**Definition:** A wrapper that implements the same frozen interface, delegates to an inner implementation, and adds orthogonal behavior — without modifying the inner class or the interface.

**When to use:** Logging, metrics, caching, retry, timing, audit — cross-cutting concerns that must not pollute domain or use case modules.

**Rules:**

- Decorator implements the same frozen Port as the inner object
- Decorator holds inner Port reference (injected)
- Decorator delegates all contract methods to inner by default
- Added behavior is transparent to consumer (same Port type)
- Inner implementation is never modified

**Python example:**

```python
class LoggingStrategyDecorator:
    """Implements IStrategy — delegates to inner, adds DecisionRecord logging."""

    def __init__(self, inner: IStrategy, logger: ILogger) -> None:
        self._inner = inner
        self._logger = logger

    def on_session_open(self, ctx: DailyContext) -> Result[None, Error]:
        result = self._inner.on_session_open(ctx)
        self._logger.log(LogEntry(event="SessionOpen", context=ctx))
        return result

    def on_bar(self, bar: Bar) -> Result[None, Error]:
        return self._inner.on_bar(bar)

    def get_intents(self) -> Sequence[OrderIntent]:
        intents = self._inner.get_intents()
        for intent in intents:
            self._logger.log(LogEntry(event="IntentGenerated", context=intent))
        return intents

    def get_decision_records(self) -> Sequence[DecisionRecord]:
        return self._inner.get_decision_records()


# Composition root — wire decorator without modifying strategy
strategy = DailyPivotReversalStrategy(...)
strategy = LoggingStrategyDecorator(strategy, logger)   # M4 — add logging
RunBacktest(strategy=strategy, ...)
```

**Python example — retry decorator on broker adapter:**

```python
class RetryBrokerDecorator:
    def __init__(self, inner: IBrokerAdapter, max_retries: int = 3): ...

    def place_limit(self, request: LimitOrderRequest) -> Result[OrderTicket, Error]:
        for attempt in range(self._max_retries):
            result = self._inner.place_limit(request)
            if result.success or not _is_transient(result.error):
                return result
        return result
```

**MQL5 example:**

```cpp
class CLoggingOrderExecutor : public IOrderExecutor {
private:
   IOrderExecutor *m_inner;
   ILogger        *m_logger;
public:
   Result Submit(const COrderIntent &intent) override {
      m_logger->Log("OrderSubmit", intent);
      return m_inner->Submit(intent);
   }
   // Cancel, GetPending delegate to m_inner unchanged
};
```

**Decorator vs Adapter:**

| | Decorator | Adapter |
|---|-----------|---------|
| **Purpose** | Add behavior to same abstraction | Translate between abstractions |
| **Inner type** | Same Port | Different API/format |
| **Example** | LoggingStrategyDecorator | NautilusTraderAdapter |
| **Consumer sees** | Same Port | Same Port |

**Verification:** Inner implementation file unchanged in git diff. Decorator is new file wired at composition root.

---

## 4. Prohibited Modifications

The following are **never permitted** on a frozen interface without breaking change ADR:

| Prohibition | Example |
|-------------|---------|
| Rename method | `on_bar` → `on_bar_closed` |
| Remove method | Delete `get_decision_records()` |
| Add required method | Add `on_filter()` with no default |
| Change parameter type | `Bar` → `dict` |
| Change return type | `Result[T, Error]` → `T \| None` |
| Change parameter order | Swap `(bar, ctx)` → `(ctx, bar)` |
| Change documented semantics | "Returns empty list" → "Returns None on error" |
| Rename value object field | `price` → `limit_price` |
| Remove value object field | Delete `stop_loss` from `OrderIntent` |
| Change enum value meaning | `BUY_LIMIT = 1` now means market order |

---

## 5. When Modification Is Absolutely Necessary

Modification of a frozen contract is permitted **only** when all five conditions are met:

| # | Condition |
|---|-----------|
| 1 | **All four extension mechanisms insufficient** — documented proof in ADR |
| 2 | **Correctness or security defect** — interface as designed produces incorrect or unsafe results |
| 3 | **ADR approved** — `docs/adr/ADR-XXX-interface-modification.md` |
| 4 | **Migration path** — all implementations, configs, manifests, tests updated atomically in same release |
| 5 | **Deprecation period** — old contract supported for minimum one milestone |

### Demonstrating Extension Insufficiency

ADR must explicitly reject all four mechanisms:

```markdown
## Extension Mechanisms Considered

1. New implementation? — Rejected because: [reason]
2. Optional method? — Rejected because: [reason]
3. Adapter? — Rejected because: [reason]
4. Decorator? — Rejected because: [reason]

## Conclusion
Modification is absolutely necessary because: [specific correctness/security issue]
```

**Default assumption:** Extension is sufficient. Modification is the exception, not the shortcut.

---

## 6. Extension Mechanism Decision Tree

```
Need to extend frozen interface?
│
├─ Can new behavior be a separate class implementing same Port?
│  └─ YES → Mechanism 1: New Implementation
│
├─ Can behavior be ignored by existing code (default/no-op)?
│  ├─ Value object field? → Mechanism 2A: Optional Field
│  ├─ Base class default method (MQL5)? → Mechanism 2B: Optional Method
│  └─ Substantial new behavior? → Mechanism 2C: New Sibling Port
│
├─ Need to bridge different API/format/runtime?
│  └─ YES → Mechanism 3: Adapter
│
├─ Need cross-cutting concern (log, retry, metrics)?
│  └─ YES → Mechanism 4: Decorator
│
└─ None of the above?
   └─ Breaking Change ADR required (Section 5)
```

---

## 7. Examples by Port

### `IStrategy` (frozen M3)

| Need | Mechanism | Action |
|------|-----------|--------|
| Add H002 strategy | New Implementation | `H002MomentumStrategy(IStrategy)` — new file |
| Add trend filter | New Sibling Port | `IFilter` — strategy unchanged |
| Add signal logging | Decorator | `LoggingStrategyDecorator(IStrategy)` |
| Add AI scoring | Adapter | `AISignalAdapter` wraps external model → `OrderIntent` |
| Add `on_tick()` handler | **ADR required** | Cannot add required method — use new `ITickStrategy` port |

### `IBacktestSink` (frozen M3)

| Need | Mechanism | Action |
|------|-----------|--------|
| Add NautilusTrader backend | Adapter | `NautilusTraderAdapter(IBacktestSink)` |
| Add fill statistics logging | Decorator | `MetricsBacktestSinkDecorator` |
| Add tick simulation | New Sibling Port | `ITickBacktestSink` — bar sink unchanged |

### `IValidationGate` (frozen M6)

| Need | Mechanism | Action |
|------|-----------|--------|
| Add Monte Carlo gate | New Implementation | `MonteCarloGate(IValidationGate)` — append to pipeline |
| Add gate timing metrics | Decorator | `TimingGateDecorator(IValidationGate)` |

### `IManifestReader` (frozen M7)

| Need | Mechanism | Action |
|------|-----------|--------|
| Support manifest v1.1 | Adapter | `ManifestVersionAdapter` delegates to v1/v1.1 readers |
| Add checksum validation | Decorator | `ChecksumValidatingManifestReader` wraps inner reader |

---

## 8. MQL5 Interface Freeze Rules

MQL5 lacks native `Protocol` or interface default methods in all builds. Apply these equivalents:

| Python Mechanism | MQL5 Equivalent |
|------------------|-------------------|
| New Implementation | New class inheriting abstract base with pure virtual methods |
| Optional Method (Form B) | Virtual method with default body in base class (non-pure) |
| New Sibling Port | New abstract base class in new `.mqh` file |
| Adapter | New class implementing Port, wrapping MT5 API or file I/O |
| Decorator | New class implementing Port, holding pointer to inner Port |

**MQL5 freeze rule:** Once `LPR_EA.mq5` wires an interface to a concrete class and milestone completes, the abstract base `.mqh` file is frozen under the same rules as Python Ports.

**MQL5 prohibited:** Adding pure virtual method to frozen abstract base — breaks all existing implementations at compile time.

---

## 9. Compliance Checklist

Every pull request touching a Port or its implementations:

### Freeze Compliance

- [ ] Target interface identified and freeze milestone confirmed
- [ ] Change uses Mechanism 1, 2, 3, or 4 — not prohibited modification
- [ ] If Mechanism 2B: new method has default no-op implementation
- [ ] If Mechanism 2C: new sibling port — frozen port untouched
- [ ] Frozen port file unchanged in git diff (unless ADR approved)

### Implementation Compliance

- [ ] New implementation passes contract test suite
- [ ] Existing implementations unchanged
- [ ] Decorator/adapter delegates all Port methods
- [ ] Wired at composition root only

### If Modification Claimed Necessary

- [ ] ADR exists with all four mechanisms explicitly rejected
- [ ] Correctness or security justification documented
- [ ] Migration path defined
- [ ] Deprecation period defined
- [ ] All implementations updated atomically

---

## Appendix: Quick Reference

```
FROZEN after milestone acceptance
    │
    ├── 1. New Implementation     → new class, same Port
    ├── 2. Optional Methods       → default fields / default virtual / sibling Port
    ├── 3. Adapter                → translate between APIs
    └── 4. Decorator              → wrap inner, add cross-cutting behavior
    │
    └── Modification              → ADR only — absolutely necessary
```

---

## Related Documents

| Document | Scope |
|----------|-------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Four pillars, port registry |
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Breaking change protocol, backward compatibility |
| [MODULE-DESIGN.md](MODULE-DESIGN.md) | Module catalog, contract tests |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial interface freeze policy |

---

*Frozen interfaces. Four extension paths. Modification only when absolutely necessary.*
