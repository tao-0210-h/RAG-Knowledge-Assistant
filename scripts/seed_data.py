"""
清理数据库乱码数据，插入正确的示例数据
匹配实际表结构：
- query_logs: id, user_id, timestamp, question, answer, confidence, status
- query_feedback: id, query_log_id, user_id, rating, comment, create_time
- query_favorites: id, query_log_id, user_id, create_time
- hot_topics: id, topic, click_count, is_active, sort_order
- users: id, username, password_hash, display_name, email, department, avatar, is_active, create_time, last_login
"""
import sqlite3, sys

sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = r'C:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'

db = sqlite3.connect(DB_PATH)
db.execute("PRAGMA journal_mode=WAL")

# 1. 清理乱码数据
print("=== 清理乱码数据 ===")
db.execute("DELETE FROM query_logs WHERE question LIKE '%?%' OR question = ''")
db.execute("DELETE FROM query_logs WHERE answer LIKE '%未在知识库中找到%'")
db.execute("DELETE FROM query_feedback")
db.execute("DELETE FROM query_favorites")
db.execute("DELETE FROM hot_topics")
print("已清理所有旧数据")

# 2. 清理旧的乱码用户，保留 demo / admin
print("\n=== 清理旧用户 ===")
db.execute("DELETE FROM users WHERE username NOT IN ('admin', 'demo', 'testuser')")
db.execute("DELETE FROM users WHERE display_name LIKE '%?%'")
print("已清理乱码用户")

# 3. 插入示例用户（密码明文存储，简化处理）
print("\n=== 插入示例用户 ===")
users = [
    ("demo", "demo123", "张小明", "技术研发部", "demo@novatech.com", "2026-07-15 09:00:00", "2026-07-31 10:00:00"),
    ("lixiaoming", "demo123", "李晓明", "市场营销部", "lixm@novatech.com", "2026-07-18 14:30:00", "2026-07-30 15:00:00"),
    ("wangfang", "demo123", "王芳", "人力资源部", "wangf@novatech.com", "2026-07-20 10:15:00", "2026-07-29 09:30:00"),
    ("zhangsan", "demo123", "张三", "财务部", "zhangsan@novatech.com", "2026-07-22 16:45:00", "2026-07-28 14:00:00"),
    ("lisi", "demo123", "李四", "产品运营部", "lisi@novatech.com", "2026-07-25 11:20:00", "2026-07-31 08:00:00"),
]
for username, pwd, name, dept, email, create_ts, login_ts in users:
    existing = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
    if existing:
        db.execute("""UPDATE users SET display_name=?, department=?, email=?, password_hash=?, last_login=?
                       WHERE username=?""", (name, dept, email, pwd, login_ts, username))
        print(f"  更新: {username} -> {name} ({dept})")
    else:
        db.execute("""INSERT INTO users (username, password_hash, display_name, email, department, is_active, create_time, last_login)
                       VALUES (?, ?, ?, ?, ?, 1, ?, ?)""",
                   (username, pwd, name, email, dept, create_ts, login_ts))
        print(f"  新增: {username} -> {name} ({dept})")

# 确保 admin 用户存在
admin_exists = db.execute("SELECT id FROM admin_users WHERE username='admin'").fetchone()
if not admin_exists:
    db.execute("""INSERT INTO admin_users (username, password_hash, is_active, create_time)
                   VALUES ('admin', 'admin123', 1, '2026-07-01 00:00:00')""")
    print("  新增管理员: admin")

# 4. 插入示例查询日志
print("\n=== 插入示例查询日志 ===")
queries = [
    ("年假有多少天？", "根据公司福利制度，员工年假规定如下：工作满1年不满10年的，年休假5天；已满10年不满20年的，年休假10天；已满20年的，年休假15天。", 85.0, "2026-07-28 14:23:00", 1, "success"),
    ("社保公积金怎么交？", "NovaTech依法为员工缴纳社会保险（养老保险、医疗保险、失业保险、工伤保险、生育保险）和住房公积金。社保缴费基数为员工上年度月平均工资，公积金缴费比例为个人12%、公司12%。", 92.0, "2026-07-28 15:10:00", 1, "success"),
    ("报销流程是什么？", "报销流程：1. 员工登录财务系统提交报销申请；2. 上传发票等凭证；3. 部门经理审批；4. 财务审核；5. 出纳付款。差旅费需在出差结束后5个工作日内提交。", 78.0, "2026-07-29 09:45:00", 2, "success"),
    ("公司考勤制度是怎样的？", "公司实行标准工时制，每周工作5天，每天8小时。工作时间为9:00-18:00，午休12:00-13:00。月度迟到早退超过3次将影响绩效。加班需提前申请并经主管批准。", 88.0, "2026-07-29 11:30:00", 3, "success"),
    ("试用期是多久？", "根据《劳动合同法》规定，劳动合同期限三个月以上不满一年的，试用期不得超过一个月；劳动合同期限一年以上不满三年的，试用期不得超过二个月；三年以上固定期限和无固定期限的劳动合同，试用期不得超过六个月。", 82.0, "2026-07-29 16:20:00", 4, "success"),
    ("加班怎么算？", "工作日加班按1.5倍工资计算，周末加班按2倍工资计算，法定节假日加班按3倍工资计算。加班需提前在OA系统中提交申请，经部门经理批准后方可生效。", 90.0, "2026-07-30 10:15:00", 5, "success"),
    ("员工福利有哪些？", "公司员工福利包括：五险一金、带薪年假、节日福利、生日礼包、健康体检、年度旅游、团建经费、培训补贴、餐补、交通补贴、通讯补贴等。", 86.0, "2026-07-30 13:40:00", 1, "success"),
    ("离职流程是什么？", "离职流程：1. 提前30天书面通知公司；2. 填写离职申请表；3. 部门经理面谈；4. 工作交接；5. 归还公司财物；6. 财务结算工资；7. 社保公积金转移。", 75.0, "2026-07-30 17:00:00", 2, "success"),
    ("产假有多少天？", "女职工产假98天，其中产前可以休假15天。难产的，增加产假15天。生育多胞胎的，每多生育1个婴儿，增加产假15天。各地可能有地方规定的额外产假天数。", 80.0, "2026-07-31 09:00:00", 3, "success"),
    ("怎么申请办公设备？", "办公设备申请流程：1. 在OA系统中提交资产申请单；2. 部门经理审批；3. IT部门评估；4. 行政采购；5. 领取设备并登记。标准配置：笔记本电脑+显示器+键鼠套装。", 72.0, "2026-07-31 10:30:00", 4, "success"),
]

