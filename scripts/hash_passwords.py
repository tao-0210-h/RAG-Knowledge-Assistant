"""
用 bcrypt 重新哈希所有用户密码
"""
import bcrypt, sqlite3, sys

sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'

db = sqlite3.connect(DB_PATH)

users = db.execute("SELECT id, username, password_hash FROM users").fetchall()
print("=== 更新用户密码 ===")
for user_id, username, old_hash in users:
    if old_hash.startswith('$2'):
        print(f"  {username}: 已是 bcrypt 格式，跳过")
        continue
    new_hash = bcrypt.hashpw(old_hash.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db.execute("UPDATE users SET password_hash=? WHERE id=?", (new_hash, user_id))
    print(f"  {username}: 密码已哈希")

# 同时更新 admin_users
admins = db.execute("SELECT id, username, password_hash FROM admin_users").fetchall()
print("\n=== 更新管理员密码 ===")
for admin_id, username, old_hash in admins:
    if old_hash.startswith('$2'):
        print(f"  {username}: 已是 bcrypt 格式，跳过")
        continue
    new_hash = bcrypt.hashpw(old_hash.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db.execute("UPDATE admin_users SET password_hash=? WHERE id=?", (new_hash, admin_id))
    print(f"  {username}: 密码已哈希")

db.commit()
db.close()
print("\n完成!")
