"""
Agent Progression — Cybersecurity Analyst (5 levels)
Same query, same system prompt, increasingly sophisticated agents.

Level 1: Minimal agent — no tools, pure LLM
Level 2: Wikipedia — external research capability
Level 3: Think + Wikipedia — reasoning before research
Level 4: Controlled execution — strict requirements ordering
Level 5: Force-after pattern — think after every tool call
Level 6: Human-in-the-loop — permission required for external access

Key insight from running these:
- Level 2 is SLOWER than Level 3 despite doing less work
- Reason: ThinkTool (local, instant) makes Wikipedia calls more targeted
  → fewer, shorter searches → faster total execution
"""
import asyncio
import logging
from beeai_framework.agents.experimental import RequirementAgent
from beeai_framework.agents.experimental.requirements.conditional import ConditionalRequirement
from beeai_framework.agents.experimental.requirements.ask_permission import AskPermissionRequirement
from beeai_framework.memory import UnconstrainedMemory
from beeai_framework.backend import ChatModel, ChatModelParameters
from beeai_framework.tools.search.wikipedia import WikipediaTool
from beeai_framework.tools.think import ThinkTool
from beeai_framework.middleware.trajectory import GlobalTrajectoryMiddleware
from beeai_framework.tools import Tool

# ── Shared across all 6 examples ─────────────────────────────────────────────

SYSTEM_INSTRUCTIONS = """You are an expert cybersecurity analyst specializing in threat assessment and risk analysis.

Your methodology:
1. Analyze the threat landscape systematically
2. Research authoritative sources when available
3. Provide comprehensive risk assessment with actionable recommendations
4. Focus on practical, implementable security measures"""

ANALYSIS_QUERY = """Analyze the cybersecurity risks of quantum computing for financial institutions.
What are the main threats, timeline for concern, and recommended preparation strategies?"""


def get_llm():
    return ChatModel.from_name(
        "watsonx:meta-llama/llama-4-maverick-17b-128e-instruct-fp8",
        ChatModelParameters(temperature=0)
    )


# ── Level 1: Minimal — no tools ───────────────────────────────────────────────

async def level1_minimal():
    """Pure LLM — no tools, no requirements. Baseline for comparison."""
    agent = RequirementAgent(
        llm=get_llm(),
        tools=[],
        memory=UnconstrainedMemory(),
        instructions=SYSTEM_INSTRUCTIONS
    )
    result = await agent.run(ANALYSIS_QUERY)
    print(f"\n[Level 1 — Pure LLM]\n{result.answer.text}")


# ── Level 2: Wikipedia — external research ────────────────────────────────────

async def level2_wikipedia():
    """
    Adds WikipediaTool — external research capability.

    NOTE: This runs SLOWER than Level 3 despite having fewer tools.
    Without ThinkTool, the agent makes broad Wikipedia searches.
    Each search = real HTTP request (3-8 seconds).
    """
    agent = RequirementAgent(
        llm=get_llm(),
        tools=[WikipediaTool()],
        memory=UnconstrainedMemory(),
        instructions=SYSTEM_INSTRUCTIONS,
        middlewares=[GlobalTrajectoryMiddleware(included=[Tool])],
        requirements=[ConditionalRequirement(WikipediaTool, max_invocations=2)]
    )
    result = await agent.run(ANALYSIS_QUERY)
    print(f"\n[Level 2 — Wikipedia]\n{result.answer.text}")


# ── Level 3: Think + Wikipedia — reasoning before research ────────────────────

async def level3_think_wikipedia():
    """
    Adds ThinkTool — reasoning before research.

    ThinkTool is LOCAL (instant, no API call).
    After thinking, the agent makes fewer, more precise Wikipedia queries.
    Result: FASTER than Level 2 despite having more tools.
    """
    agent = RequirementAgent(
        llm=get_llm(),
        tools=[ThinkTool(), WikipediaTool()],
        memory=UnconstrainedMemory(),
        instructions=SYSTEM_INSTRUCTIONS,
        middlewares=[GlobalTrajectoryMiddleware(included=[Tool])],
        requirements=[
            ConditionalRequirement(ThinkTool, max_invocations=2),
            ConditionalRequirement(WikipediaTool, max_invocations=2)
        ]
    )
    result = await agent.run(ANALYSIS_QUERY)
    print(f"\n[Level 3 — Think + Wikipedia]\n{result.answer.text}")


