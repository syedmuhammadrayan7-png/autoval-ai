"""Integration coverage uses a separate temporary MongoDB database."""
import os
import uuid
os.environ["MONGO_DB"]="autoval_test_"+uuid.uuid4().hex
from fastapi.testclient import TestClient
from app.main import app
from app.security import hasher
from pipeline.features import Specs
S={"brand":"Maruti","year":2015,"km_driven":60000,"fuel":"Petrol","transmission":"Manual","owner":"First Owner","engine_cc":1197,"power_bhp":82}

def test_authenticated_workflow():
    with TestClient(app) as c:
        db=app.state.db
        try:
            assert c.post("/predict",json=S).status_code==401
            assert c.get("/metrics").status_code==401
            account={"name":"Test Driver","email":"driver@example.com","password":"DriveSecure2026"}
            assert c.post("/register",json=account).status_code==201
            assert c.post("/register",json=account).status_code==409
            assert c.post("/token",data={"username":account["email"],"password":"invalid"}).status_code==401
            token=c.post("/token",data={"username":account["email"],"password":account["password"]}).json()["access_token"]
            h={"Authorization":"Bearer "+token}
            assert c.get("/admin/users",headers=h).status_code==403
            prediction=c.post("/predict",json=S,headers=h)
            assert prediction.status_code==201
            assert prediction.json()["amount"]>0
            assert c.get("/history",headers=h).json()["total"]==1
            assert c.get("/metrics",headers=h).json()["sample_count"]==1360
            body={"name":"Test car","specs":S,"paint":"#acb2ba"}
            created=c.post("/vehicles",json=body,headers=h)
            assert created.status_code==201
            vid=created.json()["id"]
            assert c.put("/vehicles/"+vid,json=body|{"name":"Updated"},headers=h).json()["name"]=="Updated"
            assert c.get("/vehicles/"+vid,headers=h).status_code==200
            assert c.post("/predict",json=S|{"year":2100},headers=h).status_code==422
            second=account|{"email":"second@example.com"}
            assert c.post("/register",json=second).status_code==201
            second_token=c.post("/token",data={"username":second["email"],"password":second["password"]}).json()["access_token"]
            assert c.get("/vehicles/"+vid,headers={"Authorization":"Bearer "+second_token}).status_code==404
            assert c.delete("/vehicles/"+vid,headers=h).status_code==204
            assert c.get("/vehicles/"+vid,headers=h).status_code==404
            db.users.update_one({"email":account["email"]},{"$set":{"role":"admin"}})
            assert c.get("/admin/users",headers=h).status_code==200
            assert c.post("/admin/model/reload",headers=h).status_code==200
            assert c.get("/admin/logs",headers=h).json()["total"]==1
            with app.state.training_lock:
                assert c.post("/admin/model/reload",headers=h).status_code==409
            assert c.post("/refresh").status_code==200
            assert c.post("/logout").status_code==204
            assert c.post("/refresh").status_code==401
        finally:
            db.client.drop_database(db.name)
