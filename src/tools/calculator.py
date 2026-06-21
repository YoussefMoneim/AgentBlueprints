"""
Custom Tool — SimpleCalculatorTool
Shows how to build a tool from scratch using BeeAI's Tool base class.
Then integrates it with RequirementAgent for a math assistant.
"""
import asyncio
import logging
from typing import Any
from pydantic import BaseModel, Field
from beeai_framework.agents.experimental import RequirementAgent
from beeai_framework.memory import UnconstrainedMemory
from beeai_framework.tools import StringToolOutput, Tool, ToolRunOptions
from beeai_framework.context import RunContext
from beeai_framework.emitter import Emitter
from beeai_framework.backend import ChatModel, ChatModelParameters
from beeai_framework.middleware.trajectory import GlobalTrajectoryMiddleware


# ── Input schema ──────────────────────────────────────────────────────────────

class CalculatorInput(BaseModel):
    """Input model for basic mathematical calculations."""
    expression: str = Field(
        description="Mathematical expression using +, -, *, / (e.g., '10 + 5', '20 - 8', '4 * 6', '15 / 3')"
    )


# ── Tool class ────────────────────────────────────────────────────────────────

class SimpleCalculatorTool(Tool[CalculatorInput, ToolRunOptions, StringToolOutput]):
    """
    A simple calculator tool for basic arithmetic operations.

    Key BeeAI tool components:
    - input_schema: Pydantic model that validates what the LLM passes in
    - _create_emitter: registers the tool in BeeAI's event system
    - _run: the actual logic that executes when the tool is called
    """
    name = "SimpleCalculator"
    description = "Performs basic arithmetic: addition (+), subtraction (-), multiplication (*), division (/)."
    input_schema = CalculatorInput

    def __init__(self, options: dict[str, Any] | None = None) -> None:
        super().__init__(options)

    def _create_emitter(self) -> Emitter:
        return Emitter.root().child(
            namespace=["tool", "calculator", "basic"],
            creator=self,
        )

    def _safe_calculate(self, expression: str) -> float:
        """Safely evaluate basic arithmetic — no arbitrary code execution."""
        expr = expression.replace(' ', '')
        allowed_chars = set('0123456789+-*/().')
        if not all(c in allowed_chars for c in expr):
            raise ValueError("Only numbers and basic operators (+, -, *, /, parentheses) are allowed")
        try:
            result = eval(expr, {"__builtins__": {}}, {})
            return float(result)
        except ZeroDivisionError:
            raise ValueError("Division by zero is not allowed")
        except Exception as e:
            raise ValueError(f"Invalid arithmetic expression: {str(e)}")

    async def _run(
        self,
        input: CalculatorInput,
        options: ToolRunOptions | None,
        context: RunContext
    ) -> StringToolOutput:
        """Execute the calculation and return formatted output."""
        try:
            expression = input.expression.strip()
            result = self._safe_calculate(expression)

            output = f"🧮 Simple Calculator\n"
            output += f"Expression: {expression}\n"
            output += f"Result: {result}\n"

            if '+' in expression:
                output += "Operation: Addition"
            elif '-' in expression:
                output += "Operation: Subtraction"
            elif '*' in expression:
                output += "Operation: Multiplication"
            elif '/' in expression:
                output += "Operation: Division"

            return StringToolOutput(output)

        except ValueError as e:
            return StringToolOutput(f"❌ Calculation Error: {str(e)}")
        except Exception as e:
            return StringToolOutput(f"❌ Unexpected Error: {str(e)}")


# ── Agent using the custom tool ───────────────────────────────────────────────

async def calculator_agent_example():
    """Math assistant using our custom SimpleCalculatorTool."""
    llm = ChatModel.from_name(
        "watsonx:meta-llama/llama-4-maverick-17b-128e-instruct-fp8",
        ChatModelParameters(temperature=0)
    )

    calculator_agent = RequirementAgent(
        llm=llm,
        tools=[SimpleCalculatorTool()],
        memory=UnconstrainedMemory(),
        instructions="""You are a helpful math assistant. When users ask for calculations,
        use the SimpleCalculator tool to provide accurate results.
        Always show both the expression and the calculated result.""",
        middlewares=[GlobalTrajectoryMiddleware(included=[Tool])],
    )

    print("=" * 60)
    print("EXAMPLE: Custom Tool — Math Assistant")
    print("=" * 60)

    math_queries = [
        "What is 15 + 27?",
        "Calculate 144 divided by 12",
        "I need to know what 8 times 9 equals",
        "What's (10 + 5) * 3 - 7?"
    ]

    for query in math_queries:
        print(f"\n👤 Human: {query}")
        result = await calculator_agent.run(query)
        print(f"🤖 Agent: {result.answer.text}")


async def main() -> None:
    logging.getLogger('asyncio').setLevel(logging.CRITICAL)
    await calculator_agent_example()


if __name__ == "__main__":
    asyncio.run(main())
