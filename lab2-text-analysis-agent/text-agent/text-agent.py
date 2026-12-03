
from dotenv import load_dotenv
from pathlib import Path
import os
import sys

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient


APP_DIR = Path(__file__).resolve().parent
if APP_DIR.name == "solution":
    APP_DIR = APP_DIR.parent


def main():
    try:
        os.system("cls" if os.name == "nt" else "clear")

        # Get configuration settings
        load_dotenv(APP_DIR / ".env")
        foundry_endpoint = os.getenv("FOUNDRY_ENDPOINT", "")
        agent_name = os.getenv("AGENT_NAME", "Text-Analysis-Agent")

        if "<" in foundry_endpoint or "/api/projects/" not in foundry_endpoint:
            sys.exit("FOUNDRY_ENDPOINT must be your full Foundry project endpoint.")

        # Get project client
        project_client = AIProjectClient(
            endpoint=foundry_endpoint,
            credential=DefaultAzureCredential(),
        )

        # Get an OpenAI client
        openai_client = project_client.get_openai_client()

        # Use the agent to get a response
        prompt = input("User prompt: ")

        response = openai_client.responses.create(
            input=[{"role": "user", "content": prompt}],
            extra_body={
                "agent_reference": {
                    "name": agent_name,
                    "type": "agent_reference",
                }
            },
        )

        approvals = [
            item for item in response.output
            if item.type == "mcp_approval_request"
        ]

        if approvals:
            print(
                "The agent is waiting for tool approval. Set the Azure Language "
                "tool to 'Always auto-approve all tools' in Foundry, save, "
                "and run again."
            )
        else:
            print(f"{agent_name}: {response.output_text}")

        # Show response details
        print(f"\nResponse Details: {response.model_dump_json(indent=2)}")

    except Exception as ex:
        print(f"\nError: {ex}")
        print("See docs/troubleshooting.md")


if __name__ == "__main__":
    main()
