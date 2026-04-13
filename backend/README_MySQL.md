# MySQL 数据库重构说明

当前后端已经调整为以 MySQL 作为默认数据库运行。

## 默认连接

`backend/.env` 和 `backend/.env.example` 现在默认使用：

```env
DATABASE_URL=mysql+pymysql://root:password@127.0.0.1:3306/attention_management
```

请按你的本地 MySQL 账号、密码和库名改掉这串连接。

## 初始化 MySQL 表结构

在项目根目录执行：

```powershell
.\venv\Scripts\python.exe backend\scripts\init_mysql.py
```

这个脚本会：

- 检查 MySQL 连接是否可用
- 使用当前 SQLAlchemy 模型自动建表

## 从现有 SQLite 导入数据到 MySQL

如果你想把当前 `backend/test.db` 的数据迁过去，可以执行：

```powershell
.\venv\Scripts\python.exe backend\scripts\migrate_sqlite_to_mysql.py --mysql-url "mysql+pymysql://root:password@127.0.0.1:3306/attention_management"
```

可选参数：

- `--sqlite-path`：指定 SQLite 文件，默认是 `backend/test.db`
- `--skip-reset`：导入前不清空 MySQL 现有表数据

## 启动后端

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

建议在 `backend` 目录下执行，或者保持当前项目已有启动方式不变。

## 当前重构结果

- 默认数据库从 SQLite 切换为 MySQL
- 应用启动时会先检查数据库连接，再执行建表
- 新增 SQLite -> MySQL 的本地迁移脚本
- 保留 SQLite 兼容逻辑，避免现有测试直接失效
