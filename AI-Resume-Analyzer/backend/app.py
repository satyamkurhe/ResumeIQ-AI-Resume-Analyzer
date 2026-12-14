import os,re,io,secrets
from engine import feedback,score_resume
from functools import wraps
import jwt
from werkzeug.security import generate_password_hash,check_password_hash
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from datetime import datetime,timezone
from flask import Flask,request,jsonify,render_template
from pymongo import MongoClient
from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
app=Flask(__name__); app.config['MAX_CONTENT_LENGTH']=5*1024*1024
@app.get('/')
def index(): return render_template('index.html')

@app.errorhandler(413)
def too_large(error): return jsonify(error='Upload exceeds 5 MB limit'),413
db=MongoClient(os.getenv('MONGO_URI','mongodb://localhost:27017'),serverSelectionTimeoutMS=3000).resume_analyzer
SECRET=os.getenv('JWT_SECRET')
if not SECRET or SECRET=='replace-with-a-long-random-secret': SECRET=secrets.token_hex(32)
from datetime import timedelta

def protected(admin=False):
 def decorator(fn):
  @wraps(fn)
  def wrapper(*args,**kwargs):
   try:
    token=request.headers.get('Authorization','').split('Bearer ',1)[1]
    claims=jwt.decode(token,SECRET,algorithms=['HS256'])
    user=db.users.find_one({'_id':ObjectId(claims['sub'])})
   except (jwt.InvalidTokenError,IndexError,ValueError): return jsonify(error='Please sign in'),401
   except Exception: return jsonify(error='Authentication unavailable'),503
   if not user: return jsonify(error='Please sign in'),401
   if admin and user['role']!='admin': return jsonify(error='Forbidden'),403
   return fn(user,*args,**kwargs)
  return wrapper
 return decorator

@app.post('/api/register')
def register():
 data=request.get_json(silent=True) or {}; email=str(data.get('email','')).strip().lower(); password=str(data.get('password','')); name=str(data.get('name','')).strip()
 if not name or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or not 8<=len(password)<=128: return jsonify(error='Enter name, valid email and password (8–128 characters)'),400
 try:
  db.users.create_index('email',unique=True)
  db.users.insert_one(dict(name=name,email=email,password=generate_password_hash(password),role='user'))
 except DuplicateKeyError: return jsonify(error='Email already registered'),409
 except Exception: return jsonify(error='Database unavailable'),503
 return jsonify(message='Account created'),201

@app.post('/api/login')
def login():
 data=request.get_json(silent=True) or {}
 try: user=db.users.find_one({'email':str(data.get('email','')).strip().lower()})
 except Exception: return jsonify(error='Database unavailable'),503
 if not user or not check_password_hash(user['password'],str(data.get('password',''))): return jsonify(error='Invalid credentials'),401
 token=jwt.encode({'sub':str(user['_id']),'exp':datetime.now(timezone.utc)+timedelta(hours=8)},SECRET,algorithm='HS256')
 return jsonify(token=token,name=user['name'],role=user['role'])

@app.get('/api/admin/users')
@protected(admin=True)
def users(user):
 return jsonify([dict(id=str(x['_id']),name=x['name'],email=x['email'],role=x['role'],analyses=db.analyses.count_documents({'user_id':str(x['_id'])})) for x in db.users.find()])

@app.delete('/api/admin/users/<uid>')
@protected(admin=True)
def delete_user(user,uid):
 if not ObjectId.is_valid(uid): return jsonify(error='Invalid user'),400
 target=db.users.find_one({'_id':ObjectId(uid),'role':'user'})
 if not target: return jsonify(error='User not found'),404
 db.users.delete_one({'_id':target['_id']}); db.analyses.delete_many({'user_id':uid})
 return jsonify(message='User removed')

STOP=set('the and for with from that this will have are you your our job role work years experience required preferred skills ability strong excellent using use can has into of to in a an is be as on or by at'.split())
def tokens(s): return set(re.findall(r'[a-z][a-z0-9+#.\-]*',s.lower()))-STOP
@app.post('/api/analyze')
@protected()
def analyze(user):
 f=request.files.get('resume'); jd=request.form.get('job','').strip()
 if not f or not jd: return jsonify(error='Resume and job description are required'),400
 try:
  ext=f.filename.rsplit('.',1)[-1].lower(); data=io.BytesIO(f.read())
  if ext=='pdf': resume=' '.join(p.extract_text() or '' for p in PdfReader(data).pages)
  elif ext=='docx': resume=' '.join(p.text for p in Document(data).paragraphs)
  elif ext=='txt': resume=data.read().decode('utf-8')
  else: return jsonify(error='Use PDF, DOCX or TXT'),400
 except Exception: return jsonify(error='Unable to read resume'),400
 if not resume.strip(): return jsonify(error='No readable text found; scanned PDFs are not supported'),400
 target=tokens(jd); actual=tokens(resume)
 if not target: return jsonify(error='Enter a more detailed job description'),400
 matched=sorted(target & actual); missing=sorted(target-actual)
 result=dict(filename=f.filename,score=round(100*len(matched)/len(target)),matched=matched,missing=missing,suggestions=['Add relevant missing keywords only if you genuinely have those skills.','Use measurable achievements and clear section headings.','Tailor your resume to the job description.'],created=datetime.now(timezone.utc).isoformat())
 result["score"],result["breakdown"],result["sections"]=score_resume(resume,matched,target)
 result["ai_feedback"],result["ai_status"]=feedback(resume,jd,request.form.get("provider","off"))
 try: db.analyses.insert_one(dict(result,user_id=str(user['_id'])))
 except Exception: return jsonify(error='MongoDB unavailable. Start MongoDB and retry.'),503
 return jsonify(result)
@app.get('/api/history')
@protected()
def history(user):
 try: return jsonify(list(db.analyses.find({'user_id':str(user['_id'])}, {'_id':0,'user_id':0}).sort('created',-1).limit(30)))
 except Exception: return jsonify(error='MongoDB unavailable'),503
@app.post('/api/report')
@protected()
def report(user):
 from flask import send_file
 from pdf_report import make_pdf
 data=request.get_json(silent=True) or {}
 x=db.analyses.find_one({'user_id':str(user['_id']),'created':str(data.get('created','')),'filename':str(data.get('filename',''))})
 if not x: return jsonify(error='Report not found'),404
 return send_file(make_pdf(x),mimetype='application/pdf',as_attachment=True,download_name='ResumeIQ-report.pdf')
if __name__=='__main__': app.run(port=5000)
