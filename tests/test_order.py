import requests
import time
from datetime import date


URL = "http://127.0.0.1:8000"


def get_admin_token():
    """
    登录管理员账号，获取 token
    """
    url = URL + "/login"

    data = {
        "username": "admin",
        "password": "123456"
    }

    res = requests.post(url, json=data)

    print("登录状态码：", res.status_code)
    print("登录返回内容：", res.text)

    assert res.status_code == 200

    return res.json()["token"]


def add_test_product(token):
    """
    先新增一个测试商品，避免使用旧商品时出现库存不足
    """
    url = URL + "/products"

    product_name = "order_test_product_" + str(int(time.time()))

    data = {
        "name": product_name,
        "price": 100,
        "stock": 100
    }

    headers = {
        "X-Token": token
    }

    res = requests.post(url, json=data, headers=headers)

    print("新增测试商品状态码：", res.status_code)
    print("新增测试商品返回内容：", res.text)

    assert res.status_code == 200

    return res.json()["product_id"]


def test_create_order():
    """
    创建订单接口测试
    """
    token = get_admin_token()

    product_id = add_test_product(token)

    url = URL + "/orders"

    data = {
        "username": "admin",
        "product_id": product_id,
        "quantity": 2,
        "order_date": str(date.today())
    }

    headers = {
        "X-Token": token
    }

    res = requests.post(url, json=data, headers=headers)

    print("创建订单状态码：", res.status_code)
    print("创建订单返回内容：", res.text)

    assert res.status_code == 200
    assert "订单创建成功" in res.text
    assert res.json()["status"] == "pending"
    assert res.json()["total_amount"] == 200


def test_get_orders():
    """
    查询订单接口测试
    """
    token = get_admin_token()

    url = URL + "/orders"

    headers = {
        "X-Token": token
    }

    res = requests.get(url, headers=headers)

    print("查询订单状态码：", res.status_code)
    print("查询订单返回内容：", res.text)

    assert res.status_code == 200
    assert isinstance(res.json(), list)