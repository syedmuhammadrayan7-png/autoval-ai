"""OAuth2 access control and rotating opaque refresh sessions."""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from bson import ObjectId
from fastapi import Depends, HTTPException, Request, Response
from fastapi.security import OAuth2PasswordBearer
from .config import SECRET, ORIGIN

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(32))
scheme = OAuth2PasswordBearer(tokenUrl="token")
COOKIE = "autoval_refresh"

def now():
    return datetime.now(timezone.utc)

def denied():
    return HTTPException(401, "Invalid or expired credentials", headers={"WWW-Authenticate":"Bearer"})

def current(request: Request, token: str = Depends(scheme)):
    try:
        claims = jwt.decode(token, SECRET, algorithms=["HS256"], audience="autoval", options={"require":["sub","role","exp"]})
        if not ObjectId.is_valid(claims["sub"]):
            raise denied()
        user = request.app.state.db.users.find_one({"_id":ObjectId(claims["sub"]), "active":True})
    except jwt.PyJWTError:
        raise denied()
    if user is None:
        raise denied()
    return user

def admin(user=Depends(current)):
    if user["role"] != "admin":
        raise HTTPException(403, "Administrator access required")
    return user

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def check_origin(request):
    if request.headers.get("origin") not in (None, ORIGIN):
        raise HTTPException(403, "Unrecognized request origin")

def issue(db, user, response: Response):
    uid = str(user["_id"])
    access = jwt.encode({"sub":uid,"role":user["role"],"iat":now(),"exp":now()+timedelta(minutes=20),"aud":"autoval"},SECRET,algorithm="HS256")
    refresh = secrets.token_urlsafe(48)
    db.refresh_tokens.insert_one({"_id":digest(refresh),"user_id":uid,"expires":now()+timedelta(days=7)})
    response.set_cookie(COOKIE,refresh,httponly=True,samesite="strict",secure=ORIGIN.startswith("https://"),max_age=604800,path="/")
    response.headers["Cache-Control"] = "no-store"
    return {"access_token":access,"token_type":"bearer"}

def person(user):
    return {key:user[key] for key in ("name","email","role","active")} | {"id":str(user["_id"])}
