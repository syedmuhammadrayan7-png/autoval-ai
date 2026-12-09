"""Project-scoped Windows service launcher. Run via the batch files at repository root."""
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/".runtime"
BACK=ROOT/"backend"
WEB=ROOT/"frontend"
PY=BACK/".venv/Scripts/python.exe"
STATE=RUN/"services.json"
RUN.mkdir(exist_ok=True)
records=json.loads(STATE.read_text()) if STATE.exists() else []

def run(cmd,cwd):
    subprocess.run(cmd,cwd=cwd,check=True)

def ready(url):
    try:
        with urlopen(url,timeout=4) as r:
            return r.status==200
    except OSError:
        return False

def launch(name,cmd,cwd,env=None):
    import psutil
    with (RUN/(name+".out.log")).open("ab") as out,(RUN/(name+".err.log")).open("ab") as err:
        child=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=out,stderr=err,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    records.append({"name":name,"pid":child.pid,"created":psutil.Process(child.pid).create_time()})
    STATE.write_text(json.dumps(records))

def wait(url,name):
    for _ in range(100):
        if ready(url):return
        time.sleep(.7)
    raise RuntimeError(f"{name} did not start. Inspect {RUN}/{name}.err.log")

def mongo_ready(uri):
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
    try:
        with MongoClient(uri,serverSelectionTimeoutMS=800) as c:c.admin.command("ping")
        return True
    except PyMongoError:return False

def stop():
    import psutil
    from pymongo import MongoClient
    from pymongo.errors import AutoReconnect
    for record in reversed(records):
        try:
            proc=psutil.Process(record["pid"])
            if proc.create_time()!=record["created"]:continue
            if record["name"]=="mongodb":
                with MongoClient("mongodb://127.0.0.1:27017",serverSelectionTimeoutMS=2000) as c:
                    try:c.admin.command({"shutdown":1,"force":True})
                    except AutoReconnect:pass
            else:
                children=proc.children(recursive=True)
                proc.terminate()
                for child in children:
                    try:child.terminate()
                    except psutil.NoSuchProcess:pass
        except psutil.NoSuchProcess:pass
    STATE.write_text("[]")

def main(action):
    if action=="setup":
        if not PY.exists():run(["py","-3.13","-m","venv",BACK/".venv"],ROOT)
        run([PY,"-m","pip","install","-r","requirements.txt"],BACK)
        for cwd in (WEB,ROOT/"express-service"):run([shutil.which("npm.cmd"),"ci","--include=dev","--no-fund","--no-audit"],cwd)
        run([PY,__file__,"configure"],ROOT)
        return
    if action=="stop":stop();return
    env=BACK/".env"
    if not env.exists():
        env.write_text((BACK/".env.example").read_text().replace("JWT_SECRET=","JWT_SECRET="+secrets.token_urlsafe(48)))
    if action=="train" or not (BACK/"artifacts/valuation.joblib").exists():
        run([PY,"-m","pipeline.model"],BACK)
        if action=="train":return
    from dotenv import dotenv_values
    uri=os.environ.get("MONGO_URI") or dotenv_values(env)["MONGO_URI"]
    if action=="configure":
        if not mongo_ready(uri):run([PY,ROOT/"scripts/get_mongo.py"],ROOT)
        print("Setup finished. Run start.bat.");return
    if not mongo_ready(uri):
        if uri!="mongodb://127.0.0.1:27017":raise RuntimeError("The configured MongoDB is unavailable.")
        data=RUN/"database";data.mkdir(exist_ok=True)
        launch("mongodb",[RUN/"mongod.exe","--dbpath",data,"--bind_ip","127.0.0.1","--port","27017"],ROOT)
        for _ in range(20):
            if mongo_ready(uri):break
            time.sleep(.5)
        else:raise RuntimeError("MongoDB failed to start")
    if not ready("http://127.0.0.1:8000/health"):
        launch("api",[PY,"-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000"],BACK)
        wait("http://127.0.0.1:8000/health","api")
    node=shutil.which("node")
    if not ready("http://127.0.0.1:4001/releases"):
        launch("releases",[node,"--env-file-if-exists=.env","src/index.mjs"],ROOT/"express-service")
        wait("http://127.0.0.1:4001/releases","releases")
    if action=="api":return
    if not ready("http://localhost:3000"):
        mode=["start"] if (WEB/".next/BUILD_ID").exists() else ["dev","--webpack"]
        launch("frontend",[node,"node_modules/next/dist/bin/next",*mode,"-H","localhost","-p","3000"],WEB,env=os.environ | {"NODE_ENV":"production" if mode[0]=="start" else "development"})
        wait("http://localhost:3000","frontend")
    print("AutoVal AI is running at http://localhost:3000")

if __name__=="__main__":main(sys.argv[1])
