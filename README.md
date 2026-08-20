# api-test-framework

从 0 到 1 搭建的 **Python + Pytest 接口自动化测试框架**（参考 B 站经典教程模式），包含一个自建的 FastAPI 被测服务（网络工具 API，与 ipcheck 项目同主题）。

## 框架结构

```
api-test-framework/
├── app/                      # 被测服务（FastAPI）
│   └── main.py               #   登录 / IP 校验 / 子网计算 / 鉴权
├── common/                   # 框架封装层
│   └── request_util.py       #   统一请求封装（GET/POST/状态码断言/token）
├── testcases/                # 测试用例
│   ├── test_auth_api.py      #   登录接口测试（参数化）
│   ├── test_ip_api.py        #   IP/子网接口测试（YAML 数据驱动）
│   └── data/ip_cases.yaml    #   数据驱动用例数据
├── conftest.py               # fixtures：session 级启动服务 / 请求实例 / 登录 token
├── pytest.ini                # pytest 配置（testpaths + HTML 报告）
└── .github/workflows/test.yml  # CI：push 自动启动服务并回归
```

## 覆盖的核心能力

- **统一请求封装**：`RequestUtil` 封装 requests，内置状态码断言与友好报错
- **fixture 管理**：session 级启动 uvicorn 服务、共享请求实例、登录 token
- **参数化**：`@pytest.mark.parametrize` 跑多组数据
- **YAML 数据驱动**：用例数据与代码分离，加用例不改代码
- **接口关联**：登录拿 token → `client.set_token()` → 后续鉴权接口复用
- **异常路径**：无 token 401、非法 IP/前缀 400
- **测试报告**：pytest-html 自动生成 `report.html`

## 本地运行

```powershell
pip install -r requirements.txt
python -m pytest          # 自动启动服务并跑全部用例
```

## CI/CD

GitHub Actions 每次 push 自动安装依赖、启动服务、跑全部用例，全绿才代表可合入。