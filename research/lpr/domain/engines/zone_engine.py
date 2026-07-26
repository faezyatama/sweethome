"""Liquidity zone bands around pivot levels — pure geometry (M1)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from lpr.core.result import Result
from lpr.domain.bars import PivotLevels
from lpr.domain.event_types import ZoneId


@dataclass(frozen=True, slots=True)
class ZoneBand:
    """Price band for one pivot level."""

    zone_id: ZoneId
    lower: Decimal
    upper: Decimal
    center: Decimal


class LiquidityZoneEngine:
    """Build observation bands around each pivot level using ADR width."""

    def build_zones(
        self,
        levels: PivotLevels,
        adr_pips: Decimal,
        pip_size: Decimal,
        zone_width_adr_fraction: Decimal,
    ) -> Result[dict[ZoneId, ZoneBand]]:
        half_width = (adr_pips * zone_width_adr_fraction * pip_size) / Decimal(2)

        mapping = {
            ZoneId.PIVOT: levels.pivot,
            ZoneId.R1: levels.r1,
            ZoneId.R2: levels.r2,
            ZoneId.S1: levels.s1,
            ZoneId.S2: levels.s2,
        }

        zones: dict[ZoneId, ZoneBand] = {}
        for zone_id, center in mapping.items():
            zones[zone_id] = ZoneBand(
                zone_id=zone_id,
                lower=center - half_width,
                upper=center + half_width,
                center=center,
            )

        return Result.ok(zones)
