# Git 同步与协作工作流

本文档记录本仓库（Fork 自官方仓库）的 Git 配置与日常同步流程，避免个人改动与官方更新互相干扰。

## 仓库与远程

| Remote | 地址 | 用途 |
| --- | --- | --- |
| `origin` | https://github.com/wxy0719/FileCodeBox.git | 自己的 Fork，存放个人改动 |
| `upstream` | https://github.com/vastsa/FileCodeBox.git | 官方仓库，只读，用于同步更新 |

分支约定：

- `master`：与官方保持完全一致，不提交任何个人改动
- `feat/uploader-ip`：个人功能分支，所有修改都在此分支进行

本地 Git 身份（仅本仓库生效）：

```bash
user.name  = wxy0719
user.email = 33924704+wxy0719@users.noreply.github.com
```

查看当前配置：

```bash
git remote -v
git branch -vv
git config --local --list | grep user
```

## 一次性初始化（已完成，备查）

```bash
# 1. 将原指向官方的 origin 改名为 upstream
git remote rename origin upstream

# 2. 添加自己的 Fork 作为 origin
git remote add origin https://github.com/wxy0719/FileCodeBox.git

# 3. 创建并切换到功能分支
git checkout -b feat/uploader-ip

# 4. 首次推送分支并建立跟踪
git push -u origin feat/uploader-ip
```

## 日常开发

在 `feat/uploader-ip` 分支上修改、提交、推送：

```bash
git add <文件>
git commit -m "说明"
git push
```

## 同步官方更新

官方仓库有新提交后，依次执行：

```bash
# 1. 拉取官方最新提交（只更新 upstream/master 引用，不动工作区）
git fetch upstream

# 2. 更新本地 master（只允许快进，保证 master 始终是官方的直线历史）
git checkout master
git merge --ff-only upstream/master

# 3. 把 master 推送到自己的 Fork
git push origin master

# 4. 回到功能分支，把个人提交变基到最新 master 之上
git checkout feat/uploader-ip
git rebase master

# 5. rebase 改写了历史，需强制推送功能分支
git push -f origin feat/uploader-ip
```

### rebase 冲突处理

若官方也改了同一文件的同一位置，`git rebase master` 会暂停并提示冲突：

1. 打开冲突文件，按 `<<<<<<<` / `=======` / `>>>>>>>` 标记保留正确内容并删除标记
2. `git add <冲突文件>`
3. `git rebase --continue`
4. 想放弃本次 rebase 回到原状：`git rebase --abort`

注意：只对功能分支强推，永远不要对 `master` 强推。

## 网络问题处理

本机直连 GitHub 偶尔超时/卡住，按情况处理：

### 1. 拉取/克隆慢时临时走镜像

```bash
# 开启镜像替换（之后所有 https://github.com/ 地址自动改走 gh-proxy.com）
git config url."https://gh-proxy.com/https://github.com/".insteadOf "https://github.com/"

# 用完取消
git config --unset url."https://gh-proxy.com/https://github.com/".insteadOf
```

### 2. 推送/拉取偶发连接超时

多为瞬时网络问题，直接重试即可，例如：

```bash
for i in 1 2 3; do git push && break; echo "第 $i 次失败，重试..."; sleep 3; done
```

### 3. gh CLI 登录

```bash
gh auth status          # 查看登录状态
gh auth login --hostname github.com --git-protocol https --web --skip-ssh-key
```

按提示在浏览器打开 https://github.com/login/device 输入一次性码完成授权。若登录时报 `dial tcp ... i/o timeout`，说明授权请求未保存，重新执行登录命令获取新的验证码即可。

## 前端主题改动与版本管理

三个前端主题仓库均已 Fork 到 wxy0719 账号，改动分支均为 `feat/uploader-ip`：

