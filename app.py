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
 {"id":"ORG-05","name":"Demo Family Support","type":"Charity","location":"Wapda Town","categories":["Fruits","Vegetables","Packaged Food"],"capacity":45,"occupied":20,"pickup":True,"preferences":["Vegetables","Fruits"]},
 {"id":"ORG-06","name":"Demo Rahma Welfare Centre","type":"Welfare Centre","location":"Gulberg","categories":["Bakery","Meals","Fruits"],"capacity":55,"occupied":12,"pickup":true,"preferences":["Bakery","Meals"]},
 {"id":"ORG-07","name":"Demo Al-Khidmat Community Hub","type":"Community Hub","location":"Model Town","categories":["Meals","Vegetables","Dairy"],"capacity":65,"occupied":18,"pickup":true,"preferences":["Meals","Vegetables"]},
 {"id":"ORG-08","name":"Demo Edhi Support Kitchen","type":"Support Kitchen","location":"DHA","categories":["Bakery","Dairy","Fruits","Packaged Food"],"capacity":80,"occupied":24,"pickup":true,"preferences":["Fruits","Dairy"]},
 {"id":"ORG-09","name":"Demo Helping Hands Shelter","type":"Shelter","location":"Garden Town","categories":["Bakery","Meals","Vegetables"],"capacity":50,"occupied":9,"pickup":true,"preferences":["Bakery","Vegetables"]},
 {"id":"ORG-10","name":"Demo Noor Food Centre","type":"Food Centre","location":"Faisal Town","categories":["Fruits","Vegetables","Packaged Food"],"capacity":45,"occupied":14,"pickup":true,"preferences":["Vegetables","Fruits"]},
 {"id":"ORG-11","name":"Demo Umeed Foundation","type":"NGO","location":"Johar Town","categories":["Bakery","Meals","Dairy"],"capacity":70,"occupied":21,"pickup":false,"preferences":["Meals","Dairy"]},
 {"id":"ORG-12","name":"Demo Insaniyat Welfare Trust","type":"Welfare Trust","location":"Iqbal Town","categories":["Fruits","Vegetables","Dairy"],"capacity":60,"occupied":16,"pickup":true,"preferences":["Fruits","Vegetables"]},
 {"id":"ORG-13","name":"Demo Community Care Home","type":"Care Home","location":"Wapda Town","categories":["Bakery","Meals","Packaged Food"],"capacity":48,"occupied":11,"pickup":true,"preferences":["Bakery","Meals"]},
 {"id":"ORG-14","name":"Demo Khana Ghar","type":"Community Kitchen","location":"Garden Town","categories":["Meals","Vegetables","Dairy","Fruits"],"capacity":75,"occupied":20,"pickup":true,"preferences":["Meals","Vegetables"]},
 {"id":"ORG-15","name":"Demo Hope & Health Centre","type":"NGO","location":"Model Town","categories":["Bakery","Dairy","Packaged Food"],"capacity":58,"occupied":13,"pickup":true,"preferences":["Dairy","Packaged Food"]}],"allocations":[]}
DATA=seed()

