import asyncio
from pathlib import Path
from app.camunda.camunda_client import get_zeebe_client

ROOT = Path(__file__).resolve().parents[1]
BPMN_PATH = ROOT / "bpmn" / "leave-approval.bpmn"
PROCESS_ID = "leave_approval"

async def main():
    client = get_zeebe_client()
    # Deploy the model
    await client.deploy_resource(BPMN_PATH)
    print(f"Deployed {BPMN_PATH}")

if __name__ == "__main__":
    asyncio.run(main())
