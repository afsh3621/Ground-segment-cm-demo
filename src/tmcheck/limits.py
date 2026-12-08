"""Load a parameter limit database (TOML) and check telemetry samples against it.

The limit database plays the role of a (very small) spacecraft database: each telemetry parameter has
soft limits (warning) and hard limits (alarm). It is itself a configuration item with its own version.
"""
from __future__ import annotations

import csv
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Limit:
    mnemonic: str
    unit: str
    soft_low: float
    soft_high: float
    hard_low: float
    hard_high: float

    def __post_init__(self):
        if not (self.hard_low <= self.soft_low <= self.soft_high <= self.hard_high):
            raise ValueError(f"{self.mnemonic}: limits must satisfy hard_low <= soft_low <= soft_high <= hard_high")

    def classify(self, value: float) -> str:
        """Return 'NOMINAL', 'WARNING' or 'ALARM' for one sample."""
        if value < self.hard_low or value > self.hard_high:
            return "ALARM"
        if value < self.soft_low or value > self.soft_high:
            return "WARNING"
        return "NOMINAL"


@dataclass(frozen=True)
class LimitDatabase:
    version: str
    limits: dict[str, Limit]

    @classmethod
    def load(cls, path: str | Path) -> "LimitDatabase":
        with open(path, "rb") as f:
            raw = tomllib.load(f)
        limits = {}
        for mnemonic, p in raw["parameters"].items():
            limits[mnemonic] = Limit(mnemonic, p["unit"], p["soft"][0], p["soft"][1], p["hard"][0], p["hard"][1])
        return cls(raw["database"]["version"], limits)


@dataclass(frozen=True)
class Event:
    time: str
    mnemonic: str
    value: float
    status: str


def check_samples(db: LimitDatabase, rows: list[dict]) -> list[Event]:
    """Check telemetry rows (time, mnemonic, value). Unknown mnemonics are reported as 'UNKNOWN'."""
    events = []
    for r in rows:
        value = float(r["value"])
        limit = db.limits.get(r["mnemonic"])
        status = limit.classify(value) if limit else "UNKNOWN"
        if status != "NOMINAL":
            events.append(Event(r["time"], r["mnemonic"], value, status))
    return events


def read_telemetry(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
