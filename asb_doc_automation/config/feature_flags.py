"""Feature flags for toggling complex features."""

from enum import Enum
from typing import Dict

from .settings import get_settings


class FeatureFlag(str, Enum):
    """Available feature flags."""
    PARALLEL_GENERATION = "enable_parallel_generation"
    HUMAN_REVIEW = "enable_human_review"
    METRICS = "enable_metrics"
    TRACING = "enable_tracing"


class FeatureFlagManager:
    """Manage feature flags from settings."""

    def __init__(self):
        self.settings = get_settings()
        self._flags: Dict[FeatureFlag, bool] = {
            FeatureFlag.PARALLEL_GENERATION: self.settings.enable_parallel_generation,
            FeatureFlag.HUMAN_REVIEW: self.settings.enable_human_review,
            FeatureFlag.METRICS: self.settings.enable_metrics,
            FeatureFlag.TRACING: self.settings.enable_tracing,
        }

    def is_enabled(self, flag: FeatureFlag) -> bool:
        """Check if a feature flag is enabled."""
        return self._flags.get(flag, False)

    def enable(self, flag: FeatureFlag) -> None:
        """Enable a feature flag (runtime override)."""
        self._flags[flag] = True

    def disable(self, flag: FeatureFlag) -> None:
        """Disable a feature flag (runtime override)."""
        self._flags[flag] = False

    def get_all(self) -> Dict[str, bool]:
        """Get all feature flags."""
        return {flag.value: enabled for flag, enabled in self._flags.items()}


# Global instance
_feature_flags = FeatureFlagManager()


def get_feature_flags() -> FeatureFlagManager:
    """Get the global feature flag manager."""
    return _feature_flags


def is_enabled(flag: FeatureFlag) -> bool:
    """Convenience function to check if a feature is enabled."""
    return _feature_flags.is_enabled(flag)
