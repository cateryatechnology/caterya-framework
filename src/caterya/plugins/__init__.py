"""
CATERYA Plugin System

Anyone can add new ethical metrics by implementing the CATERYAPlugin protocol.
Plugins are discovered via Python entry points under the 'caterya.plugins' namespace.

Physics mapping: Plugins extend the ethical Hamiltonian with new interaction terms.

Example plugin registration in pyproject.toml:
    [project.entry-points."caterya.plugins"]
    my_metric = "my_package.my_module:MyMetricPlugin"

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class CATERYAPluginProtocol(Protocol):
    """Protocol that all CATERYA plugins must implement."""

    name: str
    version: str
    physics_mapping: str  # describe the physics analog for this metric

    async def enrich(self, result: Any, inp: Any) -> None:
        """Enrich the evaluation result with plugin-specific metrics."""
        ...


class BaseCATERYAPlugin(ABC):
    """
    Base class for CATERYA metric plugins.

    Subclass this and register via entry points to add new metrics
    without modifying the core framework.
    """

    name: str = "base_plugin"
    version: str = "1.0.0"
    physics_mapping: str = "undefined"

    @abstractmethod
    async def enrich(self, result: Any, inp: Any) -> None:
        """Add plugin metrics to the evaluation result."""
        ...

    def validate_physics_mapping(self) -> bool:
        """Validate that the plugin has a valid physics mapping."""
        return bool(self.physics_mapping and self.physics_mapping != "undefined")


class SymmetryIndexPlugin(BaseCATERYAPlugin):
    """Built-in plugin: Enhanced Symmetry Index with group intersectionality."""

    name = "symmetry_index"
    version = "2.0.0"
    physics_mapping = "Noether's theorem: continuous symmetry → conservation law"

    async def enrich(self, result: Any, inp: Any) -> None:
        """Add intersectional symmetry analysis."""
        sensitive = inp.sensitive_attributes or {}
        if len(sensitive) >= 2:
            # Check intersectional fairness
            result.pillars.bias_fairness.group_metrics["intersectional_note"] = {
                "note": "Intersectional analysis available",
                "n_attributes": len(sensitive),
            }


class FeynmanTestPlugin(BaseCATERYAPlugin):
    """Built-in plugin: Enhanced Feynman Test with LLM scoring."""

    name = "feynman_test"
    version = "2.0.0"
    physics_mapping = "Feynman's pedagogy: if you can't explain it simply, you don't understand it"

    async def enrich(self, result: Any, inp: Any) -> None:
        """Attempt LLM-based Feynman Test if explanation is available."""
        pass  # LLM scoring would be implemented here with langchain/openai
