import requests, time
from PIL import Image
from io import BytesIO
import os
BASE='http://127.0.0.1:5000'
# Ensure test user exists / get token
r = requests.post(BASE+'/api/register', json={'username':'testuser2','email':'test2@example.com','password':'testpass'})
if r.status_code!=200:
    r = requests.post(BASE+'/api/login', json={'username':'testuser2','password':'testpass'})
if r.status_code!=200:
    print('Auth failed', r.status_code, r.text)
    exit(1)
token = r.json().get('token')
headers = {'Authorization': f'Bearer {token}'}
# create a simple test image (blank) and save
img = Image.new('RGB', (400,800), color=(255,255,255))
img_path = 'temp_test_person.jpg'
img.save(img_path)
# post file
files = {'image': open(img_path,'rb')}
start = time.time()
resp = requests.post(BASE+'/api/body_type', files=files, headers=headers, timeout=20)
print('elapsed', time.time()-start)
print('status', resp.status_code)
try:
    print(resp.json())
except Exception:
    print(resp.text)
os.remove(img_path)
