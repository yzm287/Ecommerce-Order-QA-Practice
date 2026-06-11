import requests
import time


URL = "http://127.0.0.1:8000"


def get_admin_token():
    url = URL + "/login"

    data = {
        "username": "admin",
        "password": "123456"
    }

    res = requests.post(url, json=data)

    print("登录状态码：", res.status_code)
    print("登录返回内容：", res.text)

    assert res.status_code == 200

    token = res.json()["token"]
    return token


def test_get_products():
    url = URL + "/products"

    res = requests.get(url)

    print("查询商品状态码：", res.status_code)
    print("查询商品返回内容：", res.text)

    assert res.status_code == 200


def test_add_product():
    token = get_admin_token()

    url = URL + "/products"

    product_name = "test_product_" + str(int(time.time()))

    data = {
        "name": product_name,
        "price": 99.9,
        "stock": 100
    }

    headers = {
        "X-Token": token
    }

    res = requests.post(url, json=data, headers=headers)

    print("添加商品状态码：", res.status_code)
    print("添加商品返回内容：", res.text)

    assert res.status_code == 200
    assert "商品添加成功" in res.text