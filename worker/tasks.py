import os
import json
import asyncio
import logging
from celery import shared_task
from motor.motor_asyncio import AsyncIOMotorClient
import sys

# Add the backend app directory to the path
current_dir = os.path.dirname(os.path.abspath(__file__))  # worker
project_root = os.path.dirname(current_dir)  # TechAssignment
backend_dir = os.path.join(project_root, "backend")
app_dir = os.path.join(backend_dir, "app")
sys.path.insert(0, app_dir)

from services.contract_parser_service import ContractParserService
from services.contract_service import ContractService

# ---------- Logging ----------
logger = logging.getLogger(__name__)

# ---------- Mongo Config ----------
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB_NAME", "contracts_db")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION", "contracts")

# ---------- Initialize Services ----------
parser_service = ContractParserService()

# ---------- Mongo Helper ----------
async def save_to_mongo(contract_id: str, parsed_data: dict, status: str = "completed"):
    """
    Save parsed contract results (or errors) to MongoDB.
    """
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    await collection.update_one(
        {"contract_id": contract_id},  # search by contract_id
        {"$set": {"parsed_data": parsed_data, "status": status}},
        upsert=True,
    )
    client.close()

# ---------- Celery Task ----------
@shared_task(
    name="parse_contract",
    bind=True,  # needed to use self.retry
    autoretry_for=(Exception,),  # automatically retry on any Exception
    retry_kwargs={"max_retries": 3, "countdown": 10},  # retry 3x with 10s delay
    retry_backoff=True,  # exponential backoff (10s, 20s, 40s...)
)
def parse_contract_task(self, file_path: str, contract_id: str):
    """
    Celery task:
    1. Parse uploaded contract with comprehensive parser service.
    2. Store extracted results locally (JSON).
    3. Persist results in MongoDB.
    4. Update contract status in database.
    Retries automatically on failure.
    """
    try:
        # Step 1: Parse contract using the comprehensive parser service
        parsed_data = parser_service.parse_contract(file_path, contract_id)
        
        if parsed_data.get("error"):
            # Parsing failed
            logger.error(f"❌ Contract parsing failed for {contract_id}: {parsed_data['error']}")
            asyncio.run(save_to_mongo(contract_id, {"error": parsed_data["error"]}, status="failed"))
            return {"status": "failed", "error": parsed_data["error"]}
        
        # Step 2: Save results locally
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        results_dir = os.path.join(base_dir, "results")
        os.makedirs(results_dir, exist_ok=True)

        result_path = os.path.join(results_dir, f"{contract_id}.json")
        with open(result_path, "w") as f:
            json.dump(parsed_data, f, indent=2)

        # Step 3: Save results in MongoDB
        asyncio.run(save_to_mongo(contract_id, parsed_data, status="completed"))
        
        # Step 4: Update contract status in the main database
        try:
            # Initialize contract service and update the contract
            contract_service = ContractService()
            asyncio.run(contract_service.update_contract_data(contract_id, parsed_data))
        except Exception as e:
            logger.warning(f"⚠️ Failed to update contract service: {e}")
            # Continue anyway as the data is saved in MongoDB

        logger.info(f"✅ Contract {contract_id} parsed successfully.")
        return {"status": "completed", "path": result_path, "data": parsed_data}

    except Exception as e:
        error_message = str(e)
        logger.error(f"❌ Error parsing contract {contract_id}: {error_message}")

        # Save error to Mongo
        try:
            asyncio.run(save_to_mongo(contract_id, {"error": error_message}, status="failed"))
        except Exception as mongo_err:
            logger.error(f"❌ Failed to save error in MongoDB: {mongo_err}")

        # Retry the task (up to max_retries)
        raise self.retry(exc=e)