"""Regression tests for data_generator.py."""
import pytest
from tools.data_generator import DataGenerator


def test_generate_candles_valid_symbol():
    gen = DataGenerator(seed=42)
    candles = gen.generate_candles("BTC/USD", count=10)
    assert len(candles) == 10
    assert candles[0]["instrument"] == "BTC/USD"


def test_generate_candles_invalid_symbol():
    gen = DataGenerator(seed=42)
    with pytest.raises(ValueError, match="Unknown instrument symbol: INVALID"):
        gen.generate_candles("INVALID", count=10)


def test_generate_ticks_valid_symbol():
    gen = DataGenerator(seed=42)
    ticks = gen.generate_ticks("ETH/USD", count=5)
    assert len(ticks) == 5
    assert ticks[0]["instrument"] == "ETH/USD"


def test_generate_ticks_invalid_symbol():
    gen = DataGenerator(seed=42)
    with pytest.raises(ValueError, match="Unknown instrument symbol: INVALID"):
        gen.generate_ticks("INVALID", count=5)
