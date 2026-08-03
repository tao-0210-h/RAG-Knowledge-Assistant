import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'
db = sqlite3.connect(DB_PATH)

print("=== 当前所有用户 ===")
cursor = db.execute("SELECT id, username, display_name, department FROM users ORDER BY id")
for row in cursor:
    print(f"  ID={row[0]} | {row[1]} | {row[2]} | {row[3]}")

print("\n=== 检查 user 账户是否存在 ===")
user = db.execute("SELECT id, username FROM users WHERE username='user'").fetchone()
if user:
    print(f"  存在: ID={user[0]}")
else:
    print("  不存在 (已被删除)")

db.close()
