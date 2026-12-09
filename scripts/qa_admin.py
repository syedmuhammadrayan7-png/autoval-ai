import json,secrets,subprocess
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"backend"))
from app.config import URI,DATABASE
from app.security import hasher,now
from pymongo import MongoClient
with MongoClient(URI) as client:
 db=client[DATABASE]
 password=secrets.token_urlsafe(24)+"Aa1"
 email="admin-qa-"+secrets.token_hex(4)+"@example.com"
 uid=db.users.insert_one({"name":"QA Administrator","email":email,"hash":hasher.hash(password),"role":"admin","active":True,"created":now()}).inserted_id
 try:
  subprocess.run(["node","qa-admin.mjs"],cwd=root/"frontend",input=json.dumps({"email":email,"password":password}),text=True,check=True)
 finally:
  db.users.delete_one({"_id":uid})
  db.refresh_tokens.delete_many({"user_id":str(uid)})
