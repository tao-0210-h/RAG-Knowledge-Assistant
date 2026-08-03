import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')

db = sqlite3.connect(r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db')
db.row_factory = sqlite3.Row

print("=== query_logs ===")
cursor = db.execute('SELECT id, question, substr(answer,1,60) as answer_preview FROM query_logs ORDER BY id DESC LIMIT 5')
for row in cursor:
    q = row["question"]
    a = row["answer_preview"]
    print(f"ID={row['id']}")
    print(f"  Q raw bytes: {q.encode('utf-8') if q else 'None'}")
    print(f"  Q text: {q}")
    print(f"  A text: {a}")
    print()

print("=== documents ===")
cursor = db.execute('SELECT id, filename, status FROM documents')
for row in cursor:
    print(f"ID={row['id']} | file={row['filename']} | status={row['status']}")

print()
print("=== users ===")
cursor = db.execute('SELECT id, username, display_name, department FROM users')
for row in cursor:
    print(f"ID={row['id']} | user={row['username']} | name={row['display_name']} | dept={row['department']}")

print()
print("=== feedback ===")
cursor = db.execute('SELECT id, query_log_id, is_helpful FROM feedback ORDER BY id DESC LIMIT 5')
for row in cursor:
    print(f"ID={row['id']} | query_id={row['query_log_id']} | helpful={row['is_helpful']}")

db.close()
