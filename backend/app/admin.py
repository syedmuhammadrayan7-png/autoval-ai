"""Administrative operations and serialized model publication."""
from fastapi import APIRouter,Depends,HTTPException,Request,Response
from pydantic import Field
from typing import Annotated
from fastapi import Query
from pipeline.model import load_bundle, train
from .security import admin,person,now
from .schemas import AdminEdit
from .workspace import oid,listing

router=APIRouter(prefix="/admin",dependencies=[Depends(admin)])
Offset=Annotated[int,Query(ge=0)]
Limit=Annotated[int,Query(ge=1,le=100)]

def publish(state,bundle):
    db=state.db
    db.model_metrics.replace_one({"_id":bundle["version"]},bundle["metrics"].copy(),upsert=True)
    db.model_versions.replace_one({"_id":bundle["version"]},bundle["metadata"].copy(),upsert=True)
    state.bundle=bundle

def audit(db,user,action,target):
    db.audit_logs.insert_one({"actor":str(user["_id"]),"action":action,"target":target,"timestamp":now().isoformat()})

@router.get("/users")
def users(request:Request,offset:Offset=0,limit:Limit=15):
    col=request.app.state.db.users
    return {"items":[person(u) for u in col.find().sort("_id",-1).skip(offset).limit(limit)],"total":col.count_documents({})}

@router.put("/users/{user_id}")
def update_user(user_id:str,body:AdminEdit,request:Request,user=Depends(admin)):
    db=request.app.state.db
    if user_id==str(user["_id"]):
        raise HTTPException(409,"Use another administrator to change your own access")
    if not db.users.update_one({"_id":oid(user_id)},{"$set":body.model_dump()}).matched_count:
        raise HTTPException(404,"Account not found")
    db.refresh_tokens.delete_many({"user_id":user_id})
    audit(db,user,"account.update",user_id)
    return person(db.users.find_one({"_id":oid(user_id)}))

@router.delete("/users/{user_id}",status_code=204)
def remove_user(user_id:str,request:Request,user=Depends(admin)):
    db=request.app.state.db
    if user_id==str(user["_id"]):
        raise HTTPException(409,"Use another administrator to remove your account")
    if not db.users.delete_one({"_id":oid(user_id)}).deleted_count:
        raise HTTPException(404,"Account not found")
    for col in (db.refresh_tokens,db.vehicles,db.predictions):
        col.delete_many({"user_id":user_id})
    audit(db,user,"account.delete",user_id)
    return Response(status_code=204)

@router.get("/logs")
def logs(request:Request,offset:Offset=0,limit:Limit=15):
    return listing(request.app.state.db.predictions,{},offset,limit)

@router.post("/model/{operation}")
def manage(operation:str,request:Request,user=Depends(admin)):
    if operation not in ("reload","retrain"):
        raise HTTPException(404,"Unknown model operation")
    state=request.app.state
    if not state.training_lock.acquire(blocking=False):
        raise HTTPException(409,"A model operation is already running")
    try:
        if operation=="retrain":
            train()
        bundle=load_bundle()
        publish(state,bundle)
        audit(state.db,user,"model."+operation,bundle["version"])
        return {"version":bundle["version"],"operation":operation}
    finally:
        state.training_lock.release()
