# api.py
# FastAPI 后端接口文件
# 这个文件负责用户、商品、订单、统计接口

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
from datetime import date
from decimal import Decimal

from db import get_db_connection, init_database


# 启动时初始化数据库
init_database()

app = FastAPI(title="电商订单管理系统接口测试项目")


# =========================
# 数据模型
# =========================

class RegisterModel(BaseModel):
    username: str
    password: str
    role: str = "user"


class LoginModel(BaseModel):
    username: str
    password: str


class ProductModel(BaseModel):
    name: str
    price: float
    stock: int


class OrderModel(BaseModel):
    username: str
    product_id: int
    quantity: int
    order_date: date


class OrderUpdateModel(BaseModel):
    quantity: Optional[int] = None
    status: Optional[str] = None


# =========================
# 工具函数
# =========================

def decimal_to_float(data):
    """
    MySQL 的 Decimal 类型不能直接转 JSON。
    这个函数用于把 Decimal 转成 float。
    """
    if isinstance(data, list):
        return [decimal_to_float(item) for item in data]

    if isinstance(data, dict):
        return {
            key: float(value) if isinstance(value, Decimal) else value
            for key, value in data.items()
        }

    return data


def get_user_by_token(x_token: Optional[str]):
    """
    简单 Token 鉴权。
    前端或 Postman 请求时，需要在 Header 中带：
    X-Token: 用户名

    例如：
    X-Token: admin
    """
    if not x_token:
        raise HTTPException(status_code=401, detail="未登录，请先登录")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE username = %s", (x_token,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        raise HTTPException(status_code=401, detail="无效 Token")

    return user


def check_admin(user):
    """
    判断当前用户是否是管理员。
    管理员才能添加商品、删除订单、修改部分订单信息。
    """
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="权限不足，仅管理员可操作")


# =========================
# 基础接口
# =========================

@app.get("/")
def home():
    """
    根路径接口，避免访问首页时出现 404。
    """
    return {
        "message": "电商订单管理系统接口服务已启动",
        "docs": "http://127.0.0.1:8000/docs"
    }


# =========================
# 用户接口
# =========================

@app.post("/register")
def register(data: RegisterModel):
    """
    用户注册接口。
    支持注册普通用户或管理员。
    """
    if data.role not in ["user", "admin"]:
        raise HTTPException(status_code=400, detail="角色只能是 user 或 admin")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE username = %s", (data.username,))
    old_user = cursor.fetchone()

    if old_user:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail="用户名已存在")

    cursor.execute("""
        INSERT INTO users (username, password, role)
        VALUES (%s, %s, %s)
    """, (data.username, data.password, data.role))

    conn.commit()
    cursor.close()
    conn.close()

    return {"message": "注册成功"}


@app.post("/login")
def login(data: LoginModel):
    """
    登录接口。
    为了方便小白测试，这里用 username 作为简单 Token。
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM users
        WHERE username = %s AND password = %s
    """, (data.username, data.password))

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    return {
        "message": "登录成功",
        "token": user["username"],
        "username": user["username"],
        "role": user["role"]
    }


# =========================
# 商品接口
# =========================

@app.post("/products")
def add_product(data: ProductModel, x_token: Optional[str] = Header(None)):
    """
    添加商品接口。
    只有管理员可以添加商品。
    """
    user = get_user_by_token(x_token)
    check_admin(user)

    if data.price <= 0:
        raise HTTPException(status_code=400, detail="商品价格必须大于 0")

    if data.stock < 0:
        raise HTTPException(status_code=400, detail="库存不能小于 0")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        INSERT INTO products (name, price, stock)
        VALUES (%s, %s, %s)
    """, (data.name, data.price, data.stock))

    conn.commit()

    product_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return {
        "message": "商品添加成功",
        "product_id": product_id
    }


@app.get("/products")
def get_products():
    """
    查询商品列表接口。
    所有用户都可以访问。
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products ORDER BY id DESC")
    products = cursor.fetchall()

    cursor.close()
    conn.close()

    return decimal_to_float(products)


# =========================
# 订单接口
# =========================

@app.post("/orders")
def create_order(data: OrderModel, x_token: Optional[str] = Header(None)):
    """
    创建订单接口。
    普通用户只能给自己创建订单。
    管理员可以给任意用户创建订单。
    """
    user = get_user_by_token(x_token)

    if user["role"] != "admin" and user["username"] != data.username:
        raise HTTPException(status_code=403, detail="普通用户只能给自己创建订单")

    if data.quantity <= 0:
        raise HTTPException(status_code=400, detail="购买数量必须大于 0")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # 检查用户是否存在
    cursor.execute("SELECT * FROM users WHERE username = %s", (data.username,))
    order_user = cursor.fetchone()

    if not order_user:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="用户不存在")

    # 检查商品是否存在
    cursor.execute("SELECT * FROM products WHERE id = %s", (data.product_id,))
    product = cursor.fetchone()

    if not product:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="商品不存在")

    # 检查库存是否足够
    if product["stock"] < data.quantity:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail="库存不足")

    total_amount = float(product["price"]) * data.quantity

    # 创建订单
    cursor.execute("""
        INSERT INTO orders (username, product_id, quantity, total_amount, status, order_date)
        VALUES (%s, %s, %s, %s, 'pending', %s)
    """, (data.username, data.product_id, data.quantity, total_amount, data.order_date))

    # 扣减库存
    cursor.execute("""
        UPDATE products
        SET stock = stock - %s
        WHERE id = %s
    """, (data.quantity, data.product_id))

    conn.commit()

    order_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return {
        "message": "订单创建成功",
        "order_id": order_id,
        "total_amount": total_amount,
        "status": "pending"
    }


