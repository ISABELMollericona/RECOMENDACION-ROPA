import requests, time
BASE='http://127.0.0.1:5000'
print('Registering test user...')
r = requests.post(BASE+'/api/register', json={'username':'testuser','email':'test@example.com','password':'testpass'})
print('status', r.status_code, r.text)
if r.status_code==200:
    token = r.json().get('token')
    print('token received')
else:
    # try login if user exists
    print('trying login...')
    r2 = requests.post(BASE+'/api/login', json={'username':'testuser','password':'testpass'})
    print('login', r2.status_code, r2.text)
    if r2.status_code==200:
        token = r2.json().get('token')
    else:
        token = None

if not token:
    print('No token; aborting')
    exit(1)

headers = {'Authorization': f'Bearer {token}', 'Content-Type':'application/json'}
body = {'lat': 0, 'lon': 0, 'photos': []}
print('Calling /api/outfit/hoy ...')
start = time.time()
r = requests.post(BASE+'/api/outfit/hoy', json=body, headers=headers, timeout=20)
print('elapsed', time.time()-start)
print('status', r.status_code)
try:
    print(r.json())
except Exception:
    print(r.text)
