"""Valuations and user-scoped vehicle records."""
from datetime import datetime
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from .schemas import Prediction, Vehicle
from .security import current, now
from pipeline.features import Specs
from pipeline.model import predict as estimate

router = APIRouter()

def public(row):
    return {"id":str(row["_id"])} | {k:v for k,v in row.items() if k!="_id"}

def oid(value):
    if not ObjectId.is_valid(value):
        raise HTTPException(404,"Record not found")
    return ObjectId(value)

def owned(collection, value, user):
    row=collection.find_one({"_id":oid(value),"user_id":str(user["_id"])})
    if row is None:
        raise HTTPException(404,"Record not found")
    return row

def listing(collection,where,offset,limit):
    return {"items":[public(row) for row in collection.find(where).sort("_id",-1).skip(offset).limit(limit)],"total":collection.count_documents(where)}

@router.post("/predict",response_model=Prediction,status_code=201)
def predict(body:Specs,request:Request,user=Depends(current)):
    state=request.app.state
    bundle=state.bundle
    specs=body.model_dump()
    row={"user_id":str(user["_id"]),"specs":specs,"amount":round(float(estimate(bundle,specs)),2),"currency":"INR","version":bundle["version"],"timestamp":now().isoformat()}
    state.db.predictions.insert_one(row)
    return public(row)

@router.get("/metrics")
def metrics(request:Request,user=Depends(current)):
    bundle=request.app.state.bundle
    row=request.app.state.db.model_metrics.find_one({"_id":bundle["version"]},{"_id":0})
    if row is None:
        raise HTTPException(503,"Evaluation unavailable")
    meta=bundle["metadata"]
    return row | {"model_type":meta["model_type"],"trained_at":meta.get("trained_at", meta["evaluated_at"])}

@router.get("/history")
def history(request:Request,offset:int=Query(0,ge=0),limit:int=Query(15,ge=1,le=100),brand:str=Query("",max_length=80),user=Depends(current)):
    where={"user_id":str(user["_id"])}
    if brand:
        where["specs.brand"]=brand
    return listing(request.app.state.db.predictions,where,offset,limit)

@router.get("/history/{prediction_id}")
def prediction(prediction_id:str,request:Request,user=Depends(current)):
    return public(owned(request.app.state.db.predictions,prediction_id,user))

@router.get("/vehicles")
def vehicles(request:Request,offset:int=Query(0,ge=0),limit:int=Query(15,ge=1,le=100),user=Depends(current)):
    return listing(request.app.state.db.vehicles,{"user_id":str(user["_id"])},offset,limit)

@router.post("/vehicles",status_code=201)
def create(body:Vehicle,request:Request,user=Depends(current)):
    row=body.model_dump() | {"user_id":str(user["_id"]),"timestamp":now().isoformat()}
    request.app.state.db.vehicles.insert_one(row)
    return public(row)

@router.get("/vehicles/{vehicle_id}")
def vehicle(vehicle_id:str,request:Request,user=Depends(current)):
    return public(owned(request.app.state.db.vehicles,vehicle_id,user))

@router.put("/vehicles/{vehicle_id}")
def update(vehicle_id:str,body:Vehicle,request:Request,user=Depends(current)):
    col=request.app.state.db.vehicles
    from pymongo import ReturnDocument
    row=col.find_one_and_update({"_id":oid(vehicle_id),"user_id":str(user["_id"])},{"$set":body.model_dump()},{"user_id":1,"timestamp":1,"specs":1,"name":1,"paint":1},return_document=ReturnDocument.AFTER)
    if not row:
        raise HTTPException(404,"Record not found")
    return public(row)

@router.delete("/vehicles/{vehicle_id}",status_code=204)
def delete(vehicle_id:str,request:Request,user=Depends(current)):
    result=request.app.state.db.vehicles.delete_one({"_id":oid(vehicle_id),"user_id":str(user["_id"])})
    if not result.deleted_count:
        raise HTTPException(404,"Record not found")
    return Response(status_code=204)
