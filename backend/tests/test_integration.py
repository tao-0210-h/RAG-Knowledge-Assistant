import requests
import json

BASE = 'http://localhost:5001/admin'

print('=== 1. Login ===')
resp = requests.post(f'{BASE}/login', json={'username': 'admin', 'password': 'admin123'})
print(f'Status: {resp.status_code}')
data = resp.json()
token = data.get('token', '')
print(f'Token: {token}')
headers = {'Authorization': f'Bearer {token}'}

print('\n=== 2. List Documents ===')
resp = requests.get(f'{BASE}/documents', headers=headers)
print(f'Status: {resp.status_code}')
data = resp.json()
print(f'Response: {json.dumps(data, indent=2, ensure_ascii=False)}')

print('\n=== 3. Upload Document ===')
test_content = b'Hello World\nThis is a test document for NovaTech knowledge base.\nIt contains important information for new employees.'
files = {'file': ('test_doc.txt', test_content, 'text/plain')}
resp = requests.post(f'{BASE}/documents/upload', headers=headers, files=files)
print(f'Status: {resp.status_code}')
data = resp.json()
print(f'Response: {json.dumps(data, indent=2, ensure_ascii=False)}')

print('\n=== 4. List Documents After Upload ===')
resp = requests.get(f'{BASE}/documents', headers=headers)
data = resp.json()
items = data.get('data', {}).get('items', [])
print(f'Total: {data.get("data", {}).get("total", 0)}')
for item in items:
    print(f'  ID={item["id"]}, name={item["original_name"]}, status={item["status"]}, chunks={item["chunk_count"]}')

if items:
    doc_id = items[0]['id']
    print(f'\n=== 5. Get Document {doc_id} ===')
    resp = requests.get(f'{BASE}/documents/{doc_id}', headers=headers)
    data = resp.json()
    print(f'Status: {resp.status_code}')
    print(f'Response: {json.dumps(data, indent=2, ensure_ascii=False)}')

    print(f'\n=== 6. Reindex Document {doc_id} ===')
    resp = requests.post(f'{BASE}/documents/{doc_id}/reindex', headers=headers)
    data = resp.json()
    print(f'Status: {resp.status_code}')
    print(f'Response: {json.dumps(data, indent=2, ensure_ascii=False)}')

    print(f'\n=== 7. Delete Document {doc_id} ===')
    resp = requests.delete(f'{BASE}/documents/{doc_id}', headers=headers)
    data = resp.json()
    print(f'Status: {resp.status_code}')
    print(f'Response: {json.dumps(data, indent=2, ensure_ascii=False)}')

    print('\n=== 8. Verify Deletion ===')
    resp = requests.get(f'{BASE}/documents', headers=headers)
    data = resp.json()
    print(f'Total after delete: {data.get("data", {}).get("total", 0)}')

print('\n=== All integration tests completed! ===')