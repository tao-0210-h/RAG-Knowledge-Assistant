"""
恢复被误删的 user 账户
"""
import sqlite3, sys, bcrypt

sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'
db = sqlite3.connect(DB_PATH)

# 恢复 user / user123 账户
username = "user"
password = "user123"

# 用 bcrypt 哈希密码（与后端 hash_password 一致）
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# 检查是否已存在
existing = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
if existing:
    db.execute("UPDATE users SET password_hash=? WHERE username=?", (hashed, username))
    print(f"已更新用户 '{username}' 的密码")
else:
    db.execute("""INSERT INTO users (username, password_hash, display_name, email, department, is_active, create_time, last_login)
                   VALUES (?, ?, ?, ?, ?, 1, datetime('now'), datetime('now'))""",
               (username, hashed, "User", "user@novatech.com", "技术部"))
    print(f"已恢复用户 '{username}' / '{password}'")

db.commit()

# 验证
print("\n=== 当前所有用户 ===")
cursor = db.execute("SELECT id, username, display_name, department FROM users ORDER BY id")
for row in cursor:
    print(f"  ID={row[0]} | {row[1]} | {row[2]} | {row[3]}")

# 验证密码
stored = db.execute("SELECT password_hash FROM users WHERE username=?", (username,)).fetchone()
if stored:
    ok = bcrypt.checkpw(password.encode('utf-8'), stored[0].encode('utf-8'))
    print(f"\n密码验证: {'成功 ✅' if ok else '失败 ❌'}")

db.close()
print("\n完成!")
