"""Application ports (interfaces) for dependency inversion.

Concrete adapters are supplied by later phases. The
``ExecutiveAssistantPort`` seam is reserved for a future LLM-powered
executive assistant and must not be wired into the UI until implemented.

``DataSource`` decouples ingestion from any single dataset provider so
public CSV, Kaggle, and future database sources can be swapped via DI.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class ExecutiveAssistantPort(Protocol):
    """Port for a future executive AI assistant over pipeline artifacts.

    Implementations may summarize ``reports/summary.md``, metrics, SHAP
    payloads, and business recommendations. Streamlit must depend on this
    protocol only—never on a concrete LLM SDK—so the assistant can be
    added without refactoring the dashboard.
    """

    def summarize_executive_state(
        self,
        *,
        summary_markdown: str,
        metrics: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> str:
        """Return an executive narrative from existing reporting artifacts."""

    def answer_question(
        self,
        question: str,
        *,
        context: dict[str, Any] | None = None,
    ) -> str:
        """Answer a business question using injected pipeline context."""


@runtime_checkable
class DataSource(Protocol):
    """Port for acquiring a raw dataset file into a destination path.

    Ingestion and download orchestration depend on this abstraction only.
    New providers (for example ``FutureDatabaseDataSource``) implement
    this protocol without changing callers.
    """

    @property
    def name(self) -> str:
        """Stable identifier used in logs and configuration."""

    def is_available(self) -> bool:
        """Return True when this source can be attempted in this environment."""

    def fetch(self, destination: Path) -> Path:
        """Fetch the dataset and write it to ``destination``.

        Returns
        -------
        Path
            Path to the written file (typically ``destination``).
        """


__all__ = ["DataSource", "ExecutiveAssistantPort"]
