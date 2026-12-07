from flask import Flask, jsonify, render_template, request, session, redirect, url_for
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess, threading, os
from functools import wraps
from werkzeug.security import check_password_hash, generate_password_hash
app=Flask(__name__); app.secret_key=os.environ.get("SECRET_KEY", "foodloop-academic-demo-change-before-production"); ROOT=Path(__file__).resolve().parent; SRC=ROOT/"cpp/foodloop_engine.cpp"; BIN=ROOT/"foodloop_engine"; LOCK=threading.Lock()
CATS=["Bakery","Dairy","Fruits","Vegetables","Meals","Packaged Food"]
EDGES=[("Gulberg","Garden Town",5),("Gulberg","DHA",8),("Gulberg","Model Town",7),("Garden Town","Faisal Town",4),("Garden Town","Model Town",5),("Faisal Town","Johar Town",6),("Model Town","Johar Town",7),("Johar Town","Wapda Town",5),("Johar Town","Iqbal Town",6),("Iqbal Town","Wapda Town",4),("DHA","Model Town",9),("DHA","Faisal Town",10)]
def future(h): return (datetime.now(timezone.utc)+timedelta(hours=h)).isoformat()
def seed():
 return {"donations":[
 {"id":"FD-101","donor":"Demo Sunrise Bakery","item":"Fresh Bread Loaves","category":"Bakery","quantity":30,"unit":"loaves","location":"Gulberg","expiry":future(5),"pickup_by":future(3),"status":"Available"},
 {"id":"FD-102","donor":"Demo Green Basket","item":"Seasonal Apples","category":"Fruits","quantity":18,"unit":"kg","location":"Model Town","expiry":future(12),"pickup_by":future(8),"status":"Available"},
 {"id":"FD-103","donor":"Demo City Kitchen","item":"Cooked Rice Meals","category":"Meals","quantity":25,"unit":"portions","location":"Johar Town","expiry":future(3),"pickup_by":future(2),"status":"Available"},
 {"id":"FD-104","donor":"Demo Dairy Corner","item":"Yogurt Packs","category":"Dairy","quantity":12,"unit":"packs","location":"DHA","expiry":future(24),"pickup_by":future(18),"status":"Available"},
 {"id":"FD-105","donor":"Demo Veg Mart","item":"Mixed Vegetables","category":"Vegetables","quantity":22,"unit":"kg","location":"Iqbal Town","expiry":future(9),"pickup_by":future(6),"status":"Available"},
 {"id":"FD-106","donor":"Demo Snack House","item":"Packaged Snack Boxes","category":"Packaged Food","quantity":40,"unit":"boxes","location":"Garden Town","expiry":future(48),"pickup_by":future(36),"status":"Available"}],
 "organizations":[
 {"id":"ORG-01","name":"Demo Hope Shelter","type":"Shelter","location":"Garden Town","categories":["Bakery","Meals","Fruits"],"capacity":70,"occupied":25,"pickup":True,"preferences":["Bakery","Meals"]},
 {"id":"ORG-02","name":"Demo Community Kitchen","type":"Community Kitchen","location":"Johar Town","categories":["Meals","Vegetables","Dairy"],"capacity":60,"occupied":15,"pickup":True,"preferences":["Meals","Vegetables"]},
 {"id":"ORG-03","name":"Demo Food Bank","type":"Food Bank","location":"Model Town","categories":["Bakery","Dairy","Fruits","Vegetables","Packaged Food"],"capacity":100,"occupied":58,"pickup":True,"preferences":["Fruits","Dairy"]},
 {"id":"ORG-04","name":"Demo Care Centre","type":"NGO","location":"DHA","categories":["Bakery","Meals","Dairy","Packaged Food"],"capacity":50,"occupied":10,"pickup":False,"preferences":["Dairy"]},
 {"id":"ORG-05","name":"Demo Family Support","type":"Charity","location":"Wapda Town","categories":["Fruits","Vegetables","Packaged Food"],"capacity":45,"occupied":20,"pickup":True,"preferences":["Vegetables","Fruits"]}],"allocations":[]}
