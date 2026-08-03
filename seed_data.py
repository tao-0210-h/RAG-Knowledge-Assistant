import sqlite3
import random
from datetime import datetime, timedelta

db_path = r'c:\Users\目标\Desktop\NovaTech企业新员工智能知识助\data\novatech.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1. 创建更多用户
print("=== Step 1: 创建用户 ===")
users = [
    ("zhangsan", "张三", "张三@novatech.com", "技术部", 0),
    ("lisi", "李四", "李四@novatech.com", "市场部", 0),
    ("wangwu", "王五", "王五@novatech.com", "人力资源部", 0),
    ("zhaoliu", "赵六", "赵六@novatech.com", "财务部", 0),
    ("qianqi", "钱七", "钱七@novatech.com", "产品部", 0),
    ("sunba", "孙八", "孙八@novatech.com", "运营部", 0),
    ("zhoujiu", "周九", "周九@novatech.com", "销售部", 0),
    ("wushi", "吴十", "吴十@novatech.com", "研发部", 0),
    ("chenyi", "陈一", "陈一@novatech.com", "客服部", 0),
    ("chuer", "褚二", "褚二@novatech.com", "设计部", 0),
    ("weisan", "卫三", "卫三@novatech.com", "法务部", 0),
    ("jiangsi", "蒋四", "蒋四@novatech.com", "采购部", 0),
    ("shenwu", "沈五", "沈五@novatech.com", "行政部", 0),
    ("hanliu", "韩六", "韩六@novatech.com", "培训部", 0),
    ("yangqi", "杨七", "杨七@novatech.com", "审计部", 0),
]

for username, display_name, email, dept, is_active in users:
    # 检查是否存在
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        print(f"  用户 {username} 已存在，跳过")
        continue
    
    import hashlib
    pw_hash = hashlib.sha256("123456".encode()).hexdigest()
    cursor.execute("""
        INSERT INTO users (username, password_hash, display_name, email, department, is_active, create_time)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (username, pw_hash, display_name, email, dept, is_active, 
          datetime.now() - timedelta(days=random.randint(1, 90))))
    print(f"  创建用户: {username} ({display_name})")

# 2. 创建大量查询记录
print("\n=== Step 2: 创建查询记录 ===")

# 获取所有用户ID
cursor.execute("SELECT id FROM users")
user_ids = [row[0] for row in cursor.fetchall()]

# 热门问题池
questions_pool = [
    ("年假有多少天？", "转正员工享有带薪年假，工作年限1年以下5天，1-3年10天，3-5年15天，5年以上20天。", 95),
    ("工作时间规定", "公司实行标准工作制，工作日周一至周五，上班时间09:00，下班时间18:00，午休12:00-13:00。", 92),
    ("报销流程是什么？", "报销流程：提交报销申请→上传发票凭证→直属主管审批→财务审核→完成打款。", 88),
    ("加班怎么算？", "工作日加班从18:00以后开始计算，周末加班按调休优先原则，法定节假日加班按国家规定执行。", 90),
    ("试用期是多久？", "试用期一般为3个月，最长不超过6个月，具体根据劳动合同期限确定。", 85),
    ("社保公积金怎么交？", "公司为正式员工缴纳五险一金，包括养老、医疗、失业、工伤、生育和住房公积金。", 82),
    ("考勤制度是怎样的？", "每日需完成上下班打卡，未打卡需24小时内提交补卡申请，每月允许迟到2次。", 88),
    ("产假有多少天？", "女职工产假98天，其中产前15天，难产增加15天，多胞胎每多1个增加15天。", 93),
    ("离职流程是什么？", "提前30天书面通知用人单位，办理工作交接，结算工资社保，出具离职证明。", 80),
    ("员工福利有哪些？", "五险一金、带薪年假、免费体检、节日福利、生日福利、弹性工作等。", 85),
    ("怎么申请办公设备？", "通过OA系统提交办公设备申请，部门经理审批后由行政部统一采购发放。", 78),
    ("培训制度是怎样的？", "新员工入职培训、岗位技能培训、管理能力培训、外部培训等多元化培训体系。", 75),
    ("公司考勤制度", "上班时间09:00，迟到1次扣绩效，每月迟到超过5次扣当月绩效20%。", 87),
    ("年休假怎么算？", "累计工作1年以下5天，1-10年10天，10年以上15天。", 91),
    ("加班费计算方式", "工作日加班1.5倍工资，周末加班2倍工资，法定节假日加班3倍工资。", 89),
    ("员工入职流程", "提交材料→HR面试→部门主管面试→背景调查→发放offer→办理入职。", 83),
    ("公司报销标准", "差旅费按职级标准报销，住宿不超过500元/天，餐饮不超过100元/天。", 86),
    ("请病假需要什么？", "提供医院证明或诊断书，年假需提前3个工作日申请，事假需说明原因。", 81),
    ("如何申请调休？", "加班后通过OA系统提交调休申请，填写加班时间和调休时间，经主管审批后生效。", 79),
    ("员工绩效考核", "每月进行绩效考核，包括工作业绩、工作能力、工作态度三个维度，结果影响晋升和加薪。", 84),
]

# 清空旧的查询记录（保留ID 30以后的，避免影响用户之前看到的）
cursor.execute("SELECT MAX(id) FROM query_logs")
max_id = cursor.fetchone()[0] or 0
print(f"  当前最大ID: {max_id}")

# 删除最近的测试记录（ID > 25）
cursor.execute("DELETE FROM query_logs WHERE id > 25")
print(f"  清理了 {max_id - 25} 条旧记录")

# 插入新的查询记录
new_queries = []
base_time = datetime.now() - timedelta(days=60)

for i in range(80):
    user_id = random.choice(user_ids) if user_ids else 1
    question, answer, confidence = random.choice(questions_pool)
    
    # 时间分散在过去60天
    days_ago = random.randint(0, 60)
    hour = random.randint(8, 20)
    minute = random.randint(0, 59)
    query_time = base_time + timedelta(days=days_ago, hours=hour-9, minutes=minute)
    
    confidence_variation = max(50, min(100, confidence + random.randint(-15, 10)))
    status = "success" if confidence_variation > 60 else "no_result"
    
    cursor.execute("""
        INSERT INTO query_logs (user_id, timestamp, question, answer, confidence, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, query_time, question, answer, confidence_variation, status))

