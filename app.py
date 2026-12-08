from flask import Flask, jsonify, render_template, request, session, redirect, url_for
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess, threading, os, uuid
from supabase_store import configured as supabase_configured, list_allocations as supabase_list_allocations, save_allocation as supabase_save_allocation, clear_allocations as supabase_clear_allocations
from functools import wraps
from werkzeug.security import check_password_hash, generate_password_hash
app=Flask(__name__); app.secret_key=os.environ.get("SECRET_KEY", "foodloop-academic-demo-change-before-production"); ROOT=Path(__file__).resolve().parent; SRC=ROOT/"cpp/foodloop_engine.cpp"; BIN=ROOT/"foodloop_engine"; LOCK=threading.Lock()
CATS=["Bakery","Dairy","Fruits","Vegetables","Meals","Packaged Food","Grains & Rice","Beverages","Snacks","Frozen Food","Canned & Preserved","Protein & Meat"]
EDGES=[("Gulberg","Garden Town",5),("Gulberg","DHA",8),("Gulberg","Model Town",7),("Garden Town","Faisal Town",4),("Garden Town","Model Town",5),("Faisal Town","Johar Town",6),("Model Town","Johar Town",7),("Johar Town","Wapda Town",5),("Johar Town","Iqbal Town",6),("Iqbal Town","Wapda Town",4),("DHA","Model Town",9),("DHA","Faisal Town",10)]
def future(h): return (datetime.now(timezone.utc)+timedelta(hours=h)).isoformat()
def seed():
 # 120 fictional demo listings: 10 items in each of the 12 categories.
 donors=["Demo Sunrise Bakery","Demo Green Basket","Demo City Kitchen","Demo Dairy Corner","Demo Veg Mart","Demo Snack House","Demo Fresh Mart","Demo Daily Bakes","Demo Family Restaurant","Demo Lahore Bakers","Demo Green Harvest","Demo Meal Share","Demo Sweet Oven","Demo Farm Fresh","Demo Healthy Kitchen","Demo Food Point","Demo Fresh Choice","Demo Urban Bakery","Demo Dairy Delight","Demo Veggie World","Demo Community Meals","Demo Harvest Hub","Demo Bakers Street","Demo Nourish Foods","Demo Sunrise Cafe","Demo Organic Basket","Demo Tasty Corner","Demo Fresh Express","Demo Good Food Store","Demo Hope Foods"]
 places=["Gulberg","Garden Town","DHA","Model Town","Faisal Town","Johar Town","Iqbal Town","Wapda Town"]
 examples={
 "Bakery":[("Fresh Bread Loaves","loaves"),("Whole Wheat Bread","loaves"),("Burger Buns","packs"),("Croissants","pieces"),("Dinner Rolls","packs"),("Plain Muffins","pieces"),("Milk Bread","loaves"),("Pita Bread","packs"),("Rusk Packs","packs"),("Fresh Bagels","pieces")],
 "Dairy":[("Milk Packs","litres"),("Yogurt Packs","packs"),("Cheese Blocks","kg"),("Butter Packs","packs"),("Cream Cups","cups"),("Lassi Bottles","bottles"),("Paneer Packs","kg"),("Curd Containers","containers"),("Flavoured Milk","bottles"),("Buttermilk Packs","litres")],
 "Fruits":[("Seasonal Apples","kg"),("Fresh Bananas","dozens"),("Oranges","kg"),("Mangoes","kg"),("Guavas","kg"),("Pomegranates","kg"),("Grapes","kg"),("Watermelons","pieces"),("Pears","kg"),("Papayas","pieces")],
 "Vegetables":[("Mixed Vegetables","kg"),("Potatoes","kg"),("Fresh Tomatoes","kg"),("Onions","kg"),("Spinach Bundles","bundles"),("Carrots","kg"),("Cucumbers","kg"),("Cauliflower","pieces"),("Peas","kg"),("Bell Peppers","kg")],
 "Meals":[("Cooked Rice Meals","portions"),("Vegetable Biryani","portions"),("Chicken Rice Boxes","boxes"),("Daal Chawal","portions"),("Pasta Meals","boxes"),("Vegetable Curry","portions"),("Lunch Meal Boxes","boxes"),("Chickpea Curry","portions"),("Fresh Roti Packs","packs"),("Dinner Meal Boxes","boxes")],
 "Packaged Food":[("Packaged Snack Boxes","boxes"),("Cereal Packs","packs"),("Biscuit Packs","packs"),("Pasta Packets","packs"),("Breakfast Bars","bars"),("Cracker Boxes","boxes"),("Oatmeal Packs","packs"),("Peanut Butter Jars","jars"),("Jam Jars","jars"),("Tea Biscuit Packs","packs")],
 "Grains & Rice":[("Basmati Rice Bags","kg"),("Wheat Flour Bags","kg"),("Lentil Packs","kg"),("Chickpeas","kg"),("White Rice Packs","kg"),("Oats Bags","kg"),("Barley Packs","kg"),("Cornmeal Bags","kg"),("Red Beans","kg"),("Brown Rice Packs","kg")],
 "Beverages":[("Bottled Water","bottles"),("Orange Juice","litres"),("Apple Juice","litres"),("Mango Drink","bottles"),("Lemonade Bottles","bottles"),("Milkshake Bottles","bottles"),("Iced Tea","bottles"),("Coconut Water","bottles"),("Fruit Smoothies","bottles"),("Rooh Afza Drink","litres")],
 "Snacks":[("Samosa Packs","packs"),("Vegetable Rolls","packs"),("Potato Cutlets","pieces"),("Sandwich Packs","packs"),("Roasted Chickpeas","packs"),("Popcorn Bags","bags"),("Namkeen Packs","packs"),("Mini Pizzas","pieces"),("Pakora Boxes","boxes"),("Granola Snack Packs","packs")],
 "Frozen Food":[("Frozen Peas","kg"),("Frozen Corn","kg"),("Frozen Parathas","packs"),("Frozen Kebabs","packs"),("Frozen Mixed Vegetables","kg"),("Frozen Nuggets","packs"),("Frozen Fries","kg"),("Frozen Fish Fillets","packs"),("Frozen Chicken Portions","packs"),("Frozen Fruit Packs","packs")],
 "Canned & Preserved":[("Canned Beans","cans"),("Canned Corn","cans"),("Peach Slices","cans"),("Pineapple Slices","cans"),("Tomato Puree","jars"),("Pickle Jars","jars"),("Chickpea Cans","cans"),("Canned Peas","cans"),("Fruit Jam Jars","jars"),("Preserved Olives","jars")],
 "Protein & Meat":[("Chicken Portions","kg"),("Egg Trays","trays"),("Beef Mince Packs","kg"),("Fish Portions","kg"),("Lentil Protein Packs","kg"),("Boiled Egg Packs","packs"),("Chicken Breast Packs","kg"),("Mutton Portions","kg"),("Tofu Packs","kg"),("Bean Protein Packs","kg")]
 }
 donations=[]; idx=101
 for cat,items in examples.items():
  for j,(item,unit) in enumerate(items):
   h=24+((idx*7)%168)
   donations.append({"id":f"FD-{idx}","donor":donors[(idx-101)%len(donors)],"item":item,"category":cat,"quantity":10+(idx%31),"unit":unit,"location":places[idx%len(places)],"expiry":future(h),"pickup_by":future(max(1,h-1)),"status":"Available"})
   idx+=1
 organizations=[
 {"id":"ORG-01","name":"Demo Hope Shelter","type":"Shelter","location":"Garden Town","capacity":70,"occupied":25},
 {"id":"ORG-02","name":"Demo Community Kitchen","type":"Community Kitchen","location":"Johar Town","capacity":60,"occupied":15},
 {"id":"ORG-03","name":"Demo Food Bank","type":"Food Bank","location":"Model Town","capacity":100,"occupied":58},
 {"id":"ORG-04","name":"Demo Care Centre","type":"NGO","location":"DHA","capacity":50,"occupied":10},
 {"id":"ORG-05","name":"Demo Family Support","type":"Charity","location":"Wapda Town","capacity":45,"occupied":20},
 {"id":"ORG-06","name":"Demo Rahma Welfare Centre","type":"Welfare Centre","location":"Gulberg","capacity":55,"occupied":12},
 {"id":"ORG-07","name":"Demo Al-Khidmat Community Hub","type":"Community Hub","location":"Model Town","capacity":65,"occupied":18},
 {"id":"ORG-08","name":"Demo Edhi Support Kitchen","type":"Support Kitchen","location":"DHA","capacity":80,"occupied":24},
 {"id":"ORG-09","name":"Demo Helping Hands Shelter","type":"Shelter","location":"Garden Town","capacity":50,"occupied":9},
 {"id":"ORG-10","name":"Demo Noor Food Centre","type":"Food Centre","location":"Faisal Town","capacity":45,"occupied":14},
 ]
 for o in organizations:
  o["categories"]=CATS.copy(); o["pickup"]=True; o["preferences"]=CATS[:3]
 return {"donations":donations,"organizations":organizations,"allocations":[]}

