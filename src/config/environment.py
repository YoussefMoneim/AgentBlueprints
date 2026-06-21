"""
Environment configuration for BeeAI Framework examples.

In IBM Skills Network labs, credentials are pre-configured.
For your own environment, copy .env.example to .env and fill in your credentials.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# WatsonX configuration
WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "skills-network")
WATSONX_URL = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

# Set defaults for Skills Network environment
os.environ.setdefault("WATSONX_PROJECT_ID", WATSONX_PROJECT_ID)

# Model IDs used throughout the project
MODELS = {
    "large":    "watsonx:meta-llama/llama-4-maverick-17b-128e-instruct-fp8",
    "small":    "watsonx:ibm/granite-4-h-small",
    "openai":   "openai:gpt-5-nano",
}

def verify_environment():
    """Check that required env variables are set."""
    required = ["WATSONX_PROJECT_ID"]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        raise EnvironmentError(f"Missing environment variables: {missing}")
    print("✅ Environment configured successfully!")
    print(f"   WatsonX Project: {WATSONX_PROJECT_ID}")

if __name__ == "__main__":
    verify_environment()
