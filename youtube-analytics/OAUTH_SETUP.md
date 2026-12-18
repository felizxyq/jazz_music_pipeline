# Google Cloud OAuth 2.0 配置指南（5 分钟一次性完成）

只需在本地做一次，拿到 `REFRESH_TOKEN` 后放进 GitHub Secrets，后续云端自动续期，不需要再登录。

---

## 第 1 步：创建 Google Cloud 项目并开启 API

1. 打开 [Google Cloud Console](https://console.cloud.google.com/)，用**管理你 YouTube 频道的 Google 账号**登录。
2. 顶部点击项目下拉框 → **新建项目 (New Project)**，命名例如 `youtube-channel-analytics`，点击创建并切换到该项目。
3. 左侧菜单进入 **API 和服务 → 库 (APIs & Services → Library)**，分别搜索并点击 **启用 (Enable)** 以下两个 API：
   - **YouTube Data API v3**
   - **YouTube Analytics API**

---

## 第 2 步：配置 OAuth 同意屏幕（关键：避免 7 天过期）

1. 左侧菜单进入 **Google Auth Platform（或 API 和服务 → OAuth 同意屏幕）**。
2. 选择用户类型：**外部 (External)** → 填写应用名称（如 `YT Analytics Bot`）和你的邮箱 → 保存。
3. 进入 **数据访问 / 范围 (Scopes)**，添加以下两个只读权限：
   - `https://www.googleapis.com/auth/youtube.readonly`
   - `https://www.googleapis.com/auth/yt-analytics.readonly`
   > 如果未来想加自动上传视频功能，再补加 `https://www.googleapis.com/auth/youtube.upload`。
4. 进入 **目标群体 (Audience)**：
   - 先在 **测试用户 (Test users)** 里添加你自己的 Google 邮箱。
   - **强烈建议**：点击 **发布应用 (Publish App)** 把状态从 `Testing` 切到 `In Production`（仅自己用，不需要提交 Google 审核；切到 Production 后 `refresh_token` 不会 7 天失效。登录时浏览器会提示「Google 尚未验证此应用」，点 **高级 → 继续前往** 即可）。

---

## 第 3 步：创建桌面端 OAuth 客户端并下载 JSON

1. 左侧菜单进入 **客户端 (Clients) / 凭据 (Credentials)** → 点击 **创建凭据 → OAuth 客户端 ID**。
2. 应用类型选择：**桌面应用 (Desktop app)**，命名例如 `local-cli` → 创建。
3. 点击下载 JSON，把文件重命名为 `client_secret.json`，放到本项目的根目录（`.gitignore` 已忽略它，不会被 git 提交）。

---

## 第 4 步：本地运行一次获取 `REFRESH_TOKEN`

```bash
pip install -r requirements.txt
python3 scripts/auth_init.py --client-secret client_secret.json
```

1. 浏览器会自动弹出 Google 授权页面，选择你的 **YouTube 频道对应的账号/品牌账号**，点击允许。
2. 终端会输出：
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
3. 把这 3 个值填到 GitHub 私有仓库的 **Settings → Secrets and variables → Actions** 中即可。
