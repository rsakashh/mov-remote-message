import json, os, sys, time, urllib.request
from google.oauth2 import service_account
import google.auth.transport.requests

raw = os.environ.get('FCM_SERVICE_ACCOUNT', '').strip()
if not raw:
    sys.exit('FCM_SERVICE_ACCOUNT secret is missing')
info = json.loads(raw)
creds = service_account.Credentials.from_service_account_info(info, scopes=['https://www.googleapis.com/auth/firebase.messaging'])
creds.refresh(google.auth.transport.requests.Request())
url = 'https://fcm.googleapis.com/v1/projects/%s/messages:send' % info['project_id']

def send(topic):
    body = {'message': {
        'topic': topic,
        'data': {'k': 'rc', 't': str(int(time.time()))},
        # data-only + high priority: the app wakes up, downloads the files, shows nothing
        'android': {'priority': 'HIGH', 'ttl': '3600s', 'collapse_key': 'rc'},
    }}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST', headers={'Authorization': 'Bearer ' + creds.token, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(topic, r.status, r.read().decode()[:200])

did = False
if os.environ.get('SEND_LIVE') == '1':
    send('rc-live'); did = True
if os.environ.get('SEND_TEST') == '1':
    send('rc-test'); did = True
if not did:
    print('nothing to send')
