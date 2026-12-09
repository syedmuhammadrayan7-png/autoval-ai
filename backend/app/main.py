"""FastAPI entry point. MongoDB and the fitted estimator live for the service lifetime."""
from contextlib import asynccontextmanager
from threading import Lock
from fastapi import FastAPI,Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from pipeline.model import load_bundle
from . import admin, auth, workspace
from .config import URI,DATABASE,ORIGIN

@asynccontextmanager
async def lifespan(app):
    client=MongoClient(URI,serverSelectionTimeoutMS=5000)
    try:
        state=app.state
        state.db=client[DATABASE]
        state.training_lock=Lock()
        state.db.users.create_index("email",unique=True)
        for col in (state.db.predictions,state.db.vehicles):
            col.create_index([("user_id",1),("_id",-1)])
        for col in (state.db.refresh_tokens,state.db.login_limits):
            col.create_index("expires",expireAfterSeconds=0)
        admin.publish(state,load_bundle())
        yield
    finally:
        client.close()

app=FastAPI(title="AutoVal AI",version="1.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[ORIGIN],allow_credentials=True,allow_methods=["GET","POST","PUT","DELETE"],allow_headers=["Authorization","Content-Type"])
for router in (auth.router,workspace.router,admin.router):
    app.include_router(router)

@app.exception_handler(RequestValidationError)
async def invalid(request:Request,exc:RequestValidationError):
    return JSONResponse(status_code=422,content={"detail":"; ".join(".".join(map(str,e["loc"][1:]))+" — "+e["msg"] for e in exc.errors())})

@app.exception_handler(PyMongoError)
async def database_error(request:Request,exc:PyMongoError):
    return JSONResponse(status_code=503,content={"detail":"Database is temporarily unavailable"})

@app.get("/health")
def health(request:Request):
    request.app.state.db.command("ping")
    return {"status":"online","model":request.app.state.bundle["version"]}

@app.get("/public/releases")
def releases(request:Request):
    fields=["version","model_type","raw_count","cleaned_count","train_count","test_count","features","market","currency","evaluated_at"]
    return [{k:row.get(k) for k in fields} for row in request.app.state.db.model_versions.find().sort("evaluated_at",-1).limit(20)]