# Predefined academic demo accounts: 3 admins, 15 organizations, 30 donors.
# Passwords are intentionally demo-only; see DEMO_ACCOUNT_CREDENTIALS.csv.
_ACCOUNT_ROWS = [
    ("admin01", "Admin@2026-01", "admin", "FoodLoop Main Admin", None),
    ("admin02", "Admin@2026-02", "admin", "FoodLoop Operations Admin", None),
    ("admin03", "Admin@2026-03", "admin", "FoodLoop Support Admin", None),
    ("org01", "Org@2026-01", "organization", "Demo Hope Shelter", "ORG-01"),
    ("org02", "Org@2026-02", "organization", "Demo Community Kitchen", "ORG-02"),
    ("org03", "Org@2026-03", "organization", "Demo Food Bank", "ORG-03"),
    ("org04", "Org@2026-04", "organization", "Demo Care Centre", "ORG-04"),
    ("org05", "Org@2026-05", "organization", "Demo Family Support", "ORG-05"),
    ("org06", "Org@2026-06", "organization", "Demo Rahma Welfare Centre", "ORG-06"),
    ("org07", "Org@2026-07", "organization", "Demo Al-Khidmat Community Hub", "ORG-07"),
    ("org08", "Org@2026-08", "organization", "Demo Edhi Support Kitchen", "ORG-08"),
    ("org09", "Org@2026-09", "organization", "Demo Helping Hands Shelter", "ORG-09"),
    ("org10", "Org@2026-10", "organization", "Demo Noor Food Centre", "ORG-10"),
    ("org11", "Org@2026-11", "organization", "Demo Umeed Foundation", "ORG-11"),
    ("org12", "Org@2026-12", "organization", "Demo Insaniyat Welfare Trust", "ORG-12"),
    ("org13", "Org@2026-13", "organization", "Demo Community Care Home", "ORG-13"),
    ("org14", "Org@2026-14", "organization", "Demo Khana Ghar", "ORG-14"),
    ("org15", "Org@2026-15", "organization", "Demo Hope & Health Centre", "ORG-15"),
    ("donor01", "Donor@2026-01", "donor", "Demo Sunrise Bakery", None),
    ("donor02", "Donor@2026-02", "donor", "Demo Green Basket", None),
    ("donor03", "Donor@2026-03", "donor", "Demo City Kitchen", None),
    ("donor04", "Donor@2026-04", "donor", "Demo Dairy Corner", None),
    ("donor05", "Donor@2026-05", "donor", "Demo Veg Mart", None),
    ("donor06", "Donor@2026-06", "donor", "Demo Snack House", None),
    ("donor07", "Donor@2026-07", "donor", "Demo Fresh Mart", None),
    ("donor08", "Donor@2026-08", "donor", "Demo Daily Bakes", None),
    ("donor09", "Donor@2026-09", "donor", "Demo Family Restaurant", None),
    ("donor10", "Donor@2026-10", "donor", "Demo Lahore Bakers", None),
    ("donor11", "Donor@2026-11", "donor", "Demo Green Harvest", None),
    ("donor12", "Donor@2026-12", "donor", "Demo Meal Share", None),
    ("donor13", "Donor@2026-13", "donor", "Demo Sweet Oven", None),
    ("donor14", "Donor@2026-14", "donor", "Demo Farm Fresh", None),
    ("donor15", "Donor@2026-15", "donor", "Demo Healthy Kitchen", None),
    ("donor16", "Donor@2026-16", "donor", "Demo Food Point", None),
    ("donor17", "Donor@2026-17", "donor", "Demo Fresh Choice", None),
    ("donor18", "Donor@2026-18", "donor", "Demo Urban Bakery", None),
    ("donor19", "Donor@2026-19", "donor", "Demo Dairy Delight", None),
    ("donor20", "Donor@2026-20", "donor", "Demo Veggie World", None),
    ("donor21", "Donor@2026-21", "donor", "Demo Community Meals", None),
    ("donor22", "Donor@2026-22", "donor", "Demo Harvest Hub", None),
    ("donor23", "Donor@2026-23", "donor", "Demo Bakers Street", None),
    ("donor24", "Donor@2026-24", "donor", "Demo Nourish Foods", None),
    ("donor25", "Donor@2026-25", "donor", "Demo Sunrise Cafe", None),
    ("donor26", "Donor@2026-26", "donor", "Demo Organic Basket", None),
    ("donor27", "Donor@2026-27", "donor", "Demo Tasty Corner", None),
    ("donor28", "Donor@2026-28", "donor", "Demo Fresh Express", None),
    ("donor29", "Donor@2026-29", "donor", "Demo Good Food Store", None),
    ("donor30", "Donor@2026-30", "donor", "Demo Hope Foods", None)
]
DEMO_USERS = {}
for _username, _password, _role, _name, _org_id in _ACCOUNT_ROWS:
    _account = {"password": generate_password_hash(_password), "role": _role, "name": _name}
    if _role == "organization":
        _account["organization_id"] = _org_id
    elif _role == "donor":
        _account["donor"] = _name
    DEMO_USERS[_username] = _account
def login_required(fn):
 @wraps(fn)
 def wrapped(*args,**kwargs):
  if not session.get("user"): return jsonify(error="Please log in first"),401
  return fn(*args,**kwargs)
 return wrapped
def roles_required(*roles):
 def deco(fn):
  @wraps(fn)
  def wrapped(*args,**kwargs):
   if not session.get("user"): return jsonify(error="Please log in first"),401
   if session["user"].get("role") not in roles: return jsonify(error="You do not have permission for this action"),403
   return fn(*args,**kwargs)
  return wrapped
 return deco
@app.route("/login",methods=["GET","POST"])
def login():
 if request.method=="GET":
  if session.get("user"): return redirect(url_for("home"))
  return render_template("login.html")
 p=request.get_json(silent=True) or request.form
 username=(p.get("username") or "").strip().lower(); password=p.get("password") or ""
 user=DEMO_USERS.get(username)
 if not user or not check_password_hash(user["password"],password):
  if request.is_json: return jsonify(error="Invalid username or password"),401
  return render_template("login.html",error="Invalid username or password"),401
 session.clear(); session["user"]={k:v for k,v in user.items() if k!="password"}; session["user"]["username"]=username
 if request.is_json: return jsonify(success=True,role=user["role"],redirect="/")
 return redirect(url_for("home"))
@app.route("/logout",methods=["GET","POST"])
def logout():
 session.clear()
 if request.is_json: return jsonify(success=True,redirect="/login")
 return redirect(url_for("login"))
@app.get("/api/session")
def session_info(): return jsonify(user=session.get("user"))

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
def home():
 if not session.get("user"): return redirect(url_for("login"))
 return render_template("index.html")
@app.get("/api/health")
def health():
 try: compile_engine(); return jsonify(ok=True,engine="C++17 ready",demo=True)
 except Exception as e: return jsonify(ok=False,error=str(e)),500
