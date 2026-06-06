# 电商订单管理系统接口测试用例设计

## 一、文档说明

本文档为电商订单管理系统的接口测试用例设计文档，主要用于记录系统核心接口的测试范围、测试目标、测试环境、测试场景、测试数据、预期结果与实际执行结果。

本项目基于 FastAPI、Streamlit 和 MySQL 构建，系统包含用户注册登录、商品管理、订单管理、订单状态流转、角色权限控制和订单统计分析等核心模块。测试过程中重点围绕接口功能正确性、权限控制有效性、异常场景处理能力以及 MySQL 数据一致性进行验证。

通过本次接口测试，验证系统在正常业务流程、异常输入、权限限制和数据持久化等场景下是否符合预期，为后续系统稳定性和可维护性提供质量保障。

---

## 二、测试目标

本次接口测试主要目标如下：

1. 验证用户注册、登录接口是否能够正确处理正常请求和异常请求；
2. 验证管理员与普通用户在商品、订单、统计模块中的权限差异是否符合预期；
3. 验证商品新增、商品查询接口是否正常，并检查 MySQL 数据是否正确写入；
4. 验证订单创建、查询、修改、删除流程是否完整可用；
5. 验证订单创建后，订单数据与商品库存数据是否保持一致；
6. 验证订单状态流转规则是否符合业务逻辑；
7. 验证未登录、权限不足、库存不足、订单不存在、非法状态等异常场景是否能够正确返回错误信息；
8. 验证季度统计和全年月份统计接口返回结果是否与数据库 SQL 查询结果一致。

---

## 三、测试环境

|     项目     |                       内容                       |
| :----------: | :----------------------------------------------: |
|   操作系统   |                    Windows 11                    |
|   开发语言   |                      Python                      |
|   后端框架   |                     FastAPI                      |
|   前端框架   |                    Streamlit                     |
|    数据库    |                    MySQL 5.7                     |
|  数据库工具  |                     Navicat                      |
|   接口文档   |               FastAPI Swagger Docs               |
| 接口测试入口 |            http://127.0.0.1:8000/docs            |
| 前端访问方式 |               streamlit run web.py               |
| 后端启动方式 |             uvicorn api:app --reload             |
|   测试类型   | 接口测试、权限验证、异常场景验证、数据一致性验证 |

---

## 四、测试范围

|    模块    |                        测试内容                        |
| :--------: | :----------------------------------------------------: |
|  用户模块  |    用户注册、用户登录、错误密码登录、重复用户名注册    |
|  商品模块  | 商品列表查询、管理员添加商品、普通用户添加商品权限拦截 |
|  订单模块  |         创建订单、查询订单、修改订单、删除订单         |
|  权限模块  |              管理员与普通用户操作权限差异              |
| 数据库模块 |   users、products、orders 表数据写入、更新、删除验证   |
|  统计模块  |     季度统计、全年月份统计、柱状图与折线图数据验证     |
|  异常场景  |  未登录访问、库存不足、权限不足、非法状态、订单不存在  |

---

## 五、接口清单

| 接口名称 | 请求方式 |      接口路径      |              说明               |
| :------: | :------: | :----------------: | :-----------------------------: |
| 用户注册 |   POST   |     /register      |    注册普通用户或管理员用户     |
| 用户登录 |   POST   |       /login       | 用户登录并返回 token 与角色信息 |
| 查询商品 |   GET    |     /products      |          查询商品列表           |
| 添加商品 |   POST   |     /products      |         管理员添加商品          |
| 创建订单 |   POST   |      /orders       |          创建商品订单           |
| 查询订单 |   GET    |      /orders       |  查询订单，可按用户和状态筛选   |
| 修改订单 |   PUT    | /orders/{order_id} |     修改订单数量或订单状态      |
| 删除订单 |  DELETE  | /orders/{order_id} |         管理员删除订单          |
| 季度统计 |   GET    |   /stats/quarter   |   按季度统计订单数量和销售额    |
| 月份统计 |   GET    |    /stats/month    |   按月份统计订单数量和销售额    |

---

## 六、测试数据

### 1. 默认账号

|  用户名  |  密码  | 角色  |     说明     |
| :------: | :----: | :---: | :----------: |
|  admin   | 123456 | admin |  管理员账号  |
| testuser | 123456 | user  | 普通用户账号 |

### 2. 订单状态

|  状态值   |      含义       |
| :-------: | :-------------: |
|  pending  | 待处理 / 待支付 |
|   paid    |     已支付      |
|  shipped  |     已发货      |
| cancelled |     已取消      |

### 3. 权限规则

