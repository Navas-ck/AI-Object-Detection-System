from fastapi import APIRouter, UploadFile, File, Form, BackgroundTasks, HTTPException
from app.models import VerificationRequest, ProductInfo, VerificationResult
from app.database import db
from app.services.ai_engine import run_verification
from app.services.manager import manager
import json
import asyncio
from uuid import uuid4
from datetime import datetime

router = APIRouter()

async def process_verification(request_id: str, image_bytes: bytes, product_info: dict):
    # 1. Update status: Processing
    await manager.send_status(request_id, "processing", "Analyzing image...")
    await db.db.requests.update_one(
        {"requestIdentifier": request_id},
        {"$set": {"status": "processing"}}
    )

    try:
        # 2. Run AI Logic
        await manager.send_status(request_id, "thinking", "Comparing with product details...")
        result_data = await run_verification(image_bytes, product_info)
        
        # 3. Save Result
        final_result = VerificationResult(
            requestIdentifier=request_id,
            matchedStatus=result_data['matchedStatus'],
            description=result_data['description']
        )
        
        await db.db.requests.update_one(
            {"requestIdentifier": request_id},
            {"$set": {"status": "completed", "result": final_result.dict()}}
        )
        
        # 4. Notify Completion
        await manager.send_status(request_id, "completed", message=None, result=final_result.dict())

    except Exception as e:
        print(f"Error processing {request_id}: {e}")
        await db.db.requests.update_one(
            {"requestIdentifier": request_id},
            {"$set": {"status": "failed", "error": str(e)}}
        )
        await manager.send_status(request_id, "failed", f"Error: {str(e)}")


@router.post("/verify_product")
async def verify_product(
    background_tasks: BackgroundTasks,
    image: UploadFile = File(...),
    productInfo: str = Form(...)
):
    try:
        product_info_dict = json.loads(productInfo)
        # Validate using Pydantic
        p_info = ProductInfo(**product_info_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid productInfo JSON: {str(e)}")

    request_id = str(uuid4())
    image_content = await image.read()
    
    # Initial DB Record
    new_request = VerificationRequest(
        requestIdentifier=request_id,
        product_info=product_info_dict,
        image_filename=image.filename
    )
    
    await db.db.requests.insert_one(new_request.dict())

    # Start Background Task
    background_tasks.add_task(process_verification, request_id, image_content, product_info_dict)

    return {"requestIdentifier": request_id, "message": "Verification started.", "status_endpoint": f"/response/{request_id}"}


@router.get("/response/{requestIdentifier}")
async def get_response(requestIdentifier: str):
    record = await db.db.requests.find_one({"requestIdentifier": requestIdentifier})
    if not record:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Convert _id to str if needed or just exclude it
    if "_id" in record:
        del record["_id"]
        
    return record
