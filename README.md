# 🐝 AgentBlueprints
### Reusable BeeAI Agent Patterns — From Basic LLM Calls to Production Multi-Agent Systems

A progressive blueprint library for IBM's **BeeAI Framework** — covering basic chat, prompt templates, structured outputs, tool-calling agents, requirement-controlled execution, and a full multi-agent travel planning system with human-in-the-loop controls.

Each module is a self-contained, reusable pattern you can lift and adapt.

Built on **IBM WatsonX** + **BeeAI Framework** + **Pydantic**.

---

## What's inside

| Module | File | Concept |
|---|---|---|
| Basic Chat | `basics/chat.py` | ChatModel, messages, responses |
| Prompt Templates | `basics/templates.py` | Dynamic prompts with variable injection |
| Structured Output | `basics/structured.py` | Pydantic schemas + `create_structure()` |
| Minimal Agent | `agents/research_progression.py` (Level 1) | RequirementAgent with no tools |
| Research Agent | `agents/research_progression.py` (Level 2) | Wikipedia tool + trajectory middleware |
| Reasoning Agent | `agents/research_progression.py` (Level 3) | ThinkTool + WikipediaTool combination |
| Controlled Agent | `agents/research_progression.py` (Level 4) | Requirements system, execution ordering |
| Force-After Pattern | `agents/research_progression.py` (Level 5) | Think after every tool call |
| Secure Agent | `agents/research_progression.py` (Level 6) | AskPermissionRequirement (human-in-the-loop) |
| Custom Tool | `tools/calculator.py` | Building tools from scratch with BeeAI |
| Multi-Agent System | `agents/travel_planner.py` | 4-agent travel planner with HandoffTool |

---

## The 6-Level Progression

The cybersecurity analyst examples (`agents/research_progression.py`) run the **same query** through 6 increasingly sophisticated agents so you can see exactly what each addition changes:

```
Level 1: Direct LLM — no tools, pure model knowledge
  RequirementAgent(tools=[])

Level 2: External Research — Wikipedia access
  RequirementAgent(tools=[WikipediaTool()])

Level 3: Reasoning + Research — think before searching
  RequirementAgent(tools=[ThinkTool(), WikipediaTool()])
  → Faster than Level 2 despite more tools (ThinkTool is local/instant)

Level 4: Controlled Execution — strict ordering enforced
  requirements=[
      ConditionalRequirement(ThinkTool, force_at_step=1),
      ConditionalRequirement(WikipediaTool, only_after=[ThinkTool])
  ]

Level 5: Force-After Pattern — think after every tool call
  ConditionalRequirement(ThinkTool, force_after=Tool)

Level 6: Human-in-the-Loop — permission required for external access
  AskPermissionRequirement(WikipediaTool)
```

---

## Multi-Agent Travel Planner

The most advanced blueprint — 4 specialized agents coordinating through HandoffTool:

```
User Query
     ↓
Travel Coordinator (main interface)
     ├── HandoffTool → Destination Expert (Wikipedia + Think)
     ├── HandoffTool → Travel Meteorologist (OpenMeteo + Think)
     └── HandoffTool → Language & Culture Expert (Wikipedia + Think)
     ↓
Synthesized Travel Plan
```

---

## Key BeeAI Patterns

### RequirementAgent — declarative execution control
```python
requirements=[
    ConditionalRequirement(ThinkTool, force_at_step=1),         # always think first
    ConditionalRequirement(WikipediaTool, only_after=[ThinkTool]), # research after thinking
    AskPermissionRequirement(WikipediaTool)                      # human must approve
]
```

### GlobalTrajectoryMiddleware — full observability
```python
middlewares=[GlobalTrajectoryMiddleware(included=[Tool])]
```

### HandoffTool — agent-to-agent delegation
```python
handoff = HandoffTool(specialist_agent, name="ResearchExpert", description="...")
coordinator = RequirementAgent(tools=[handoff, ...])
```

---

## Setup

```bash
git clone https://github.com/YoussefMoneim/AgentBlueprints.git
cd AgentBlueprints
pip install -r requirements.txt

# Copy and fill environment variables
cp .env.example .env
```

For IBM Skills Network labs, credentials are pre-configured. For your own environment, see `.env.example`.

---

## Running Examples

```bash
# Run all examples in sequence
python run_all.py

# Run individual modules
python -m src.basics.chat
python -m src.basics.structured
python -m src.agents.research_progression
python -m src.agents.travel_planner
python -m src.tools.calculator
```

---

## Tech Stack

| Component | Technology |
|---|---|
| Agent Framework | BeeAI Framework (IBM) |
| LLM | meta-llama/llama-4-maverick via WatsonX |
| LLM (structured) | ibm/granite-4-h-small via WatsonX |
| Structured Outputs | Pydantic v2 |
| Tools | Wikipedia, OpenMeteo, ThinkTool, Custom Calculator |
| Observability | GlobalTrajectoryMiddleware |

---

## Key Insights

**ThinkTool reduces latency** — forcing the agent to reason before searching makes Wikipedia calls more targeted. Level 3 (Think + Wikipedia) runs faster than Level 2 (Wikipedia only) despite having more tools.

**Requirements vs freedom** — unconstrained agents may search Wikipedia repeatedly; `max_invocations=2` + `only_after=[ThinkTool]` achieves better results with fewer expensive API calls.

**AskPermissionRequirement** is BeeAI's native human-in-the-loop — equivalent to LangGraph's `interrupt_before` checkpoint but declarative rather than graph-based.

**HandoffTool** enables true multi-agent coordination — each specialist has deep domain focus while the coordinator synthesizes the full picture without knowing implementation details of each expert.