for q, a, conf, ts, user_id, status in queries:
    cursor = db.execute("""INSERT INTO query_logs (user_id, question, answer, confidence, timestamp, status)
                            VALUES (?, ?, ?, ?, ?, ?)""",
                        (user_id, q, a, conf, ts, status))
    print(f"  [{ts}] {q}")

# 5. 插入示例反馈（rating: helpful/unhelpful）
print("\n=== 插入示例反馈 ===")
feedbacks = [
    (1, 1, "helpful", "回答很详细，解决了我的问题", "2026-07-28 14:30:00"),
    (2, 2, "helpful", "社保基数解释得很清楚", "2026-07-28 15:20:00"),
    (3, 3, "helpful", "报销流程步骤清晰", "2026-07-29 09:50:00"),
    (4, 4, "helpful", "考勤制度说明很完整", "2026-07-29 11:35:00"),
    (5, 5, "unhelpful", "加班计算方式可以更详细", "2026-07-29 16:25:00"),
    (6, 6, "helpful", "试用期回答很专业", "2026-07-30 10:20:00"),
    (7, 7, "helpful", "福利列表很全面", "2026-07-30 13:45:00"),
    (8, 8, "unhelpful", "离职流程缺少注意事项", "2026-07-30 17:05:00"),
    (9, 9, "helpful", "产假天数解释很清楚", "2026-07-31 09:05:00"),
    (10, 10, "helpful", "办公设备申请很实用", "2026-07-31 10:35:00"),
]
for query_id, user_id, rating, comment, ts in feedbacks:
    db.execute("""INSERT INTO query_feedback (query_log_id, user_id, rating, comment, create_time, update_time)
                   VALUES (?, ?, ?, ?, ?, ?)""",
               (query_id, user_id, rating, comment, ts, ts))
    print(f"  反馈 #{query_id}: {rating} - {comment}")

# 6. 插入收藏
print("\n=== 插入示例收藏 ===")
favorites = [
    (1, 1, "2026-07-28 14:25:00"),
    (1, 4, "2026-07-29 11:32:00"),
    (1, 6, "2026-07-30 10:18:00"),
    (2, 3, "2026-07-29 09:48:00"),
    (3, 9, "2026-07-31 09:02:00"),
]
for query_id, user_id, ts in favorites:
    db.execute("""INSERT INTO query_favorites (query_log_id, user_id, create_time)
                   VALUES (?, ?, ?)""",
               (query_id, user_id, ts))
    print(f"  用户{user_id} 收藏 查询#{query_id}")

# 7. 插入热门话题
print("\n=== 插入热门话题 ===")
hot_topics = [
    ("年假制度", 25, 1),
    ("社保公积金", 18, 2),
    ("考勤规定", 15, 3),
    ("报销流程", 12, 4),
    ("加班计算", 10, 5),
]
for topic, clicks, order in hot_topics:
    db.execute("""INSERT INTO hot_topics (topic, click_count, is_active, sort_order)
                   VALUES (?, ?, 1, ?)""",
               (topic, clicks, order))
    print(f"  {topic}: {clicks}次")

# 提交
db.commit()

# 验证
print("\n=== 数据验证 ===")
tables = ['users', 'query_logs', 'query_feedback', 'query_favorites', 'hot_topics', 'admin_users']
for table in tables:
    count = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"  {table}: {count} 条")

# 显示热门问题
print("\n=== 热门问题 TOP5 ===")
cursor = db.execute("""SELECT question, COUNT(*) as cnt 
                      FROM query_logs 
                      GROUP BY question 
                      ORDER BY cnt DESC 
                      LIMIT 5""")
for i, row in enumerate(cursor, 1):
    print(f"  {i}. {row[0]} ({row[1]}次)")

# 反馈统计
helpful = db.execute("SELECT COUNT(*) FROM query_feedback WHERE rating='helpful'").fetchone()[0]
not_helpful = db.execute("SELECT COUNT(*) FROM query_feedback WHERE rating='unhelpful'").fetchone()[0]
print(f"\n反馈统计: 有帮助={helpful}, 无帮助={not_helpful}")

db.close()
print("\n完成! 数据库已更新。")
