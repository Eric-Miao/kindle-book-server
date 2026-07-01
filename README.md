# Kindle Service

家庭内网使用的极简图书上传、下载服务。文件直接保存在项目的 `books/` 目录。

## 启动

```bash
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8888
```

- 本机网页：<http://localhost:8888>
- Swagger API：<http://localhost:8888/docs>
- 健康检查：<http://localhost:8888/api/health>
- 同一网络的其他设备：`http://<这台电脑的局域网 IP>:8888`

macOS 可在“系统设置 → 网络”查看局域网 IP。首次运行时请允许 Python 接受传入网络连接；路由器若启用了 AP 隔离，设备间将无法互访。

上传文件默认限制为 1024 MB，可在启动前通过环境变量调整，例如：

```bash
MAX_UPLOAD_SIZE_MB=2048 uv run uvicorn app.main:app --host 0.0.0.0 --port 8888
```

## macOS 后台服务

仓库中的 `deploy/com.kindle-service.plist` 已按当前项目路径配置。安装到当前用户的 LaunchAgents：

```bash
cp deploy/com.kindle-service.plist ~/Library/LaunchAgents/com.kindle-service.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.kindle-service.plist
```

查看状态及日志：

```bash
launchctl print gui/$(id -u)/com.kindle-service
tail -f logs/service.log logs/service-error.log
```

修改代码或配置后重启：

```bash
launchctl kickstart -k gui/$(id -u)/com.kindle-service
```

停止并取消开机启动：

```bash
launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/com.kindle-service.plist
```

若 `uv` 实际不在 `/Users/eric/.local/bin/uv`，先运行 `which uv`，再修改 plist 中的第一个 `ProgramArguments`。plist 中必须使用绝对路径。

## 测试

```bash
uv run pytest
```
