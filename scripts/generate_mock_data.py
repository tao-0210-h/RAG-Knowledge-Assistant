import asyncio
import sqlite3
import random
import hashlib
from datetime import datetime, timedelta

DB_PATH = "data/novatech.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

async def generate_mock_data():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    cursor = conn.cursor()

    # 1. 生成用户数据 (如果用户数少于5个)
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    if user_count < 15:
        print(f"当前用户数: {user_count}, 正在添加新用户...")
        
        departments = ["技术部", "市场部", "人力资源部", "财务部", "销售部", "运营部", "产品部", "客服部"]
        names = ["张伟", "王芳", "李娜", "刘洋", "陈静", "杨帆", "黄磊", "周敏", "吴迪", "郑红", "孙强", "马丽", "朱琳", "胡鹏", "林晓"]
        
        for i in range(15):
            username = f"user_{names[i % len(names)]}_{i+1}"
            display_name = names[i % len(names)]
            email = f"user{i+1}@novatech.com"
            department = random.choice(departments)
            is_active = 1 if random.random() > 0.1 else 0
            
            # 生成随机注册时间 (30-90天前)
            days_ago = random.randint(30, 90)
            create_time = (datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23))).strftime("%Y-%m-%d %H:%M:%S")
            
            # 生成最近登录时间
            last_login_days = random.randint(0, 14)
            last_login = (datetime.now() - timedelta(days=last_login_days, hours=random.randint(0, 23))).strftime("%Y-%m-%d %H:%M:%S")
            
            try:
                cursor.execute("""
                    INSERT INTO users (username, password_hash, display_name, email, department, is_active, create_time, last_login)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    username,
                    hash_password("password123"),
                    display_name,
                    email,
                    department,
                    is_active,
                    create_time,
                    last_login
                ))
            except sqlite3.IntegrityError:
                pass
        
        print(f"用户数据已更新")
    else:
        print(f"用户数已足够: {user_count}")

    # 获取所有用户ID
    cursor.execute("SELECT id FROM users")
    user_ids = [row[0] for row in cursor.fetchall()]
    
    if not user_ids:
        print("没有用户，跳过查询记录生成")
        conn.close()
        return

    # 2. 生成查询记录 (如果记录少于50条)
    cursor.execute("SELECT COUNT(*) FROM query_logs")
    query_count = cursor.fetchone()[0]
    
    if query_count < 150:
        print(f"当前查询记录数: {query_count}, 正在添加新记录...")
        
        questions = [
            "公司的考勤制度是什么？",
            "年假有多少天？",
            "如何报销差旅费？",
            "员工入职流程是怎样的？",
            "公司的加班政策是什么？",
            "如何申请病假？",
            "公司提供哪些培训？",
            "晋升流程是怎样的？",
            "如何办理离职手续？",
            "公司的薪酬结构是怎样的？",
            "绩效考核标准是什么？",
            "公司福利有哪些？",
            "如何使用公司OA系统？",
            "公司的差旅标准是多少？",
            "如何申请远程办公？",
            "公司的信息安全政策是什么？",
            "新员工入职需要准备什么？",
            "公司的报销流程是怎样的？",
            "如何查询我的假期余额？",
            "公司的项目管理工具是什么？"
        ]
        
        answers = [
            "根据公司考勤制度，标准工作时间为每周一至周五，每天9:00-18:00，午休1小时。",
            "员工年假为入职满1年5天，每增加1年增加1天，最多不超过15天。",
            "差旅费报销需在出差结束后7个工作日内提交申请，附上相关发票和行程单。",
            "入职流程包括：提交材料、签署合同、领取办公用品、系统账号开通、部门介绍等环节。",
            "加班需要提前申请并获得批准，工作日加班按1.5倍工资计算，周末加班按2倍计算。",
            "病假需提供医院证明，可通过OA系统在线申请，病假期间发放基本工资。",
            "公司提供新员工培训、岗位技能培训、管理培训和外部培训等多种培训课程。",
            "晋升流程为：个人申请→主管推荐→HR审核→晋升评审→正式任命。",
            "离职需提前30天提交书面申请，完成工作交接后办理离职手续。",
            "薪酬结构包括基本工资、岗位津贴、绩效奖金、年终奖和其他福利。",
            "绩效考核采用KPI和OKR相结合的方式，分为A、B、C、D四个等级。",
            "公司福利包括五险一金、补充医疗保险、弹性工作、年度体检、团建活动等。",
            "OA系统支持请假、报销、审批等功能，登录账号为工号，初始密码为身份证后六位。",
            "员工出差住宿标准为：一般员工300元/天，部门经理500元/天，总监及以上800元/天。",
            "远程办公需满足岗位要求，经主管批准后可每周远程1-2天。",
            "公司要求员工遵守信息安全规定，妥善保管账号密码，不得泄露公司机密。",
            "新员工入职需准备：身份证、学历证明、离职证明、银行卡等材料。",
            "报销流程：员工提交→部门主管审核→财务审核→总经理审批→款项支付。",
            "可登录OA系统→个人中心→假期管理查询假期余额。",
            "公司使用飞书项目作为项目管理工具，支持任务分配、进度跟踪、文档协作等。"
        ]
        
        statuses = ["success", "success", "success", "success", "success", "failed"]
        
        for i in range(100):
            user_id = random.choice(user_ids)
            question_idx = random.randint(0, len(questions) - 1)
            question = questions[question_idx]
            answer = answers[question_idx]
            confidence = round(random.uniform(0.5, 0.98), 2)
            status = random.choice(statuses)
            
            # 生成随机时间 (最近60天内)
            days_ago = random.randint(0, 60)
            hours_ago = random.randint(0, 23)
            minutes_ago = random.randint(0, 59)
            timestamp = (datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)).strftime("%Y-%m-%d %H:%M:%S")
            
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
            ]
            user_agent = random.choice(user_agents)
            client_ip = f"192.168.{random.randint(1, 10)}.{random.randint(1, 254)}"
            
            cursor.execute("""
                INSERT INTO query_logs (user_id, timestamp, question, answer, confidence, status, user_agent, client_ip)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_id, timestamp, question, answer, confidence, status, user_agent, client_ip))
        
        print(f"查询记录已更新")
    else:
        print(f"查询记录数已足够: {query_count}")

    # 获取查询记录ID
    cursor.execute("SELECT id FROM query_logs")
    query_ids = [row[0] for row in cursor.fetchall()]

    # 3. 生成反馈数据 (如果反馈少于30条)
    cursor.execute("SELECT COUNT(*) FROM query_feedback")
    feedback_count = cursor.fetchone()[0]
    
    if feedback_count < 80 and query_ids:
        print(f"当前反馈数: {feedback_count}, 正在添加新反馈...")
        
        comments = [
            "回答很详细，很有帮助",
            "内容准确，解决了我的问题",
            "回答清晰易懂",
            "信息比较准确",
            "基本符合预期",
            "回答不太准确",
            "内容不够详细",
            "部分内容有误",
            "回答需要更详细",
            "很满意这个回答"
        ]
        
        for i in range(60):
            query_log_id = random.choice(query_ids)
            user_id = random.choice(user_ids)
            rating = "up" if random.random() > 0.3 else "down"
            comment_idx = random.randint(0, len(comments) - 1)
            comment = comments[comment_idx] if rating == "up" else comments[random.randint(5, 9)]
            
            # 反馈时间在查询记录之后
            days_after = random.randint(0, 7)
            create_time = (datetime.now() - timedelta(days=days_after, hours=random.randint(0, 23))).strftime("%Y-%m-%d %H:%M:%S")
            
            try:
                cursor.execute("""
                    INSERT INTO query_feedback (query_log_id, user_id, rating, comment, create_time)
                    VALUES (?, ?, ?, ?, ?)
                """, (query_log_id, user_id, rating, comment, create_time))
            except sqlite3.IntegrityError:
                pass
        
        print(f"反馈数据已更新")
    else:
        print(f"反馈数已足够: {feedback_count}")

    # 4. 生成热门话题
    cursor.execute("SELECT COUNT(*) FROM hot_topics")
    topic_count = cursor.fetchone()[0]
    
    if topic_count < 5:
        print("正在添加热门话题...")
        topics = [
            ("公司考勤制度", 156),
            ("年假规定", 142),
            ("报销流程", 98),
            ("加班政策", 87),
            ("入职指南", 76),
            ("绩效评估", 65),
            ("员工福利", 54)
        ]
        
        for i, (topic, clicks) in enumerate(topics):
            cursor.execute("""
                INSERT INTO hot_topics (topic, click_count, is_active, sort_order)
                VALUES (?, ?, 1, ?)
            """, (topic, clicks, i + 1))
        
        print("热门话题已添加")
    else:
        print(f"热门话题数已足够: {topic_count}")

    conn.commit()
    
    # 5. 显示统计信息
    print("\n" + "="*50)
    print("数据生成完成！")
    print("="*50)
    
    cursor.execute("SELECT COUNT(*) FROM users")
    print(f"用户总数: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM query_logs")
    print(f"查询记录总数: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM query_feedback")
    print(f"反馈总数: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM hot_topics")
    print(f"热门话题数: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM documents")
    print(f"文档总数: {cursor.fetchone()[0]}")
    
    # 今日统计
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) FROM query_logs WHERE date(timestamp) = ?", (today,))
    print(f"今日查询数: {cursor.fetchone()[0]}")
    
    # 活跃用户
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
    print(f"活跃用户数: {cursor.fetchone()[0]}")
    
    # 好评/差评
    cursor.execute("SELECT COUNT(*) FROM query_feedback WHERE rating = 'up'")
    print(f"好评数: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM query_feedback WHERE rating = 'down'")
    print(f"差评数: {cursor.fetchone()[0]}")
    
    conn.close()

if __name__ == "__main__":
    asyncio.run(generate_mock_data())
