import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'
db = sqlite3.connect(DB_PATH)

db.execute("UPDATE query_feedback SET rating='up' WHERE rating='helpful'")
db.execute("UPDATE query_feedback SET rating='down' WHERE rating='unhelpful'")

print("Rating 值已更新为 up/down")

# 验证
cursor = db.execute("SELECT id, rating, comment FROM query_feedback")
for row in cursor:
    print(f"  ID={row[0]} | rating={row[1]} | {row[2]}")

# 同时检查 admin dashboard 需要的其他字段
print("\n=== 检查文档表 ===")
cursor = db.execute("SELECT id, filename, upload_time, status FROM documents")
for row in cursor:
    print(f"  ID={row[0]} | {row[1]} | {row[2]} | {row[3]}")

# 检查 users 表的总用户数
count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
print(f"\n用户总数: {count}")

db.commit()
db.close()
