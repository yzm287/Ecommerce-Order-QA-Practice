# web.py
# Streamlit 前端页面
# 电商订单管理系统测试项目
# 前端只展示用户友好的提示，不直接展示接口原始 JSON

import streamlit as st
import requests
import pandas as pd
from datetime import date


# =========================
# 后端接口地址
# =========================

API_BASE = "http://127.0.0.1:8000"


# =========================
# 页面配置
# =========================

st.set_page_config(
    page_title="电商订单管理系统",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================
# 页面样式
# =========================

st.markdown("""
<style>
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #1f2937;
    margin-bottom: 8px;
}
.sub-title {
    font-size: 16px;
    color: #6b7280;
    margin-bottom: 28px;
}
.card {
    padding: 24px;
    border-radius: 18px;
    background-color: #ffffff;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
    border: 1px solid #e5e7eb;
    margin-bottom: 22px;
}
.card-title {
    font-size: 22px;
    font-weight: 700;
    color: #111827;
    margin-bottom: 18px;
    text-align: center;
}
.info-box {
    padding: 14px 18px;
    border-radius: 12px;
    background-color: #f3f4f6;
    color: #374151;
    margin-bottom: 16px;
}
.warning-box {
    padding: 14px 18px;
    border-radius: 12px;
    background-color: #fff7ed;
    color: #9a3412;
    margin-bottom: 16px;
}
.success-box {
    padding: 14px 18px;
    border-radius: 12px;
    background-color: #ecfdf5;
    color: #047857;
    margin-bottom: 16px;
}
</style>
""", unsafe_allow_html=True)


# =========================
# 工具函数
# =========================

def get_headers():
    """
    生成请求头。
    后端通过 X-Token 判断当前登录用户身份。
    """
    token = st.session_state.get("token")
    if token:
        return {"X-Token": token}
    return {}


def get_error_message(response, default_msg="操作失败，请检查参数或权限"):
    """
    从接口返回中提取错误信息。
    前端只展示简洁中文提示，不展示完整 JSON。
    """
    try:
        data = response.json()
        return data.get("detail", default_msg)
    except Exception:
        return default_msg


def request_failed(response, default_msg="操作失败，请检查参数或权限"):
    """
    统一处理接口失败提示。
    """
    error_msg = get_error_message(response, default_msg)
    st.error(error_msg)


def check_login():
    """
    检查用户是否登录。
    """
    if not st.session_state.token:
        st.warning("请先登录后再使用该功能。")
        return False
    return True


def is_admin():
    """
    判断当前用户是否为管理员。
    """
    return st.session_state.role == "admin"


# =========================
# 初始化登录状态
# =========================

if "token" not in st.session_state:
    st.session_state.token = None

if "username" not in st.session_state:
    st.session_state.username = None

if "role" not in st.session_state:
    st.session_state.role = None


# =========================
# 左侧菜单
# =========================

with st.sidebar:
    st.title("🛒 电商订单系统")
    st.caption("FastAPI + Streamlit + MySQL")

    st.divider()

    if st.session_state.username:
        st.success(f"当前用户：{st.session_state.username}")
        st.info(f"角色：{st.session_state.role}")

        if st.button("退出登录", use_container_width=True):
            st.session_state.token = None
            st.session_state.username = None
            st.session_state.role = None
            st.rerun()
    else:
        st.warning("当前未登录")

    st.divider()

    menu = st.radio(
        "功能菜单",
        ["用户登录", "商品管理", "订单管理", "统计分析", "测试说明"]
    )


# =========================
# 页面标题
# =========================

st.markdown('<div class="main-title">电商订单管理系统</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">面向接口测试、权限验证、MySQL 数据校验与统计图表验证的测试实践项目</div>',
    unsafe_allow_html=True
)


# =========================
# 用户登录模块
# =========================

if menu == "用户登录":
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">用户登录</div>', unsafe_allow_html=True)

        username = st.text_input("用户名", value="admin", key="login_username")
        password = st.text_input("密码", type="password", value="123456", key="login_password")

        if st.button("登录", use_container_width=True):
            response = requests.post(
                f"{API_BASE}/login",
                json={
                    "username": username,
                    "password": password
                }
            )

            if response.status_code == 200:
                data = response.json()
                st.session_state.token = data["token"]
                st.session_state.username = data["username"]
                st.session_state.role = data["role"]
                st.success("登录成功！")
                st.rerun()
            else:
                request_failed(response, "登录失败，请检查用户名或密码")

        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">用户注册</div>', unsafe_allow_html=True)

        reg_username = st.text_input("注册用户名", key="reg_username")
        reg_password = st.text_input("注册密码", type="password", key="reg_password")
        reg_role = st.selectbox("用户角色", ["user", "admin"])

        if st.button("注册", use_container_width=True):
            if not reg_username or not reg_password:
                st.error("用户名和密码不能为空。")
            else:
                response = requests.post(
                    f"{API_BASE}/register",
                    json={
                        "username": reg_username,
                        "password": reg_password,
                        "role": reg_role
                    }
                )

                if response.status_code == 200:
                    st.success("注册成功，请使用新账号登录。")
                else:
                    request_failed(response, "注册失败，用户名可能已存在")

        st.markdown('</div>', unsafe_allow_html=True)

    st.info("默认管理员账号：admin / 123456；默认普通用户：testuser / 123456")


# =========================
# 商品管理模块
# =========================

elif menu == "商品管理":
    st.subheader("商品管理")

    if check_login():
        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">添加商品</div>', unsafe_allow_html=True)

            if not is_admin():
                st.warning("当前账号为普通用户，仅支持查看商品列表，不能添加商品。")
                st.caption("测试点：普通用户添加商品时，系统应进行权限拦截。")
            else:
                product_name = st.text_input("商品名称")
                product_price = st.number_input("商品价格", min_value=0.01, value=99.00)
                product_stock = st.number_input("商品库存", min_value=0, value=10, step=1)

                if st.button("添加商品", use_container_width=True):
                    if not product_name:
                        st.error("商品名称不能为空。")
                    else:
                        response = requests.post(
                            f"{API_BASE}/products",
                            headers=get_headers(),
                            json={
                                "name": product_name,
                                "price": product_price,
                                "stock": product_stock
                            }
                        )

                        if response.status_code == 200:
                            st.success("商品添加成功！")
                        else:
                            request_failed(response, "商品添加失败，请检查参数或权限")

            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">商品列表</div>', unsafe_allow_html=True)

            response = requests.get(f"{API_BASE}/products")

            if response.status_code == 200:
                products = response.json()

                if products:
                    df = pd.DataFrame(products)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("暂无商品数据。")
            else:
                request_failed(response, "商品列表加载失败")

            st.markdown('</div>', unsafe_allow_html=True)


# =========================
# 订单管理模块
# =========================

elif menu == "订单管理":
    st.subheader("订单管理")

    if check_login():
        tab1, tab2, tab3 = st.tabs(["创建订单", "查询订单", "修改订单",])

        # 创建订单
        with tab1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">创建订单</div>', unsafe_allow_html=True)

            order_username = st.text_input(
                "下单用户",
                value=st.session_state.username if st.session_state.username else ""
            )
            product_id = st.number_input("商品ID", min_value=1, step=1)
            quantity = st.number_input("购买数量", min_value=1, step=1)
            order_date = st.date_input("订单日期", value=date.today())

            if st.button("创建订单", use_container_width=True):
                response = requests.post(
                    f"{API_BASE}/orders",
                    headers=get_headers(),
                    json={
                        "username": order_username,
                        "product_id": product_id,
                        "quantity": quantity,
                        "order_date": str(order_date)
                    }
                )

                if response.status_code == 200:
                    st.success("订单创建成功！")
                else:
                    request_failed(response, "订单创建失败，请检查商品、库存或权限")

            st.markdown('</div>', unsafe_allow_html=True)

        # 查询订单
        with tab2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">查询订单</div>', unsafe_allow_html=True)

            col1, col2 = st.columns(2)

            with col1:
                filter_username = st.text_input("按用户名筛选，管理员可用", value="")

            with col2:
                filter_status = st.selectbox(
                    "按状态筛选",
                    ["", "pending", "paid", "shipped", "cancelled"]
                )

            if st.button("查询订单", use_container_width=True):
                params = {}

                if filter_username:
                    params["username"] = filter_username

                if filter_status:
                    params["status"] = filter_status

                response = requests.get(
                    f"{API_BASE}/orders",
                    headers=get_headers(),
                    params=params
                )

                if response.status_code == 200:
                    orders = response.json()

                    if orders:
                        df = pd.DataFrame(orders)
                        st.dataframe(df, use_container_width=True)
                    else:
                        st.info("暂无符合条件的订单。")
                else:
                    request_failed(response, "订单查询失败，请检查登录状态或筛选条件")

            st.markdown('</div>', unsafe_allow_html=True)

        # 修改 / 删除订单
        with tab3:
            col1, col2 = st.columns(2)

            with col1:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="card-title">修改订单</div>', unsafe_allow_html=True)

                update_order_id = st.number_input("订单ID", min_value=1, step=1, key="update_order_id")
                new_quantity = st.number_input("新数量，不修改则填 0", min_value=0, step=1, value=0)
                new_status = st.selectbox(
                    "新状态",
                    ["不修改", "pending", "paid", "shipped", "cancelled"]
                )

                if st.button("修改订单", use_container_width=True):
                    body = {}

                    if new_quantity > 0:
                        body["quantity"] = new_quantity

                    if new_status != "不修改":
                        body["status"] = new_status

                    if not body:
                        st.error("请至少选择一个要修改的字段。")
                    else:
                        response = requests.put(
                            f"{API_BASE}/orders/{update_order_id}",
                            headers=get_headers(),
                            json=body
                        )

                        if response.status_code == 200:
                            st.success("订单修改成功！")
                        else:
                            request_failed(response, "订单修改失败，请检查权限、状态或订单ID")

                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="card-title">删除订单</div>', unsafe_allow_html=True)

                if not is_admin():
                    st.warning("当前账号为普通用户，不能删除订单。")
                    st.caption("测试点：普通用户删除订单时，系统应进行权限拦截。")
                else:
                    delete_order_id = st.number_input("要删除的订单ID", min_value=1, step=1)

                    if st.button("删除订单", use_container_width=True):
                        response = requests.delete(
                            f"{API_BASE}/orders/{delete_order_id}",
                            headers=get_headers()
                        )

                        if response.status_code == 200:
                            st.success("订单删除成功！")
                        else:
                            request_failed(response, "订单删除失败，请检查订单ID或权限")

                st.markdown('</div>', unsafe_allow_html=True)


# =========================
# 统计分析模块
# =========================

elif menu == "统计分析":
    st.subheader("订单统计分析")

    if check_login():
        if not is_admin():
            st.error("当前账号为普通用户，不能查看统计分析。")
            st.caption("测试点：普通用户访问统计分析时，系统应进行权限拦截。")
        else:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">销售统计图表</div>', unsafe_allow_html=True)

            year = st.number_input("统计年份", min_value=2020, max_value=2100, value=date.today().year)
            chart_type = st.selectbox("图表类型", ["柱状图", "折线图"])
            stat_type = st.selectbox("统计维度", ["季度统计", "全年月份对比"])

            if st.button("生成统计图", use_container_width=True):
                if stat_type == "季度统计":
                    response = requests.get(
                        f"{API_BASE}/stats/quarter",
                        headers=get_headers(),
                        params={"year": year}
                    )

                    if response.status_code == 200:
                        data = response.json()
                        df = pd.DataFrame(data)

                        if df.empty:
                            st.info("暂无统计数据。")
                        else:
                            st.dataframe(df, use_container_width=True)
                            chart_df = df.set_index("quarter")[["order_count", "total_sales"]]

                            if chart_type == "柱状图":
                                st.bar_chart(chart_df)
                            else:
                                st.line_chart(chart_df)
                    else:
                        request_failed(response, "季度统计生成失败")

                else:
                    response = requests.get(
                        f"{API_BASE}/stats/month",
                        headers=get_headers(),
                        params={"year": year}
                    )

                    if response.status_code == 200:
                        data = response.json()
                        df = pd.DataFrame(data)

                        if df.empty:
                            st.info("暂无统计数据。")
                        else:
                            st.dataframe(df, use_container_width=True)
                            chart_df = df.set_index("month")[["order_count", "total_sales"]]

                            if chart_type == "柱状图":
                                st.bar_chart(chart_df)
                            else:
                                st.line_chart(chart_df)
                    else:
                        request_failed(response, "全年月份统计生成失败")

            st.markdown('</div>', unsafe_allow_html=True)


# =========================
# 测试说明模块
# =========================

elif menu == "测试说明":
    st.subheader("项目测试说明")

    st.markdown("""
    ### 项目定位

    本项目用于软件测试岗位的接口测试、功能验证、权限验证、数据库验证和统计图表验证。

    ### 核心测试模块

    1. 用户注册与登录  
    2. 管理员与普通用户权限控制  
    3. 商品新增与商品列表查询  
    4. 订单创建、查询、修改、删除  
    5. 订单状态流转验证  
    6. MySQL 数据库一致性验证  
    7. 按季度统计订单数量与销售额  
    8. 全年订单数据对比图表展示  
    9. 异常场景验证，例如库存不足、权限不足、订单不存在、状态不合法等  

    ### 推荐测试方向

    - 功能验证
    - 接口测试
    - 权限测试
    - 数据一致性验证
    - 异常场景验证
    - 图表展示验证
    - 回归验证
    """)