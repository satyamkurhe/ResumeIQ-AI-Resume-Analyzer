from app import db
from werkzeug.security import generate_password_hash
from getpass import getpass
email=input('Admin email: ').strip().lower(); password=getpass('Password (8+ characters): ')
if len(password)<8 or '@' not in email: raise SystemExit('Invalid credentials')
db.users.create_index('email',unique=True)
if db.users.find_one({'email':email}): raise SystemExit('Account already exists')
db.users.insert_one({'email':email,'name':'Administrator','password':generate_password_hash(password),'role':'admin'})
print('Admin created')
