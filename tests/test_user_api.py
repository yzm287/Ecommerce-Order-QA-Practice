import requests
import time
import pytest


# 接口项目的基础地址
BASE_URL = "http://127.0.0.1:8000"


# 封装一个公共 POST 请求方法
# 以后注册、登录、新增商品、新增订单都可以用这个
def post_api(path, data):
    url = BASE_URL + path
    res = requests.post(url, json=data)
    return res


# 生成一个不会重复的用户名
def get_unique_username(prefix="test_user"):
    return prefix + "_" + str(int(time.time() * 1000))


def test_register_success():
    """
    注册成功用例
    """
    data = {
        "username": get_unique_username(),
        "password": "123456"
    }

    res = post_api("/register", data)

    print("注册成功状态码：", res.status_code)
    print("注册成功返回内容：", res.text)

    assert res.status_code == 200
    assert "成功" in res.text


def test_register_duplicate_username():
    """
    重复用户名注册用例
    """
    username = get_unique_username("repeat_user")

    data = {
        "username": username,
        "password": "123456"
    }

    # 第一次注册，应该成功
    res1 = post_api("/register", data)
    print("第一次注册状态码：", res1.status_code)
    print("第一次注册返回内容：", res1.text)

    # 第二次使用同一个用户名注册，应该失败
    res2 = post_api("/register", data)
    print("第二次注册状态码：", res2.status_code)
    print("第二次注册返回内容：", res2.text)

    assert res1.status_code == 200
    assert res2.status_code in [400, 409]
    assert "存在" in res2.text or "已注册" in res2.text or "重复" in res2.text


@pytest.mark.parametrize("username,password,expect_status,expect_text", [
    ("admin", "123456", 200, "登录成功"),
    ("admin", "1234567", 401, "用户名或密码错误"),
])
def test_login(username, password, expect_status, expect_text):
    """
    登录接口参数化测试
    """
    data = {
        "username": username,
        "password": password
    }

    res = post_api("/login", data)

    print("登录状态码：", res.status_code)
    print("登录返回内容：", res.text)

    assert res.status_code == expect_status
    assert expect_text in res.text