| 主题 | 本地目录 | 自己的 Fork（origin） | 官方仓库（upstream，经镜像） |
| --- | --- | --- | --- |
| 2026 | `/Users/wuxy/ai_project/FileCodeBoxNext` | https://github.com/wxy0719/FileCodeBoxNext.git | https://gh-proxy.com/https://github.com/vastsa/FileCodeBoxNext.git |
| 2024 | `/Users/wuxy/ai_project/FileCodeBoxFronted` | https://github.com/wxy0719/FileCodeBoxFronted.git | https://gh-proxy.com/https://github.com/vastsa/FileCodeBoxFronted.git |
| 2023 | `/Users/wuxy/ai_project/FileCodeBoxFronted2023` | https://github.com/wxy0719/FileCodeBoxFronted2023.git | https://gh-proxy.com/https://github.com/vastsa/FileCodeBoxFronted2023.git |

同步官方前端更新的方式与后端相同（`git fetch upstream` → 更新 master → rebase）。各主题构建命令：

- 2026：`fnm exec --using=24 -- env VITE_BASE=/filebox/themes/2026/ VITE_API_BASE=/filebox pnpm run build`，产物 `dist/` 复制到 `themes/2026/`
- 2024：`fnm exec --using=24 -- env VITE_BASE=/filebox/themes/2024/ VITE_API_BASE_URL_PROD=/filebox VITE_GIT_COMMIT="$(git rev-parse HEAD)" npx --yes pnpm@9.15.9 run build`，产物直接输出到 `../FileCodeBox/themes/2024/`
- 2023：`fnm exec --using=24 -- env VITE_BASE=/filebox/themes/2023/ VITE_API_BASE=/filebox npm run build`，产物 `dist/` 复制到 `themes/2023/`

三套主题按 `/filebox/` 路径前缀构建；FileCodeBox 后端通过环境变量 `PUBLIC_BASE_PATH=/filebox` 适配 setup 页面、PWA manifest、跳转及分享链接，Nginx 需将 `/filebox/` 去掉前缀后转发到后端。

本地修改前端后重新构建主题：

```bash
cd /Users/wuxy/ai_project/FileCodeBoxNext
fnm exec --using=24 -- env VITE_BASE=/themes/2026/ pnpm run build
rm -rf /Users/wuxy/ai_project/FileCodeBox/themes/2026
cp -R dist /Users/wuxy/ai_project/FileCodeBox/themes/2026
```

`themes/` 已被 `.gitignore` 与 `.dockerignore` 忽略，不会进入后端仓库或 Docker 构建上下文。

## 打包自定义 Docker 镜像

后端功能分支代码就绪后，构建时通过 build-arg 指定自定义前端仓库与 commit，使镜像内包含前端改动：

```bash
cd /Users/wuxy/ai_project/FileCodeBox
docker build \
  --build-arg FRONTEND_2026_REPO=https://github.com/wxy0719/FileCodeBoxNext.git \
  --build-arg FRONTEND_2026_REF=<2026 前端功能分支最新 commit> \
  --build-arg FRONTEND_2024_REPO=https://github.com/wxy0719/FileCodeBoxFronted.git \
  --build-arg FRONTEND_2024_REF=<2024 前端功能分支最新 commit> \
  --build-arg FRONTEND_2023_REPO=https://github.com/wxy0719/FileCodeBoxFronted2023.git \
  --build-arg FRONTEND_2023_REF=<2023 前端功能分支最新 commit> \
  -t filecodebox:uploader-ip .
```

说明：

- 各 `FRONTEND_*_REPO` / `FRONTEND_*_REF` 默认官方仓库与固定 commit，不传参时与官方构建一致
- Dockerfile 会自动拉取并构建 2026 / 2024 / 2023 三个主题，构建过程需要访问 GitHub、Docker Hub 与 PyPI；网络慢时可把各 `*_REPO` 换成 `https://gh-proxy.com/https://github.com/wxy0719/<仓库名>.git` 重试
- 前端功能分支每次提交新 commit 后，重新构建镜像时更新对应 `FRONTEND_*_REF` 即可
