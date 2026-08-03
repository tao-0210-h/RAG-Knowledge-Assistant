import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'
db = sqlite3.connect(DB_PATH)

# 查看当前 query_log IDs
print("=== query_logs IDs ===")
cursor = db.execute("SELECT id, question FROM query_logs ORDER BY id")
for row in cursor:
    print(f"  ID={row[0]}: {row[1][:30]}")

# 查看当前 favorites
print("\n=== favorites ===")
cursor = db.execute("SELECT id, user_id, query_log_id FROM query_favorites ORDER BY id")
for row in cursor:
    print(f"  fav_id={row[0]}, user_id={row[1]}, query_log_id={row[2]}")

# 修复：确保 query_favorites 引用的 query_log_id 存在
print("\n=== 修复收藏数据 ===")
db.execute("DELETE FROM query_favorites")

# 获取有效的 query_log IDs
valid_ids = [row[0] for row in db.execute("SELECT id FROM query_logs ORDER BY id").fetchall()]
print(f"有效 query_log IDs: {valid_ids}")

if len(valid_ids) >= 6:
    # 用户1 (demo) 收藏 3 条
    db.execute("INSERT INTO query_favorites (query_log_id, user_id, create_time) VALUES (?, ?, ?)", (valid_ids[0], 1, "2026-07-28 14:25:00"))
    db.execute("INSERT INTO query_favorites (query_log_id, user_id, create_time) VALUES (?, ?, ?)", (valid_ids[3], 1, "2026-07-29 11:32:00"))
    db.execute("INSERT INTO query_favorites (query_log_id, user_id, create_time) VALUES (?, ?, ?)", (valid_ids[5], 1, "2026-07-30 10:18:00"))
    # 用户2 收藏
    db.execute("INSERT INTO query_favorites (query_log_id, user_id, create_time) VALUES (?, ?, ?)", (valid_ids[2], 2, "2026-07-29 09:48:00"))
    # 用户3 收藏
    db.execute("INSERT INTO query_favorites (query_log_id, user_id, create_time) VALUES (?, ?, ?)", (valid_ids[8], 3, "2026-07-31 09:02:00"))
    print("收藏已修复")

db.commit()

# 验证
cursor = db.execute("SELECT user_id, COUNT(*) FROM query_favorites GROUP BY user_id")
for row in cursor:
    print(f"  用户{row[0]}: {row[1]} 条收藏")

db.close()
