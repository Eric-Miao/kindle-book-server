# Kindle Service

家庭内网使用的极简图书上传、下载服务。文件直接保存在项目的 `books/` 目录。

![Kindle Books 网页界面](docs/kindle-books-ui.png)

首页的图书列表由服务端直接渲染，不依赖 JavaScript；旧款 Kindle 浏览器即使不支持现代 JavaScript，也可以查看列表并直接下载。现代浏览器仍提供拖放上传、传输进度和完成通知。

## Docker Compose 长期运行

```bash
docker compose up -d --build
```

- 本机网页：<http://localhost:8888>
- Swagger API：<http://localhost:8888/docs>
- 健康检查：<http://localhost:8888/api/health>
- 同一网络的其他设备：`http://<这台电脑的局域网 IP>:8888`

macOS 可在“系统设置 → 网络”查看局域网 IP。首次运行时请允许 Python 接受传入网络连接；路由器若启用了 AP 隔离，设备间将无法互访。

图书通过 `./books:/app/books` 挂载，删除或重建容器不会删除图书。服务采用 `restart: unless-stopped`，Docker 启动后会自动恢复运行。

常用管理命令：

```bash
docker compose ps
docker compose logs -f
docker compose restart
docker compose down
```

更新代码后重新构建：

```bash
docker compose up -d --build
```

上传文件默认限制为 1024 MB。修改 `compose.yaml` 中的 `MAX_UPLOAD_SIZE_MB` 后重新创建容器：

```bash
docker compose up -d --force-recreate
```

## 本地开发

```bash
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8888
```

## 测试

```bash
uv run pytest
```