# ── Level 4: Controlled execution — strict ordering ───────────────────────────

async def level4_controlled():
    """
    Requirements enforce strict Think → Research → Answer pattern.

    force_at_step=1: agent MUST think first, before any other action
    only_after=[ThinkTool]: Wikipedia ONLY allowed after thinking
    min/max_invocations: prevents waste, ensures coverage
    consecutive_allowed=False: no repeated thinking in a row
    """
    agent = RequirementAgent(
        llm=get_llm(),
        tools=[ThinkTool(), WikipediaTool()],
        memory=UnconstrainedMemory(),
        instructions=SYSTEM_INSTRUCTIONS,
        middlewares=[GlobalTrajectoryMiddleware(included=[Tool])],
        requirements=[
            ConditionalRequirement(
                ThinkTool,
                force_at_step=1,
                min_invocations=1,
                max_invocations=3,
                consecutive_allowed=False
            ),
            ConditionalRequirement(
                WikipediaTool,
                only_after=[ThinkTool],
                min_invocations=1,
                max_invocations=2
            )
        ]
    )
    result = await agent.run(ANALYSIS_QUERY)
    print(f"\n[Level 4 — Controlled Execution]\n{result.answer.text}")


# ── Level 5: Force-after — think after every tool call ────────────────────────

async def level5_force_after():
    """
    force_after=Tool: agent must think after EVERY tool invocation.

    This prevents the inefficiency from Level 4 where Wikipedia might be
    called consecutively without reasoning in between.
    Pattern enforced: Think → Tool → Think → Tool → Think → Answer
    """
    agent = RequirementAgent(
        llm=get_llm(),
        tools=[ThinkTool(), WikipediaTool()],
        memory=UnconstrainedMemory(),
        instructions=SYSTEM_INSTRUCTIONS,
        middlewares=[GlobalTrajectoryMiddleware(included=[Tool])],
        requirements=[
            ConditionalRequirement(
                ThinkTool,
                force_at_step=1,
                force_after=Tool,        # ← think after every tool call
                min_invocations=1,
                max_invocations=5,
                consecutive_allowed=False
            ),
        ]
    )
    result = await agent.run(ANALYSIS_QUERY)
    print(f"\n[Level 5 — Force-After Pattern]\n{result.answer.text}")


# ── Level 6: Human-in-the-loop — permission required ─────────────────────────

async def level6_secure():
    """
    AskPermissionRequirement: human must approve external tool access.

    This is BeeAI's native human-in-the-loop — equivalent to LangGraph's
    interrupt_before checkpoint. Agent cannot call Wikipedia without approval.
    Critical for compliance-sensitive environments (finance, healthcare, HR).
    """
    agent = RequirementAgent(
        llm=get_llm(),
        tools=[ThinkTool(), WikipediaTool()],
        memory=UnconstrainedMemory(),
        instructions=SYSTEM_INSTRUCTIONS,
        middlewares=[GlobalTrajectoryMiddleware(included=[Tool])],
        requirements=[
            ConditionalRequirement(
                ThinkTool,
                force_at_step=1,
                min_invocations=1,
                max_invocations=2,
                consecutive_allowed=False
            ),
            AskPermissionRequirement(WikipediaTool),   # ← human approval gate
            ConditionalRequirement(
                WikipediaTool,
                only_after=[ThinkTool],
                min_invocations=0,
                max_invocations=1
            )
        ]
    )
    result = await agent.run(ANALYSIS_QUERY)
    print(f"\n[Level 6 — Human-in-the-Loop]\n{result.answer.text}")


# ── Run all levels ────────────────────────────────────────────────────────────

async def run_all_levels():
    """Run all 6 levels in sequence for comparison."""
    print("=" * 60)
    print("CYBERSECURITY ANALYST — AGENT PROGRESSION (6 Levels)")
    print("=" * 60)
    print(f"\nQuery: {ANALYSIS_QUERY}\n")

    await level1_minimal()
    await level2_wikipedia()
    await level3_think_wikipedia()
    await level4_controlled()
    await level5_force_after()
    await level6_secure()


async def main() -> None:
    logging.getLogger('asyncio').setLevel(logging.CRITICAL)
    await run_all_levels()


if __name__ == "__main__":
    asyncio.run(main())
