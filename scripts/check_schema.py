import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db = sqlite3.connect(r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db')

# 查看所有表
cursor = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [row[0] for row in cursor.fetchall()]
print("数据库表:", tables)

# 查看每个表的结构
for table in tables:
    print(f"\n=== {table} ===")
    cursor = db.execute(f"PRAGMA table_info({table})")
    for col in cursor.fetchall():
        print(f"  {col[1]} ({col[2]})")

db.close()
