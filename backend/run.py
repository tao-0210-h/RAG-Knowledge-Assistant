import sys
import os
import uvicorn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.config.settings import settings


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       NovaTech 企业新员工智能知识助手 v4.0 (FastAPI版)       ║
║                                                              ║
║   用法:                                                      ║
║     python backend/run.py              显示菜单              ║
║     python backend/run.py user         启动用户端 (5000)    ║
║     python backend/run.py admin        启动管理员端 (5001)   ║
║     python backend/run.py all          同时启动双端         ║
║                                                              ║
║   用户端: http://localhost:5000                              ║
║   管理员: http://localhost:5001                              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")


def start_user():
    from backend.app import create_user_app
    print(f"[启动] 用户端 → http://localhost:{settings.USER_PORT}")
    app = create_user_app()
    uvicorn.run(app, host=settings.APP_HOST, port=settings.USER_PORT, log_level="info")


def start_admin():
    from backend.app import create_admin_app
    print(f"[启动] 管理员端 → http://localhost:{settings.ADMIN_PORT}")
    app = create_admin_app()
    uvicorn.run(app, host=settings.APP_HOST, port=settings.ADMIN_PORT, log_level="info")


def start_all():
    import threading
    import time

    print("[启动] 双端模式")
    print(f"  用户端: http://localhost:{settings.USER_PORT}")
    print(f"  管理员: http://localhost:{settings.ADMIN_PORT}")

    def run_user():
        from backend.app import create_user_app
        app = create_user_app()
        uvicorn.run(app, host=settings.APP_HOST, port=settings.USER_PORT, log_level="info")

    def run_admin():
        from backend.app import create_admin_app
        app = create_admin_app()
        uvicorn.run(app, host=settings.APP_HOST, port=settings.ADMIN_PORT, log_level="info")

    t1 = threading.Thread(target=run_user, daemon=True)
    t2 = threading.Thread(target=run_admin, daemon=True)

    t1.start()
    time.sleep(2)
    t2.start()

    print("[运行] 双端口服务已启动，按 Ctrl+C 退出")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[停止] 正在关闭服务...")
        sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_banner()
        sys.exit(0)

    mode = sys.argv[1].lower()

    if mode == "user":
        start_user()
    elif mode == "admin":
        start_admin()
    elif mode == "all":
        start_all()
    else:
        print(f"错误: 未知模式 '{mode}'")
        print_banner()
        sys.exit(1)