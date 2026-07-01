# Kindle Service

家庭内网使用的极简图书上传、下载服务。文件直接保存在项目的 `books/` 目录。

## 启动

```bash
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8888
```

- 本机网页：<http://localhost:8888>
- Swagger API：<http://localhost:8888/docs>
- 同一网络的其他设备：`http://<这台电脑的局域网 IP>:8888`

macOS 可在“系统设置 → 网络”查看局域网 IP。首次运行时请允许 Python 接受传入网络连接；路由器若启用了 AP 隔离，设备间将无法互访。

## 测试

```bash
uv run pytest
```