DATA=seed()
def dt(x): return datetime.fromisoformat(x.replace("Z","+00:00"))
def active(d): return d["status"]=="Available" and dt(d["expiry"])>datetime.now(timezone.utc) and dt(d["pickup_by"])>datetime.now(timezone.utc)
def compile_engine():
 # Vercel functions use a read-only deployment filesystem. The C++17
 # executable is compiled during the Vercel build and bundled with the app.
 if BIN.exists() and os.access(BIN, os.X_OK):
  return str(BIN)
 if os.environ.get("VERCEL"):
  raise RuntimeError("C++17 engine binary is missing from the deployment bundle. Check the Vercel build command.")
 # Local development fallback: compile the engine on first use.
 r=subprocess.run(["g++","-std=c++17","-O2",str(SRC),"-o",str(BIN)],capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[-1000:])
 return str(BIN)
def ranked_matches(d):
 with LOCK:
  lines=[]
  for x in DATA["donations"]:
   if active(x): lines.append(f'D|{x["id"]}|{x["category"]}|{x["quantity"]}|{int(dt(x["expiry"]).timestamp())}|{x["location"]}')
  for o in DATA["organizations"]:
   lines.append(f'O|{o["id"]}|{o["name"]}|{o["location"]}|{",".join(o["categories"])}|{o["capacity"]-o["occupied"]}|{int(o["pickup"])}|{",".join(o["preferences"])}')
  lines += [f"E|{a}|{b}|{w}" for a,b,w in EDGES]
  p=subprocess.run([compile_engine()],input="\n".join(lines)+"\n",capture_output=True,text=True,timeout=8)
  if p.returncode: raise RuntimeError(p.stderr or "C++ engine failed")
  result=[]
  for row in p.stdout.splitlines():
   z=row.split("|")
   if len(z)==5 and z[0]=="MATCH" and z[1]==d["id"]:
    o=next((v for v in DATA["organizations"] if v["id"]==z[2]),None)
    if o: result.append({"organization":o,"distance":round(float(z[3]),1),"score":round(float(z[4]),2)})
  return sorted(result,key=lambda x:x["score"],reverse=True)
@app.get("/")
def home():\n if not session.get("user"): return redirect(url_for("login"))\n return render_template("index.html")
@app.get("/api/health")
def health():
 try: compile_engine(); return jsonify(ok=True,engine="C++17 ready",demo=True)
 except Exception as e: return jsonify(ok=False,error=str(e)),500
@app.get("/api/data")
def data():
 ordered=sorted([d for d in DATA["donations"] if active(d)],key=lambda x:dt(x["expiry"]))
 return jsonify(donations=DATA["donations"],organizations=DATA["organizations"],allocations=DATA["allocations"],categories=CATS,available_count=len(ordered),demo=True)
@app.get("/api/matches/<did>")
def get_matches(did):
 d=next((x for x in DATA["donations"] if x["id"]==did),None)
 if not d: return jsonify(error="Donation not found"),404
 if not active(d): return jsonify(error="Expired, pickup deadline passed, or already allocated."),400
 try:\n  matches=ranked_matches(d)\n  if session["user"]["role"]=="organization": matches=[m for m in matches if m["organization"]["id"]==session["user"].get("organization_id")]\n  return jsonify(donation=d,matches=matches,engine="C++17")
 except Exception as e: return jsonify(error=str(e)),500
@app.post("/api/allocate")
def allocate():
 p=request.get_json(silent=True) or {}; d=next((x for x in DATA["donations"] if x["id"]==p.get("donation_id")),None); o=next((x for x in DATA["organizations"] if x["id"]==p.get("organization_id")),None)
 if not d or not o: return jsonify(error="Invalid demo record"),400\n if session["user"]["role"]=="organization" and o["id"]!=session["user"].get("organization_id"): return jsonify(error="Organizations can only allocate to their own account"),403
 if not active(d): return jsonify(error="Donation is no longer available"),400
 if not any(x["organization"]["id"]==o["id"] for x in ranked_matches(d)): return jsonify(error="Organization is not eligible in C++ matching results"),400
 d["status"]="Allocated"; o["occupied"]+=d["quantity"]
 rec={"id":f"AL-{1001+len(DATA['allocations'])}","item":d["item"],"organization":o["name"],"quantity":d["quantity"],"unit":d["unit"],"allocated_at":datetime.now(timezone.utc).isoformat(),"status":"Allocated"}
 DATA["allocations"].append(rec); return jsonify(success=True,allocation=rec)
@app.post("/api/reset")
def reset():
 global DATA; DATA=seed(); return jsonify(success=True,message="Demo records reset")
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
