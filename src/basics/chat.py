"""
Level 1 — Basic Chat
Direct ChatModel usage: no agents, no tools, just LLM + messages.
"""
import asyncio
import logging
from beeai_framework.backend import ChatModel, ChatModelParameters, UserMessage, SystemMessage


async def basic_chat_example():
    """Direct LLM call — the foundation of everything else."""
    llm = ChatModel.from_name(
        "watsonx:ibm/granite-4-h-small",
        ChatModelParameters(temperature=0)
    )

    messages = [
        SystemMessage(content="You are a helpful AI assistant and creative writing expert."),
        UserMessage(content="Help me brainstorm a unique business idea for a food delivery service that doesn't exist yet.")
    ]

    response = await llm.create(messages=messages)

    print("=" * 60)
    print("EXAMPLE: Basic Chat")
    print("=" * 60)
    print("User: Help me brainstorm a unique food delivery business idea.")
    print(f"\nAssistant: {response.get_text_content()}")

    return response


async def main() -> None:
    logging.getLogger('asyncio').setLevel(logging.CRITICAL)
    await basic_chat_example()


if __name__ == "__main__":
    asyncio.run(main())
