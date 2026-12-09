"""Create an administrator using credentials supplied for this invocation."""
import os
from pymongo import MongoClient
from .config import URI,DATABASE
from .schemas import Register
from .security import hasher,now

if __name__=="__main__":
    body=Register(name=os.getenv("ADMIN_NAME","Studio Administrator"),email=os.environ["ADMIN_EMAIL"],password=os.environ["ADMIN_PASSWORD"])
    with MongoClient(URI) as client:
        db=client[DATABASE]
        db.users.create_index("email",unique=True)
        db.users.update_one({"email":str(body.email).lower()},{"$set":{"name":body.name,"role":"admin","active":True,"hash":hasher.hash(body.password)},"$setOnInsert":{"created":now()}},upsert=True)
        print("Administrator configured.")