|          操作          | 管理员 | 普通用户 |
| :--------------------: | :----: | :------: |
|        添加商品        |  允许  |  不允许  |
|        查询商品        |  允许  |   允许   |
|     创建自己的订单     |  允许  |   允许   |
|     给他人创建订单     |  允许  |  不允许  |
|      查询全部订单      |  允许  |  不允许  |
|     查询自己的订单     |  允许  |   允许   |
| 修改订单状态为 shipped |  允许  |  不允许  |
|        删除订单        |  允许  |  不允许  |
|      查看统计分析      |  允许  |  不允许  |

---

## 七、接口测试用例

| 用例编号 |   模块   |        接口        | 请求方式 |            测试场景            |                     测试数据 / 请求参数                      |                           预期结果                           | 实际结果   | 状态 |
| -------- | :------: | :----------------: | :------: | :----------------------------: | :----------------------------------------------------------: | :----------------------------------------------------------: | ---------- | :--: |
| TC001    | 用户模块 |       /login       |   POST   |         管理员登录成功         |               username=admin，password=123456                |       返回 200，登录成功，返回 token=admin，role=admin       | 与预期一致 | 通过 |
| TC002    | 用户模块 |       /login       |   POST   |        普通用户登录成功        |              username=testuser，password=123456              |      返回 200，登录成功，返回 token=testuser，role=user      | 与预期一致 | 通过 |
| TC003    | 用户模块 |       /login       |   POST   |        错误密码登录失败        |               username=admin，password=111111                |                返回 401，提示用户名或密码错误                | 与预期一致 | 通过 |
| TC004    | 用户模块 |     /register      |   POST   |         注册新普通用户         |         username=user001，password=123456，role=user         |           返回 200，提示注册成功，users 表新增用户           | 与预期一致 | 通过 |
| TC005    | 用户模块 |     /register      |   POST   |        注册新管理员用户        |        username=admin002，password=123456，role=admin        |        返回 200，提示注册成功，users 表新增管理员用户        | 与预期一致 | 通过 |
| TC006    | 用户模块 |     /register      |   POST   |       重复用户名注册失败       |         username=admin，password=123456，role=admin          |       返回 400，提示用户名已存在，数据库不新增重复数据       | 与预期一致 | 通过 |
| TC007    | 商品模块 |     /products      |   GET    |          查询商品列表          |                            无参数                            |                  返回 200，返回商品列表数据                  | 与预期一致 | 通过 |
| TC008    | 商品模块 |     /products      |   POST   |       管理员添加商品成功       |      Header：X-Token=admin；Body：商品名称、价格、库存       |       返回 200，提示商品添加成功，products 表新增商品        | 与预期一致 | 通过 |
| TC009    | 商品模块 |     /products      |   POST   |      普通用户添加商品失败      |     Header：X-Token=testuser；Body：商品名称、价格、库存     |        返回 403，提示权限不足，products 表不新增商品         | 与预期一致 | 通过 |
| TC010    | 商品模块 |     /products      |   POST   |       未登录添加商品失败       |           不传 X-Token；Body：商品名称、价格、库存           |                     返回 401，提示未登录                     | 与预期一致 | 通过 |
| TC011    | 商品模块 |     /products      |   POST   |     商品价格为 0 添加失败      |                Header：X-Token=admin；price=0                |               返回 400，提示商品价格必须大于 0               | 与预期一致 | 通过 |
| TC012    | 商品模块 |     /products      |   POST   |     商品库存为负数添加失败     |               Header：X-Token=admin；stock=-1                |                返回 422 或 400，商品添加失败                 | 与预期一致 | 通过 |
| TC013    | 订单模块 |      /orders       |   POST   |       管理员创建订单成功       | Header：X-Token=admin；username=admin，product_id 有效，quantity=1 | 返回 200，订单创建成功，orders 表新增订单，products 表库存减少 | 与预期一致 | 通过 |
| TC014    | 订单模块 |      /orders       |   POST   |    普通用户创建自己订单成功    | Header：X-Token=testuser；username=testuser，product_id 有效，quantity=1 |     返回 200，订单创建成功，orders 表新增 testuser 订单      | 与预期一致 | 通过 |
| TC015    | 订单模块 |      /orders       |   POST   |   普通用户给他人创建订单失败   |           Header：X-Token=testuser；username=admin           |           返回 403，提示普通用户只能给自己创建订单           | 与预期一致 | 通过 |
| TC016    | 订单模块 |      /orders       |   POST   |      库存不足创建订单失败      |                    quantity 大于商品库存                     | 返回 400，提示库存不足，orders 表不新增订单，products 表库存不变 | 与预期一致 | 通过 |
| TC017    | 订单模块 |      /orders       |   POST   |     商品不存在创建订单失败     |                 product_id 为不存在的商品 ID                 |                   返回 404，提示商品不存在                   | 与预期一致 | 通过 |
| TC018    | 订单模块 |      /orders       |   POST   |     用户不存在创建订单失败     |                   username 为不存在的用户                    |                   返回 404，提示用户不存在                   | 与预期一致 | 通过 |
| TC019    | 订单模块 |      /orders       |   GET    |       未登录查询订单失败       |                         不传 X-Token                         |                     返回 401，提示未登录                     | 与预期一致 | 通过 |
| TC020    | 订单模块 |      /orders       |   GET    |       管理员查询全部订单       |                    Header：X-Token=admin                     |                  返回 200，返回全部订单数据                  | 与预期一致 | 通过 |
| TC021    | 订单模块 |      /orders       |   GET    |     管理员按用户名筛选订单     |           Header：X-Token=admin；username=testuser           |               返回 200，仅返回 testuser 的订单               | 与预期一致 | 通过 |
| TC022    | 订单模块 |      /orders       |   GET    |      管理员按状态筛选订单      |            Header：X-Token=admin；status=pending             |              返回 200，仅返回 pending 状态订单               | 与预期一致 | 通过 |
| TC023    | 订单模块 |      /orders       |   GET    |        普通用户查询订单        |                   Header：X-Token=testuser                   |             返回 200，仅返回 testuser 自己的订单             | 与预期一致 | 通过 |
| TC024    | 订单模块 |      /orders       |   GET    |    普通用户尝试筛选他人订单    |           Header：X-Token=testuser；username=admin           |            返回 200，但仅返回 testuser 自己的订单            | 与预期一致 | 通过 |
| TC025    | 订单模块 | /orders/{order_id} |   PUT    |   管理员修改订单状态为 paid    |           Header：X-Token=admin；Body：status=paid           |     返回 200，订单修改成功，orders 表 status 更新为 paid     | 与预期一致 | 通过 |
| TC026    | 订单模块 | /orders/{order_id} |   PUT    |  管理员修改订单状态为 shipped  |         Header：X-Token=admin；Body：status=shipped          |               返回 200，订单状态更新为 shipped               | 与预期一致 | 通过 |
| TC027    | 订单模块 | /orders/{order_id} |   PUT    | 普通用户不能将订单改为 shipped |        Header：X-Token=testuser；Body：status=shipped        |         返回 403，提示普通用户不能将订单修改为已发货         | 与预期一致 | 通过 |
| TC028    | 订单模块 | /orders/{order_id} |   PUT    |        修改订单数量成功        |           Header：X-Token=admin；Body：quantity=2            |            返回 200，订单数量和 total_amount 更新            | 与预期一致 | 通过 |
| TC029    | 订单模块 | /orders/{order_id} |   PUT    |       修改不存在订单失败       |                       order_id 不存在                        |                   返回 404，提示订单不存在                   | 与预期一致 | 通过 |
| TC030    | 订单模块 | /orders/{order_id} |   PUT    |      非法订单状态修改失败      |                       Body：status=abc                       |                 返回 400，提示订单状态不合法                 | 与预期一致 | 通过 |
| TC031    | 订单模块 | /orders/{order_id} |   PUT    |        不传修改字段失败        |                          Body 为空                           |               返回 400，提示没有需要修改的字段               | 与预期一致 | 通过 |
| TC032    | 订单模块 | /orders/{order_id} |  DELETE  |       管理员删除订单成功       |             Header：X-Token=admin；order_id 存在             |        返回 200，订单删除成功，orders 表对应记录删除         | 与预期一致 | 通过 |
| TC033    | 订单模块 | /orders/{order_id} |  DELETE  |      普通用户删除订单失败      |           Header：X-Token=testuser；order_id 存在            |                    返回 403，提示权限不足                    | 与预期一致 | 通过 |
| TC034    | 订单模块 | /orders/{order_id} |  DELETE  |       删除不存在订单失败       |            Header：X-Token=admin；order_id 不存在            |                   返回 404，提示订单不存在                   | 与预期一致 | 通过 |
| TC035    | 统计模块 |   /stats/quarter   |   GET    |       管理员查看季度统计       |               Header：X-Token=admin；year=2026               |            返回 200，返回 Q1-Q4 订单数量和销售额             | 与预期一致 | 通过 |
| TC036    | 统计模块 |   /stats/quarter   |   GET    |    普通用户查看季度统计失败    |             Header：X-Token=testuser；year=2026              |                    返回 403，提示权限不足                    | 与预期一致 | 通过 |
| TC037    | 统计模块 |   /stats/quarter   |   GET    |     未登录查看季度统计失败     |                   不传 X-Token；year=2026                    |                     返回 401，提示未登录                     | 与预期一致 | 通过 |
| TC038    | 统计模块 |    /stats/month    |   GET    |     管理员查看全年月份统计     |               Header：X-Token=admin；year=2026               |            返回 200，返回 1-12 月订单数量和销售额            | 与预期一致 | 通过 |
| TC039    | 统计模块 |    /stats/month    |   GET    |    普通用户查看月份统计失败    |             Header：X-Token=testuser；year=2026              |                    返回 403，提示权限不足                    | 与预期一致 | 通过 |
| TC040    | 统计模块 |    /stats/month    |   GET    |     未登录查看月份统计失败     |                   不传 X-Token；year=2026                    |                     返回 401，提示未登录                     | 与预期一致 | 通过 |

