"""
Run all BeeAI examples in sequence.
Each example builds on the previous — run them in order for the full learning progression.
"""
import asyncio
import logging

logging.getLogger('asyncio').setLevel(logging.CRITICAL)


async def main():
    print("\n" + "🐝 " * 20)
    print("AgentBlueprints — BeeAI Pattern Library — Full Run")
    print("🐝 " * 20 + "\n")

    # ── Level 1: Basic LLM ────────────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("PART 1: BASICS")
    print("─" * 60)

    from src.basics.chat import basic_chat_example
    await basic_chat_example()

    from src.basics.templates import prompt_template_example
    await prompt_template_example()

    # Note: structured output requires OpenAI key — skip if not available
    # from src.basics.structured import structured_output_example
    # await structured_output_example()

    # ── Level 2: Custom Tool ──────────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("PART 2: CUSTOM TOOL")
    print("─" * 60)

    from src.tools.calculator import calculator_agent_example
    await calculator_agent_example()

    # ── Level 3: Agent Progression ────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("PART 3: AGENT PROGRESSION (Cybersecurity Analyst)")
    print("─" * 60)

    from src.agents.research_progression import (
        level1_minimal,
        level2_wikipedia,
        level3_think_wikipedia,
        level4_controlled,
        level5_force_after,
        level6_secure
    )

    await level1_minimal()
    await level2_wikipedia()
    await level3_think_wikipedia()
    await level4_controlled()
    await level5_force_after()
    await level6_secure()

    # ── Level 4: Multi-Agent System ───────────────────────────────────────────
    print("\n" + "─" * 60)
    print("PART 4: MULTI-AGENT SYSTEM (Travel Planner)")
    print("─" * 60)

    from src.agents.travel_planner import multi_agent_travel_planner
    await multi_agent_travel_planner()

    print("\n" + "🐝 " * 20)
    print("All AgentBlueprints examples completed!")
    print("🐝 " * 20)


if __name__ == "__main__":
    asyncio.run(main())
