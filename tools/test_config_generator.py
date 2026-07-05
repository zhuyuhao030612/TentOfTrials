"""Tests for deep_merge() in config_generator.py."""

import pytest
from config_generator import deep_merge, merge_config


class TestDeepMerge:
    """Test cases for the deep_merge() function."""

    # --- Basic merge ---

    def test_shallow_merge_override_wins(self):
        """Override flat keys replace base values."""
        base = {"a": 1, "b": 2}
        override = {"b": 3, "c": 4}
        result = deep_merge(base, override)
        assert result == {"a": 1, "b": 3, "c": 4}

    def test_nested_dicts_merge_recursively(self):
        """Nested dicts are merged, not replaced."""
        base = {"db": {"host": "localhost", "port": 5432}}
        override = {"db": {"port": 5433}}
        result = deep_merge(base, override)
        assert result == {"db": {"host": "localhost", "port": 5433}}

    def test_deeply_nested_merge(self):
        """Merge works for deeply nested structures."""
        base = {"a": {"b": {"c": 1, "d": 2}}}
        override = {"a": {"b": {"c": 99}}}
        result = deep_merge(base, override)
        assert result == {"a": {"b": {"c": 99, "d": 2}}}

    # --- Pure function (no mutation) ---

    def test_does_not_mutate_base(self):
        """Base dict is not modified."""
        base = {"x": {"y": 1}}
        base_before = {"x": {"y": 1}}
        override = {"x": {"z": 2}}
        deep_merge(base, override)
        assert base == base_before

    def test_does_not_mutate_override(self):
        """Override dict is not modified."""
        base = {"x": 1}
        override = {"x": {"inner": 2}}
        override_before = {"x": {"inner": 2}}
        deep_merge(base, override)
        assert override == override_before

    def test_mutating_result_does_not_affect_inputs(self):
        """Modifying the returned dict does not affect inputs."""
        base = {"db": {"host": "localhost"}}
        override = {"db": {"port": 5432}}
        result = deep_merge(base, override)
        result["db"]["host"] = "changed"
        assert base["db"]["host"] == "localhost"

    # --- Edge cases ---

    def test_both_empty(self):
        """Both inputs empty returns empty dict."""
        assert deep_merge({}, {}) == {}

    def test_base_empty(self):
        """Empty base, override provides everything."""
        override = {"a": 1, "b": {"c": 2}}
        result = deep_merge({}, override)
        assert result == {"a": 1, "b": {"c": 2}}

    def test_override_empty(self):
        """Empty override leaves base unchanged."""
        base = {"a": 1, "b": {"c": 2}}
        result = deep_merge(base, {})
        assert result == {"a": 1, "b": {"c": 2}}
        assert result is not base  # still a new dict

    def test_type_conflict_base_dict_override_scalar(self):
        """When base has dict but override has scalar, override wins."""
        base = {"config": {"key": "value"}}
        override = {"config": "disabled"}
        result = deep_merge(base, override)
        assert result == {"config": "disabled"}

    def test_type_conflict_base_scalar_override_dict(self):
        """When base has scalar but override has dict, override wins."""
        base = {"config": "legacy_string"}
        override = {"config": {"key": "value"}}
        result = deep_merge(base, override)
        assert result == {"config": {"key": "value"}}

    def test_override_adds_new_nested_key(self):
        """Keys only in override are added."""
        base = {"a": 1}
        override = {"b": {"c": 2}}
        result = deep_merge(base, override)
        assert result == {"a": 1, "b": {"c": 2}}

    # --- Non-overlapping keys ---

    def test_disjoint_keys(self):
        """Keys that don't overlap are all preserved."""
        base = {"a": 1, "b": 2}
        override = {"c": 3, "d": 4}
        result = deep_merge(base, override)
        assert result == {"a": 1, "b": 2, "c": 3, "d": 4}

    # --- merge_config backward compatibility ---

    def test_merge_config_is_backward_compatible(self):
        """merge_config() delegatest to deep_merge() and behaves the same."""
        base = {"db": {"host": "x", "port": 1}}
        override = {"db": {"port": 2}}
        assert merge_config(base, override) == deep_merge(base, override)


class TestDeepMergeRegression:
    """Regression tests matching existing merge_config() behavior."""

    def test_env_override_merge(self):
        """Simulate the generate_config() path."""
        from config_generator import DEFAULT_CONFIG, ENV_OVERRIDES

        config = deep_merge(DEFAULT_CONFIG, ENV_OVERRIDES["production"])
        # Production should turn off debug
        assert config["app"]["debug"] is False
        # Production should keep server config from defaults
        assert config["server"]["host"] == "0.0.0.0"
        # Production should have overridden pool sizes
        assert config["database"]["pool_max"] == 50
        # Nested market fees should survive
        assert config["market"]["fees"]["maker"] == 0.001