print(f"  创建了 80 条查询记录")

# 3. 创建反馈数据
print("\n=== Step 3: 创建反馈数据 ===")

cursor.execute("SELECT id FROM query_logs ORDER BY id DESC LIMIT 80")
query_ids = [row[0] for row in cursor.fetchall()]

for qid in query_ids:
    user_id = random.choice(user_ids) if user_ids else 1
    rating = random.choices(["up", "down"], weights=[70, 30])[0]
    comment = random.choice([None, None, None, "回答很详细", "很有帮助", "不太准确", "需要更详细的说明", "解决了我的问题"])
    
    # 检查是否已存在
    cursor.execute("SELECT id FROM query_feedback WHERE query_log_id = ? AND user_id = ?", (qid, user_id))
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO query_feedback (query_log_id, user_id, rating, comment, create_time)
            VALUES (?, ?, ?, ?, ?)
        """, (qid, user_id, rating, comment, datetime.now() - timedelta(days=random.randint(0, 30))))

print(f"  创建了反馈数据")

# 4. 创建收藏数据
print("\n=== Step 4: 创建收藏数据 ===")

favorite_query_ids = random.sample(query_ids, min(20, len(query_ids)))
for qid in favorite_query_ids:
    user_id = random.choice(user_ids) if user_ids else 1
    
    cursor.execute("SELECT id FROM query_favorites WHERE query_log_id = ? AND user_id = ?", (qid, user_id))
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO query_favorites (query_log_id, user_id, create_time)
            VALUES (?, ?, ?)
        """, (qid, user_id, datetime.now() - timedelta(days=random.randint(0, 20))))

print(f"  创建了收藏数据")

# 5. 创建热门话题
print("\n=== Step 5: 创建热门话题 ===")

hot_topics = [
    ("年假规定", 328),
    ("工作时间", 256),
    ("报销流程", 198),
    ("加班计算", 176),
    ("考勤制度", 145),
    ("试用期规定", 128),
    ("社保公积金", 98),
    ("产假规定", 87),
    ("离职流程", 76),
    ("员工福利", 65),
]

for topic, click_count in hot_topics:
    cursor.execute("SELECT id FROM hot_topics WHERE topic = ?", (topic,))
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO hot_topics (topic, click_count, is_active, sort_order)
            VALUES (?, ?, 1, ?)
        """, (topic, click_count, hot_topics.index((topic, click_count))))

print(f"  创建了 {len(hot_topics)} 个热门话题")

# 提交所有更改
conn.commit()

# 6. 验证结果
print("\n=== 验证结果 ===")

cursor.execute("SELECT COUNT(*) FROM users")
user_count = cursor.fetchone()[0]
print(f"用户总数: {user_count}")

cursor.execute("SELECT COUNT(*) FROM query_logs")
query_count = cursor.fetchone()[0]
print(f"查询记录总数: {query_count}")

cursor.execute("SELECT COUNT(*) FROM query_feedback")
feedback_count = cursor.fetchone()[0]
print(f"反馈总数: {feedback_count}")

cursor.execute("SELECT COUNT(*) FROM query_favorites")
favorite_count = cursor.fetchone()[0]
print(f"收藏总数: {favorite_count}")

cursor.execute("SELECT COUNT(*) FROM hot_topics WHERE is_active = 1")
hot_count = cursor.fetchone()[0]
print(f"热门话题数: {hot_count}")

# 统计问答记录
cursor.execute("SELECT COUNT(*) FROM query_logs WHERE status = 'success'")
success_count = cursor.fetchone()[0]
cursor.execute("SELECT AVG(confidence) FROM query_logs WHERE confidence > 0")
avg_conf = cursor.fetchone()[0]
print(f"成功回答数: {success_count}")
print(f"平均置信度: {avg_conf:.1f}%" if avg_conf else "平均置信度: N/A")

cursor.execute("SELECT COUNT(*) FROM query_feedback WHERE rating = 'up'")
up_count = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM query_feedback WHERE rating = 'down'")
down_count = cursor.fetchone()[0]
print(f"好评数: {up_count}, 差评数: {down_count}")

conn.close()
print("\n✅ 数据生成完成！")