DATA=seed()
_APPLIED_ALLOCATION_IDS=set()

def sync_persisted_allocations():
 # Rebuild allocation effects on this serverless instance from the durable audit log.
 if not supabase_configured():
  return
 rows=supabase_list_allocations("admin",{})
 for rec in rows:
  aid=rec.get("id")
  if not aid or aid in _APPLIED_ALLOCATION_IDS:
   continue
  donation=next((x for x in DATA["donations"] if x["id"]==rec.get("donation_id")),None)
  organization=next((x for x in DATA["organizations"] if x["name"]==rec.get("organization")),None)
  qty=int(float(rec.get("quantity") or 0))
  if donation and organization and qty>0:
   donation["quantity"]=max(0,donation["quantity"]-qty)
   if donation["quantity"]==0:
    donation["status"]="Allocated"
   organization["occupied"]=min(organization["capacity"],organization["occupied"]+qty)
  _APPLIED_ALLOCATION_IDS.add(aid)

# Predefined academic demo accounts: 3 admins, 10 organizations, 30 donors.
# Passwords are intentionally demo-only; see DEMO_ACCOUNT_CREDENTIALS.csv.
_ACCOUNT_ROWS = [
    ("admin01", "Admin@2026-01", "admin", "FoodLoop Main Admin", None),
    ("admin02", "Admin@2026-02", "admin", "FoodLoop Operations Admin", None),
    ("admin03", "Admin@2026-03", "admin", "FoodLoop Reports Admin", None),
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
    if _role == "admin":
        _account["admin_level"] = {"admin01":"owner","admin02":"manager","admin03":"reports"}[_username]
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
 try: compile_engine(); return jsonify(ok=True,engine="C++17 ready",supabase_configured=supabase_configured(),demo=True)
 except Exception as e: return jsonify(ok=False,error=str(e)),500
@app.get("/api/data")
@login_required
def data():
 user=session["user"]; role=user["role"]
 donations=DATA["donations"]; organizations=DATA["organizations"]; allocations=DATA["allocations"]
 try:
  if supabase_configured():
   sync_persisted_allocations()
   allocations=supabase_list_allocations(role,user)
 except Exception as e:
  app.logger.exception("Could not load Supabase allocation history")
  return jsonify(error="Allocation history is temporarily unavailable. "+str(e)),503
 if role=="donor":
  donations=[d for d in donations if d["donor"]==user.get("donor")]; organizations=[]
  if not supabase_configured(): allocations=[x for x in allocations if x.get("donor")==user.get("donor")]
 elif role=="organization":
  organizations=[o for o in organizations if o["id"]==user.get("organization_id")]
  if not supabase_configured(): allocations=[x for x in allocations if x["organization"]==user["name"]]
  donations=[d for d in donations if active(d)]
 ordered=sorted([d for d in donations if active(d)],key=lambda x:dt(x["expiry"]))
 donor_directory=sorted({d["donor"] for d in DATA["donations"]})
 if role=="donor": donor_directory=[user.get("donor")]
 return jsonify(donations=donations,organizations=organizations,allocations=allocations,categories=CATS,donors=donor_directory,available_count=len(ordered),demo=True,user=user)
@app.get("/api/matches/<did>")
@roles_required("admin","organization")
def get_matches(did):
 if session["user"]["role"]=="admin" and session["user"].get("admin_level")=="reports":
  return jsonify(error="This admin account has view-only report access."),403
 d=next((x for x in DATA["donations"] if x["id"]==did),None)
 if not d: return jsonify(error="Donation not found"),404
 if not active(d): return jsonify(error="Expired, pickup deadline passed, or already allocated."),400
 try:
  matches=ranked_matches(d)
  if session["user"]["role"]=="organization":
   matches=[m for m in matches if m["organization"]["id"]==session["user"].get("organization_id")]
  return jsonify(donation=d,matches=matches,engine="C++17")
 except Exception as e: return jsonify(error=str(e)),500

@app.post("/api/donations")
@roles_required("donor","admin")
def create_donation():
 if session["user"]["role"]=="admin" and session["user"].get("admin_level") not in ("owner","manager"):
  return jsonify(error="This admin account cannot manage food listings."),403
 p=request.get_json(silent=True) or {}
 item=(p.get("item") or "").strip(); category=(p.get("category") or "").strip()
 unit=(p.get("unit") or "").strip(); location=(p.get("location") or "").strip()
 try:
  quantity=int(p.get("quantity")); expiry=dt(p.get("expiry")); pickup_by=dt(p.get("pickup_by"))
 except (TypeError,ValueError):
  return jsonify(error="Please enter a valid quantity and both deadlines."),400
 now=datetime.now(timezone.utc)
 if not item or len(item)>80 or category not in CATS or not unit or len(unit)>20 or location not in {x for edge in EDGES for x in edge[:2]}:
  return jsonify(error="Please complete all fields using a valid category and Lahore demo location."),400
 if quantity<=0 or quantity>10000: return jsonify(error="Quantity must be between 1 and 10000."),400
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
 if session["user"]["role"]=="admin" and session["user"].get("admin_level")=="reports":
  return jsonify(error="This admin account has view-only report access."),403
 if not supabase_configured():
  return jsonify(error="Allocation paused: Supabase is not configured in this deployment. Check SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in Vercel Production environment variables, then redeploy."),503
 p=request.get_json(silent=True) or {}; did=p.get("donation_id"); oid=p.get("organization_id")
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
  rec={"id":"AL-"+uuid.uuid4().hex[:10].upper(),"donation_id":d["id"],"item":d["item"],"donor":d.get("donor",""),"organization":o["name"],"quantity":quantity,"unit":d["unit"],"allocated_at":datetime.now(timezone.utc).isoformat(),"status":"Allocated"}
  # Persist the audit record before confirming the allocation to the client.
  # The service-role key is used only on the server, never in browser code.
  if supabase_configured():
   try:
    supabase_save_allocation(rec)
   except Exception as e:
    app.logger.exception("Supabase allocation write failed")
    return jsonify(error="Allocation was not completed because history could not be saved. "+str(e)),503
  d["quantity"]-=quantity
  if d["quantity"]==0: d["status"]="Allocated"
  o["occupied"]+=quantity
  DATA["allocations"].append(rec)
  _APPLIED_ALLOCATION_IDS.add(rec["id"])
  return jsonify(success=True,allocation=rec,remaining_quantity=d["quantity"],donation_status=d["status"])

@app.post("/api/reset")
@roles_required("admin")
def reset():
 if session["user"].get("admin_level")!="owner":
  return jsonify(error="Only the main admin can reset demo data."),403
 global DATA
 if supabase_configured():
  try:
   supabase_clear_allocations()
  except Exception as e:
   app.logger.exception("Could not clear Supabase demo allocation history")
   return jsonify(error="Demo reset was not completed because allocation history could not be cleared. "+str(e)),503
 DATA=seed()
 _APPLIED_ALLOCATION_IDS.clear()
 return jsonify(success=True,message="Demo records reset")
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
