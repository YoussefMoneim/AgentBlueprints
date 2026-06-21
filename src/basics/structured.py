"""
Level 3 — Structured Output
Force the LLM to return a Pydantic-validated object instead of free text.
Uses create_structure() instead of create().
"""
import asyncio
import logging
from pydantic import BaseModel, Field
from typing import List
from beeai_framework.backend import ChatModel, ChatModelParameters, UserMessage, SystemMessage


class BusinessPlan(BaseModel):
    """Pydantic schema — the LLM must match this structure exactly."""
    business_name: str = Field(description="Catchy name for the business")
    elevator_pitch: str = Field(description="30-second description of the business")
    target_market: str = Field(description="Primary target audience")
    unique_value_proposition: str = Field(description="What makes this business special")
    revenue_streams: List[str] = Field(description="Ways the business will make money")
    startup_costs: str = Field(description="Estimated initial investment needed")
    key_success_factors: List[str] = Field(description="Critical elements for success")


async def structured_output_example():
    """
    create_structure(schema=BusinessPlan) guarantees the response matches BusinessPlan.
    No more parsing free text — you get a real Python object.
    """
    # Note: structured output requires a model that supports function calling
    llm = ChatModel.from_name("openai:gpt-5-nano", ChatModelParameters(temperature=0))

    messages = [
        SystemMessage(content="You are an expert business consultant and entrepreneur."),
        UserMessage(content="Create a business plan for a mobile app that helps people find and book unique local experiences in their city.")
    ]

    response = await llm.create_structure(schema=BusinessPlan, messages=messages)

    print("=" * 60)
    print("EXAMPLE: Structured Output with Pydantic")
    print("=" * 60)
    print("\n🚀 AI-Generated Business Plan:")
    print(f"💡 Business Name:            {response.object['business_name']}")
    print(f"🎯 Elevator Pitch:           {response.object['elevator_pitch']}")
    print(f"👥 Target Market:            {response.object['target_market']}")
    print(f"⭐ Unique Value Proposition: {response.object['unique_value_proposition']}")
    print(f"💰 Revenue Streams:          {', '.join(response.object['revenue_streams'])}")
    print(f"💵 Startup Costs:            {response.object['startup_costs']}")
    print(f"🔑 Key Success Factors:")
    for factor in response.object['key_success_factors']:
        print(f"   - {factor}")


async def main() -> None:
    logging.getLogger('asyncio').setLevel(logging.CRITICAL)
    await structured_output_example()


if __name__ == "__main__":
    asyncio.run(main())
