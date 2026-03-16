# Polaris News Intelligence Tools

## Description

Tools for accessing [The Polaris Report](https://thepolarisreport.com)'s AI-verified news intelligence. Search verified news across 18 verticals, fact-check claims, and track trending entities — all with confidence scores, bias ratings, and source attribution.

**Tools included:**

| Tool | Description |
|------|-------------|
| `PolarisSearchTool` | Search verified news briefs with confidence and bias scores |
| `PolarisVerifyTool` | Fact-check claims against the verified news corpus |
| `PolarisTrendingTool` | Get currently trending entities (people, companies, topics) |

## Installation

```shell
pip install 'crewai[tools]' polaris-news
```

## Environment Variables

```bash
export POLARIS_API_KEY='your_api_key'
```

Get a free API key at [thepolarisreport.com](https://thepolarisreport.com). Use `demo` for quick testing.

## Example

```python
from crewai import Agent, Task, Crew
from crewai_tools import PolarisSearchTool, PolarisVerifyTool, PolarisTrendingTool

search = PolarisSearchTool()
verify = PolarisVerifyTool()
trending = PolarisTrendingTool()

researcher = Agent(
    role="News Research Analyst",
    goal="Research and verify current news stories using verified intelligence",
    backstory="An analyst who relies on verified, bias-rated news sources.",
    tools=[search, verify, trending],
    verbose=True,
)

task = Task(
    description="Find the top AI news stories this week, verify any major claims, and identify trending entities.",
    expected_output="A verified news briefing with fact-checked claims and trending topics.",
    agent=researcher,
)

crew = Crew(agents=[researcher], tasks=[task], verbose=True)
result = crew.kickoff()
print(result)
```

## Arguments

### PolarisSearchTool

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `query` | str | Yes | Search query for verified news briefs |
| `category` | str | No | Filter by category (tech, ai_ml, markets, crypto, policy, science, etc.) |
| `limit` | int | No | Max results (default: 5, max: 50) |

### PolarisVerifyTool

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `claim` | str | Yes | The claim to fact-check (10-1000 characters) |
| `context` | str | No | Optional category context |

### PolarisTrendingTool

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `limit` | int | No | Number of trending entities (default: 10, max: 50) |
