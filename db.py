# db.py
# 数据库连接与初始化文件

import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


def get_server_connection():
    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        use_pure=True
    )


def get_db_connection():
    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        use_pure=True
    )


def init_database():
    """
    初始化数据库和数据表。
    程序启动时会自动执行：
    1. 创建数据库
    2. 创建用户表
    3. 创建商品表
    4. 创建订单表
    5. 插入默认管理员账号
    """
    try:
        # 1. 先连接 MySQL 服务器
        conn = get_server_connection()
        cursor = conn.cursor()

        # 2. 创建数据库
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} "
            "DEFAULT CHARACTER SET utf8mb4"
        )

        conn.commit()
        cursor.close()
        conn.close()

        # 3. 连接具体数据库
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # 用户表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT PRIMARY KEY AUTO_INCREMENT,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL,
                role VARCHAR(20) NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 商品表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                price DECIMAL(10, 2) NOT NULL,
                stock INT NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 订单表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INT PRIMARY KEY AUTO_INCREMENT,
                username VARCHAR(50) NOT NULL,
                product_id INT NOT NULL,
                quantity INT NOT NULL,
                total_amount DECIMAL(10, 2) NOT NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'pending',
                order_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)

        # 插入默认管理员账号
        cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        admin = cursor.fetchone()

        if not admin:
            cursor.execute("""
                INSERT INTO users (username, password, role)
                VALUES ('admin', '123456', 'admin')
            """)

        # 插入默认普通用户
        cursor.execute("SELECT * FROM users WHERE username = 'testuser'")
        user = cursor.fetchone()

        if not user:
            cursor.execute("""
                INSERT INTO users (username, password, role)
                VALUES ('testuser', '123456', 'user')
            """)

        # 插入一些默认商品
        cursor.execute("SELECT COUNT(*) AS count FROM products")
        result = cursor.fetchone()

        if result["count"] == 0:
            cursor.executemany("""
                INSERT INTO products (name, price, stock)
                VALUES (%s, %s, %s)
            """, [
                ("机械键盘", 199.00, 50),
                ("无线鼠标", 89.00, 100),
                ("显示器", 899.00, 30),
                ("笔记本支架", 59.00, 80)
            ])

        conn.commit()
        cursor.close()
        conn.close()

        print("数据库初始化完成！")

    except Error as e:
        print("数据库初始化失败：", e)
        raise e