@app.get("/api/data")
@login_required
def data():
 user=session["user"]; role=user["role"]
 donations=DATA["donations"]; organizations=DATA["organizations"]; allocations=DATA["allocations"]
 if role=="donor":
  donations=[d for d in donations if d["donor"]==user.get("donor")]; organizations=[]; allocations=[]
 elif role=="organization":
  organizations=[o for o in organizations if o["id"]==user.get("organization_id")]
  allocations=[x for x in allocations if x["organization"]==user["name"]]
  donations=[d for d in donations if active(d)]
 ordered=sorted([d for d in donations if active(d)],key=lambda x:dt(x["expiry"]))
 return jsonify(donations=donations,organizations=organizations,allocations=allocations,categories=CATS,available_count=len(ordered),demo=True,user=user)
@app.get("/api/matches/<did>")
@roles_required("admin","organization")
def get_matches(did):
 d=next((x for x in DATA["donations"] if x["id"]==did),None)
 if not d: return jsonify(error="Donation not found"),404
 if not active(d): return jsonify(error="Expired, pickup deadline passed, or already allocated."),400
 try:
  matches=ranked_matches(d)
  if session["user"]["role"]=="organization": matches=[m for m in matches if m["organization"]["id"]==session["user"].get("organization_id")]
  return jsonify(donation=d,matches=matches,engine="C++17")
 except Exception as e: return jsonify(error=str(e)),500

@app.post("/api/donations")
@roles_required("donor","admin")
def create_donation():
 p=request.get_json(silent=True) or {}
 item=(p.get("item") or "").strip()
 category=(p.get("category") or "").strip()
 unit=(p.get("unit") or "").strip()
 location=(p.get("location") or "").strip()
 try:
  quantity=int(p.get("quantity"))
  expiry=dt(p.get("expiry"))
  pickup_by=dt(p.get("pickup_by"))
 except (TypeError,ValueError):
  return jsonify(error="Please enter a valid quantity and both deadlines."),400
 now=datetime.now(timezone.utc)
 if not item or len(item)>80 or category not in CATS or not unit or len(unit)>20 or location not in {x for edge in EDGES for x in edge[:2]}:
  return jsonify(error="Please complete all fields using a valid category and Lahore demo location."),400
 if quantity<=0 or quantity>10000:
  return jsonify(error="Quantity must be between 1 and 10000."),400
 if expiry<=now or pickup_by<=now or pickup_by>expiry:
  return jsonify(error="Both deadlines must be in the future, and pickup deadline cannot be later than expiry."),400
 donor=session["user"].get("donor") or "Demo Admin Added"
 with LOCK:
  nums=[int(x["id"].split("-")[1]) for x in DATA["donations"] if x["id"].startswith("FD-") and x["id"].split("-")[1].isdigit()]
  did=f"FD-{max(nums+[100])+1}"
  record={"id":did,"donor":donor,"item":item,"category":category,"quantity":quantity,"unit":unit,"location":location,"expiry":expiry.isoformat(),"pickup_by":pickup_by.isoformat(),"status":"Available"}
  DATA["donations"].append(record)
 return jsonify(success=True,donation=record),201

@app.post("/api/allocate")
@roles_required("admin","organization")
def allocate():
 p=request.get_json(silent=True) or {}
 did=p.get("donation_id"); oid=p.get("organization_id")
 try: quantity=int(p.get("quantity"))
 except (TypeError,ValueError): return jsonify(error="Please enter a valid allocation quantity."),400
 d=next((x for x in DATA["donations"] if x["id"]==did),None)
 o=next((x for x in DATA["organizations"] if x["id"]==oid),None)
 if not d or not o: return jsonify(error="Invalid demo record"),400
 if session["user"]["role"]=="organization" and o["id"]!=session["user"].get("organization_id"):
  return jsonify(error="Organizations can only allocate to their own account"),403
 if not active(d): return jsonify(error="Donation is no longer available"),400
 matches=ranked_matches(d)
 if not any(x["organization"]["id"]==o["id"] for x in matches):
  return jsonify(error="Organization is not eligible in C++ matching results"),400
 with LOCK:
  remaining_capacity=o["capacity"]-o["occupied"]
  if quantity<=0: return jsonify(error="Allocation quantity must be at least 1."),400
  if quantity>d["quantity"]: return jsonify(error=f"Only {d['quantity']} {d['unit']} remain in this donation."),400
  if quantity>remaining_capacity: return jsonify(error=f"Organization capacity allows only {remaining_capacity} more units."),400
  if not active(d): return jsonify(error="Donation is no longer available"),400
  d["quantity"]-=quantity
  if d["quantity"]==0: d["status"]="Allocated"
  o["occupied"]+=quantity
  rec={"id":f"AL-{1001+len(DATA['allocations'])}","donation_id":d["id"],"item":d["item"],"organization":o["name"],"quantity":quantity,"unit":d["unit"],"allocated_at":datetime.now(timezone.utc).isoformat(),"status":"Allocated"}
  DATA["allocations"].append(rec)
  return jsonify(success=True,allocation=rec,remaining_quantity=d["quantity"],donation_status=d["status"])

@app.post("/api/reset")
@roles_required("admin")
def reset():
 global DATA; DATA=seed(); return jsonify(success=True,message="Demo records reset")
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
