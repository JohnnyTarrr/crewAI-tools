from typing import Any, List, Optional, Type

import json
import os
from pydantic import BaseModel, Field
from crewai.tools import BaseTool, EnvVar

try:
    from polaris_news import PolarisClient

    POLARIS_AVAILABLE = True
except ImportError:
    POLARIS_AVAILABLE = False
    PolarisClient = Any


class PolarisSearchInput(BaseModel):
    """Input schema for PolarisSearchTool."""

    query: str = Field(..., description="The search query for verified news briefs.")
    category: Optional[str] = Field(
        None,
        description="Filter by category: tech, ai_ml, markets, crypto, policy, science, health, startups, cybersecurity, climate, defense, realestate, biotech, politics, energy, space, sports, global.",
    )
    limit: int = Field(5, ge=1, le=50, description="Maximum number of results to return.")


class PolarisSearchTool(BaseTool):
    """
    Searches The Polaris Report's corpus of AI-verified news intelligence briefs.
    Returns briefs with confidence scores, bias ratings, and source attribution.
    """

    name: str = "Polaris Search"
    description: str = (
        "Search verified news intelligence across 18 verticals. Returns briefs with "
        "confidence scores, bias ratings, source counts, and counter-arguments."
    )
    args_schema: Type[BaseModel] = PolarisSearchInput
    api_key: Optional[str] = Field(
        default_factory=lambda: os.getenv("POLARIS_API_KEY"),
        description="Polaris API key. If not provided, reads from POLARIS_API_KEY env var.",
    )
    env_vars: List[EnvVar] = [
        EnvVar(name="POLARIS_API_KEY", description="API key for The Polaris Report", required=True),
    ]
    package_dependencies: List[str] = ["polaris-news"]

    model_config = {"arbitrary_types_allowed": True}
    _client: Optional[Any] = None

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        if not POLARIS_AVAILABLE:
            raise ImportError(
                "The 'polaris-news' package is required. Install it with: pip install polaris-news"
            )
        self._client = PolarisClient(api_key=self.api_key)

    def _run(self, query: str, category: Optional[str] = None, limit: int = 5) -> str:
        results = self._client.search(query=query, category=category, limit=limit)
        briefs = results.get("briefs", [])
        if not briefs:
            return "No verified briefs found for this query."
        output = []
        for b in briefs:
            entry = (
                f"[{b.get('brief_id', 'N/A')}] {b.get('headline', 'Untitled')}\n"
                f"  Confidence: {b.get('confidence', 0):.0%} | "
                f"Bias: {b.get('bias_score', 0):.2f} | "
                f"Sources: {b.get('source_count', 0)}\n"
                f"  {b.get('summary', '')[:300]}"
            )
            output.append(entry)
        return "\n\n".join(output)


class PolarisVerifyInput(BaseModel):
    """Input schema for PolarisVerifyTool."""

    claim: str = Field(..., description="The claim to fact-check (10-1000 characters).")
    context: Optional[str] = Field(None, description="Optional category context for the claim.")


class PolarisVerifyTool(BaseTool):
    """
    Fact-checks a claim against The Polaris Report's verified news corpus.
    Returns a verdict (supported, contradicted, partially_supported, unverifiable)
    with confidence scoring and evidence.
    """

    name: str = "Polaris Verify"
    description: str = (
        "Fact-check any claim against verified news intelligence. Returns a verdict "
        "(supported/contradicted/partially_supported/unverifiable) with confidence, "
        "supporting and contradicting sources, and nuance analysis."
    )
    args_schema: Type[BaseModel] = PolarisVerifyInput
    api_key: Optional[str] = Field(
        default_factory=lambda: os.getenv("POLARIS_API_KEY"),
        description="Polaris API key. If not provided, reads from POLARIS_API_KEY env var.",
    )
    env_vars: List[EnvVar] = [
        EnvVar(name="POLARIS_API_KEY", description="API key for The Polaris Report", required=True),
    ]
    package_dependencies: List[str] = ["polaris-news"]

    model_config = {"arbitrary_types_allowed": True}
    _client: Optional[Any] = None

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        if not POLARIS_AVAILABLE:
            raise ImportError(
                "The 'polaris-news' package is required. Install it with: pip install polaris-news"
            )
        self._client = PolarisClient(api_key=self.api_key)

    def _run(self, claim: str, context: Optional[str] = None) -> str:
        result = self._client.verify(claim=claim, context=context)
        verdict = result.get("verdict", "unverifiable")
        confidence = result.get("confidence", 0)
        output = f"Verdict: {verdict} ({confidence:.0%} confidence)\n"
        supporting = result.get("supporting_briefs", [])
        contradicting = result.get("contradicting_briefs", [])
        if supporting:
            output += f"\nSupporting ({len(supporting)}):\n"
            for b in supporting[:3]:
                output += f"  - [{b.get('brief_id')}] {b.get('headline', '')}\n"
        if contradicting:
            output += f"\nContradicting ({len(contradicting)}):\n"
            for b in contradicting[:3]:
                output += f"  - [{b.get('brief_id')}] {b.get('headline', '')}\n"
        nuances = result.get("nuances", [])
        if nuances:
            output += f"\nNuances:\n"
            for n in nuances[:3]:
                output += f"  - {n}\n"
        return output


class PolarisTrendingInput(BaseModel):
    """Input schema for PolarisTrendingTool."""

    limit: int = Field(10, ge=1, le=50, description="Number of trending entities to return.")


class PolarisTrendingTool(BaseTool):
    """
    Returns currently trending entities (people, companies, topics) from
    The Polaris Report's verified news corpus.
    """

    name: str = "Polaris Trending"
    description: str = (
        "Get trending entities (people, companies, technologies, topics) from "
        "verified news intelligence. Shows what's driving coverage right now."
    )
    args_schema: Type[BaseModel] = PolarisTrendingInput
    api_key: Optional[str] = Field(
        default_factory=lambda: os.getenv("POLARIS_API_KEY"),
        description="Polaris API key. If not provided, reads from POLARIS_API_KEY env var.",
    )
    env_vars: List[EnvVar] = [
        EnvVar(name="POLARIS_API_KEY", description="API key for The Polaris Report", required=True),
    ]
    package_dependencies: List[str] = ["polaris-news"]

    model_config = {"arbitrary_types_allowed": True}
    _client: Optional[Any] = None

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        if not POLARIS_AVAILABLE:
            raise ImportError(
                "The 'polaris-news' package is required. Install it with: pip install polaris-news"
            )
        self._client = PolarisClient(api_key=self.api_key)

    def _run(self, limit: int = 10) -> str:
        results = self._client.trending_entities(limit=limit)
        entities = results if isinstance(results, list) else results.get("entities", [])
        if not entities:
            return "No trending entities found."
        output = []
        for e in entities:
            name = e.get("name", "Unknown")
            count = e.get("mention_count", e.get("count", 0))
            entity_type = e.get("type", "unknown")
            output.append(f"  {name} ({entity_type}) — {count} mentions")
        return "Trending entities:\n" + "\n".join(output)