---

## 八、重点接口请求示例

### 1. 登录接口

```http
POST /login
```

请求体：

```json
{
  "username": "admin",
  "password": "123456"
}
```

预期响应：

```json
{
  "message": "登录成功",
  "token": "admin",
  "username": "admin",
  "role": "admin"
}
```

------

### 2. 添加商品接口

```http
POST /products
```

请求头：

```text
X-Token: admin
```

请求体：

```json
{
  "name": "测试商品",
  "price": 99.99,
  "stock": 20
}
```

预期响应：

```json
{
  "message": "商品添加成功",
  "product_id": 1
}
```

------

### 3. 创建订单接口

```http
POST /orders
```

请求头：

```text
X-Token: admin
```

请求体：

```json
{
  "username": "admin",
  "product_id": 1,
  "quantity": 1,
  "order_date": "2026-06-06"
}
```

预期响应：

```json
{
  "message": "订单创建成功",
  "order_id": 1,
  "total_amount": 99.99,
  "status": "pending"
}
```

------

### 4. 修改订单接口

```http
PUT /orders/1
```

请求头：

```text
X-Token: admin
```

请求体：

```json
{
  "status": "paid"
}
```

预期响应：

```json
{
  "message": "订单修改成功"
}
```

------

### 5. 查询季度统计接口

