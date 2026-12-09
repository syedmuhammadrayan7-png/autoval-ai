"""Registration, accounts, and OAuth password-flow endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from pymongo.errors import DuplicateKeyError
from argon2.exceptions import VerificationError
from bson import ObjectId
from .schemas import Profile, Register, Token
from .security import COOKIE, check_origin, current, denied, digest, DUMMY_HASH, hasher, issue, now, person

router = APIRouter()

@router.post("/register",status_code=201)
def register(body:Register, request:Request):
    db = request.app.state.db
    row = {"email":str(body.email).lower(),"name":body.name,"hash":hasher.hash(body.password),"role":"user","active":True,"created":now()}
    try:
        db.users.insert_one(row)
    except DuplicateKeyError:
        raise HTTPException(409,"An account with that email already exists")
    return person(row)

@router.post("/token",response_model=Token)
def login(request:Request,response:Response, form:OAuth2PasswordRequestForm=Depends()):
    check_origin(request)
    db=request.app.state.db
    import datetime
    address=request.client.host if request.client else "local"
    # Fixed five-minute windows expire automatically through MongoDB TTL.
    timestamp=now()
    key=digest(address)+str(int(timestamp.timestamp())//300)
    from pymongo import ReturnDocument
    counter=db.login_limits.find_one_and_update({"_id":key},{"$inc":{"count":1},"$setOnInsert":{"expires":timestamp+datetime.timedelta(minutes=6)}},upsert=True,return_document=ReturnDocument.AFTER)
    if counter["count"]>60:
        raise HTTPException(429,"Too many login attempts. Try again in five minutes.")
    user=db.users.find_one({"email":form.username.lower()})
    try:
        hasher.verify(user["hash"] if user else DUMMY_HASH,form.password)
    except VerificationError:
        raise denied()
    if not user or not user["active"]:
        raise denied()
    return issue(db,user,response)

@router.post("/refresh",response_model=Token)
def refresh(request:Request,response:Response):
    check_origin(request)
    db=request.app.state.db
    session=db.refresh_tokens.find_one_and_delete({"_id":digest(request.cookies.get(COOKIE,"")),"expires":{"$gt":now()}})
    user=db.users.find_one({"_id":ObjectId(session["user_id"]),"active":True}) if session else None
    if not user:
        raise denied()
    return issue(db,user,response)

@router.post("/logout",status_code=204)
def logout(request:Request,response:Response):
    check_origin(request)
    request.app.state.db.refresh_tokens.delete_one({"_id":digest(request.cookies.get(COOKIE,""))})
    response.delete_cookie(COOKIE,path="/",samesite="strict")

@router.get("/me")
def me(user=Depends(current)):
    return person(user)

@router.put("/me")
def edit(body:Profile,request:Request,user=Depends(current)):
    request.app.state.db.users.update_one({"_id":user["_id"]},{"$set":body.model_dump()})
    return person(user | body.model_dump())
