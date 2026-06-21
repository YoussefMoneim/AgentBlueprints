"""
Level 2 — Prompt Templates
Dynamic prompts with variable injection — reuse the same template for different inputs.
"""
import asyncio
import logging
from beeai_framework.backend import ChatModel, ChatModelParameters, UserMessage


class SimplePromptTemplate:
    """
    Prompt template using mustache-style {{variable}} placeholders.
    Converts {{variable}} → {variable} then uses Python str.format().
    """

    def __init__(self, template: str):
        self.template = template

    def render(self, variables: dict) -> str:
        """Render the template with provided variables."""
        formatted = self.template
        for key in variables:
            formatted = formatted.replace(f"{{{{{key}}}}}", f"{{{key}}}")
        return formatted.format(**variables)


async def prompt_template_example():
    """Same template, two completely different project evaluations."""
    llm = ChatModel.from_name(
        "watsonx:ibm/granite-4-h-small",
        ChatModelParameters(temperature=0)
    )

    template_content = """
    You are a senior data scientist evaluating a machine learning project proposal.

    Project Details:
    - Project Name: {{project_name}}
    - Business Problem: {{business_problem}}
    - Available Data: {{data_description}}
    - Timeline: {{timeline}}
    - Success Metrics: {{success_metrics}}

    Please provide:
    1. Feasibility assessment (1-10 scale)
    2. Key technical challenges
    3. Recommended approach
    4. Risk mitigation strategies
    5. Expected outcomes

    Be specific and actionable in your recommendations.
    """

    prompt_template = SimplePromptTemplate(template_content)

    scenarios = [
        {
            "project_name": "Smart Inventory Optimization",
            "business_problem": "Reduce inventory costs while maintaining 95% product availability",
            "data_description": "2 years of sales data, supplier lead times, seasonal patterns, 500K records",
            "timeline": "3 months development, 1 month testing",
            "success_metrics": "15% cost reduction, maintain 95% availability, <2% forecast error"
        },
        {
            "project_name": "Fraud Detection System",
            "business_problem": "Detect fraudulent transactions in real-time with minimal false positives",
            "data_description": "1M transaction records, user behavior data, device fingerprints",
            "timeline": "6 months development, 2 months validation",
            "success_metrics": "95% fraud detection rate, <1% false positive rate, <100ms response time"
        }
    ]

    print("=" * 60)
    print("EXAMPLE: Prompt Templates")
    print("=" * 60)

    for i, scenario in enumerate(scenarios, 1):
        print(f"\n=== Project Evaluation {i}: {scenario['project_name']} ===")
        rendered = prompt_template.render(scenario)
        response = await llm.create(messages=[UserMessage(content=rendered)])
        print(response.get_text_content())


async def main() -> None:
    logging.getLogger('asyncio').setLevel(logging.CRITICAL)
    await prompt_template_example()


if __name__ == "__main__":
    asyncio.run(main())