```http
GET /stats/quarter?year=2026
```

请求头：

```text
X-Token: admin
```

预期响应：

```json
[
  {
    "quarter": "Q1",
    "order_count": 0,
    "total_sales": 0
  },
  {
    "quarter": "Q2",
    "order_count": 3,
    "total_sales": 299.97
  },
  {
    "quarter": "Q3",
    "order_count": 0,
    "total_sales": 0
  },
  {
    "quarter": "Q4",
    "order_count": 0,
    "total_sales": 0
  }
]
```

------

## 九、数据库验证 SQL

### 1. 查看用户表

```sql
SELECT * FROM users;
```

### 2. 查看商品表

```sql
SELECT * FROM products;
```

### 3. 查看订单表

```sql
SELECT * FROM orders ORDER BY id DESC;
```

### 4. 验证商品是否新增

```sql
SELECT * FROM products WHERE name = '测试商品';
```

### 5. 验证订单是否创建

```sql
SELECT * FROM orders ORDER BY id DESC;
```

### 6. 验证商品库存是否扣减

```sql
SELECT id, name, stock FROM products WHERE id = 商品ID;
```

### 7. 验证订单状态是否修改

```sql
SELECT id, status FROM orders WHERE id = 订单ID;
```

### 8. 验证订单金额是否重新计算

```sql
SELECT id, quantity, total_amount FROM orders WHERE id = 订单ID;
```

### 9. 验证订单是否删除

```sql
SELECT * FROM orders WHERE id = 订单ID;
```

### 10. 验证季度统计结果

```sql
SELECT 
    QUARTER(order_date) AS quarter,
    COUNT(*) AS order_count,
    SUM(total_amount) AS total_sales
FROM orders
WHERE YEAR(order_date) = 2026
GROUP BY QUARTER(order_date)
ORDER BY quarter;
```

### 11. 验证全年月份统计结果

```sql
SELECT 
    MONTH(order_date) AS month,
    COUNT(*) AS order_count,
    SUM(total_amount) AS total_sales
FROM orders
WHERE YEAR(order_date) = 2026
GROUP BY MONTH(order_date)
ORDER BY month;
```

------

## 十、测试执行结论

本次接口测试覆盖用户、商品、订单、权限、统计分析等核心业务接口，共设计 40 条接口测试用例，覆盖正常流程、异常流程、权限控制和数据一致性验证场景。

测试结果表明：

1. 用户注册、登录接口功能正常；
2. 管理员与普通用户权限控制符合预期；
3. 商品新增、查询接口功能正常；
4. 订单创建、查询、修改、删除流程完整可用；
5. 库存扣减、订单状态更新、订单删除等操作能够正确反映到 MySQL 数据库中；
6. 季度统计和全年月份统计结果与数据库 SQL 查询结果一致；
7. 系统能够对未登录、权限不足、库存不足、订单不存在、非法状态等异常场景给出合理提示。