@app.get("/orders")
def get_orders(
    username: Optional[str] = None,
    status: Optional[str] = None,
    x_token: Optional[str] = Header(None)
):
    """
    查询订单接口。
    管理员可以看全部订单。
    普通用户只能看自己的订单。
    支持按用户名和订单状态筛选。
    """
    user = get_user_by_token(x_token)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT 
            o.id,
            o.username,
            o.product_id,
            p.name AS product_name,
            o.quantity,
            o.total_amount,
            o.status,
            o.order_date,
            o.created_at,
            o.updated_at
        FROM orders o
        LEFT JOIN products p ON o.product_id = p.id
        WHERE 1 = 1
    """

    params = []

    # 普通用户只能看自己的订单
    if user["role"] != "admin":
        sql += " AND o.username = %s"
        params.append(user["username"])
    else:
        if username:
            sql += " AND o.username = %s"
            params.append(username)

    if status:
        sql += " AND o.status = %s"
        params.append(status)

    sql += " ORDER BY o.id DESC"

    cursor.execute(sql, tuple(params))
    orders = cursor.fetchall()

    cursor.close()
    conn.close()

    return decimal_to_float(orders)


@app.put("/orders/{order_id}")
def update_order(
    order_id: int,
    data: OrderUpdateModel,
    x_token: Optional[str] = Header(None)
):
    """
    修改订单接口。
    可以修改订单数量和订单状态。
    管理员可以修改所有订单。
    普通用户只能修改自己的订单，且不能改成 shipped。
    """
    user = get_user_by_token(x_token)

    valid_status = ["pending", "paid", "shipped", "cancelled"]

    if data.status and data.status not in valid_status:
        raise HTTPException(status_code=400, detail="订单状态不合法")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
    order = cursor.fetchone()

    if not order:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="订单不存在")

    # 普通用户只能修改自己的订单
    if user["role"] != "admin" and order["username"] != user["username"]:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=403, detail="无权修改他人订单")

    # 普通用户不能直接发货
    if user["role"] != "admin" and data.status == "shipped":
        cursor.close()
        conn.close()
        raise HTTPException(status_code=403, detail="普通用户不能将订单修改为已发货")

    update_fields = []
    params = []

    if data.quantity is not None:
        if data.quantity <= 0:
            cursor.close()
            conn.close()
            raise HTTPException(status_code=400, detail="订单数量必须大于 0")

        # 查询商品价格
        cursor.execute("SELECT price FROM products WHERE id = %s", (order["product_id"],))
        product = cursor.fetchone()

        new_total = float(product["price"]) * data.quantity

        update_fields.append("quantity = %s")
        params.append(data.quantity)

        update_fields.append("total_amount = %s")
        params.append(new_total)

    if data.status is not None:
        update_fields.append("status = %s")
        params.append(data.status)

    if not update_fields:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail="没有需要修改的字段")

    params.append(order_id)

    sql = f"""
        UPDATE orders
        SET {", ".join(update_fields)}
        WHERE id = %s
    """

    cursor.execute(sql, tuple(params))
    conn.commit()

    cursor.close()
    conn.close()

    return {"message": "订单修改成功"}


@app.delete("/orders/{order_id}")
def delete_order(order_id: int, x_token: Optional[str] = Header(None)):
    """
    删除订单接口。
    只有管理员可以删除订单。
    """
    user = get_user_by_token(x_token)
    check_admin(user)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
    order = cursor.fetchone()

    if not order:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="订单不存在")

    cursor.execute("DELETE FROM orders WHERE id = %s", (order_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return {"message": "订单删除成功"}


# =========================
# 统计接口
# =========================

@app.get("/stats/quarter")
def stats_by_quarter(year: int, x_token: Optional[str] = Header(None)):
    """
    按季度统计订单数量和销售额。
    只有管理员可以查看统计。
    """
    user = get_user_by_token(x_token)
    check_admin(user)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            QUARTER(order_date) AS quarter,
            COUNT(*) AS order_count,
            SUM(total_amount) AS total_sales
        FROM orders
        WHERE YEAR(order_date) = %s
        GROUP BY QUARTER(order_date)
        ORDER BY quarter
    """, (year,))

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    # 补齐 1-4 季度，防止没有订单的季度不显示
    result = []
    for q in range(1, 5):
        match = None
        for row in rows:
            if row["quarter"] == q:
                match = row
                break

        if match:
            result.append({
                "quarter": f"Q{q}",
                "order_count": match["order_count"],
                "total_sales": float(match["total_sales"]) if match["total_sales"] else 0
            })
        else:
            result.append({
                "quarter": f"Q{q}",
                "order_count": 0,
                "total_sales": 0
            })

    return result


@app.get("/stats/month")
def stats_by_month(year: int, x_token: Optional[str] = Header(None)):
    """
    按月份统计订单数量和销售额，用于全年对比图。
    只有管理员可以查看统计。
    """
    user = get_user_by_token(x_token)
    check_admin(user)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            MONTH(order_date) AS month,
            COUNT(*) AS order_count,
            SUM(total_amount) AS total_sales
        FROM orders
        WHERE YEAR(order_date) = %s
        GROUP BY MONTH(order_date)
        ORDER BY month
    """, (year,))

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    result = []
    for m in range(1, 13):
        match = None
        for row in rows:
            if row["month"] == m:
                match = row
                break

        if match:
            result.append({
                "month": f"{m}月",
                "order_count": match["order_count"],
                "total_sales": float(match["total_sales"]) if match["total_sales"] else 0
            })
        else:
            result.append({
                "month": f"{m}月",
                "order_count": 0,
                "total_sales": 0
            })

    return result