import urllib.request, json; req = urllib.request.Request('http://127.0.0.1:8000/api/v1/auth/verify-otp', data=json.dumps({'mobileNumber': '6378300246', 'otp': '000000'}).encode('utf-8'), headers={'Content-Type': 'application/json'});
try:
    res = urllib.request.urlopen(req)
    print(res.read().decode())
except urllib.error.HTTPError as e:
    print('HTTP', e.code)
    print(e.read().decode())

