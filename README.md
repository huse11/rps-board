# 板块 RPS 监测看板

A 股板块 RPS 动量监测 + 五层漏斗选股推荐系统。

## 功能特性

- **板块 RPS 多周期计算**: RPS5/10/20 全量历史回溯 (60 天逐日)，排名变化、连续天数、60 日 ≥95 统计
- **双阈值双层池选股**: 核心池 (RPS≥95) 重胜率 + 弹性备选池 (RPS 90-95) 重弹性，三条件过滤 + 板块分减半
- **五层漏斗推荐**: 大盘环境 → 候选池 → 基本面 → 资金面 → 技术共振，综合评分 100 分
- **数据源降级链**: Tushare → AKShare (腾讯/新浪/同花顺) → BaoStock → 东财手动接口
- **静态 JSON 产出**: `rps_data.json`、`recommendations.json`、`daily_review.json`、`weekly_review.json`
- **前端看板**: 单文件 `index.html` + `render.js`，深色主题、8 大复盘图表化、无构建依赖
- **Android APK**: WebView 套壳，GitHub Releases 自动更新 (`/api/version`)
- **定时任务**: 每日 18:30 自动运行 RPS 计算 + 推荐生成，周五/周日额外生成周度复盘

## 快速开始 (Docker)

### 1. 构建镜像
```bash
docker build -t rps-board .
```

### 2. 启动服务 (docker-compose 推荐)
```bash
docker-compose up -d
```
- Web API: http://localhost:8000
- 静态数据挂载在 `rps-data` volume (`/app/static`)

### 3. 手动运行每日计算 (调试用)
```bash
# 在 web 容器中执行
docker exec rps-board-web python run_daily.py

# 或直接运行单个脚本
docker exec rps-board-web python rps_calc.py
docker exec rps-board-web python recommend.py
```

### 4. 查看日志
```bash
docker-compose logs -f web
docker-compose logs -f cron
```

## 部署到云平台

### Railway / Render / Zeabur / Fly.io
1. Fork 本仓库
2. 在平台创建新服务，关联 GitHub 仓库
3. 选择 Docker 部署 (自动检测 `Dockerfile`)
4. 添加持久化 Volume 挂载 `/app/static` (保存计算产出的 JSON)
5. 暴露端口 8000
6. 设置环境变量 `TZ=Asia/Shanghai`
7. 部署完成后访问分配的域名

### 自建服务器 (VPS)
```bash
# 1. 克隆代码
git clone https://github.com/huse11/rps-board.git
cd rps-board

# 2. 启动
docker-compose up -d

# 3. (可选) 配置反向代理 Nginx + SSL
# 参考 nginx.conf.example
```

## 本地开发

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动 Web 服务
python web_server.py
# 访问 http://localhost:8000

# 手动运行计算
python rps_calc.py
python recommend.py
```

## 目录结构

```
├── web_server.py        # FastAPI Web 服务 (端口 8000)
├── rps_calc.py          # 板块 RPS 计算引擎
├── recommend.py         # 每日推荐 (五层漏斗)
├── recommend_weekly.py  # 周度推荐
├── daily_review.py      # 每日复盘
├── weekly_review.py     # 周度复盘
├── predict.py           # 早期推荐/预测
├── rebound.py           # 超跌反转
├── stock_detail.py      # 个股详情动态 API
├── akshare_adapter.py   # AKShare 数据适配
├── bao_adapter.py       # BaoStock 数据适配
├── sw_industry.py       # 申万行业映射
├── level_hierarchy.py   # 板块层级
├── logutil.py           # 日志工具
├── index.html           # 前端入口
├── render.js            # 前端渲染逻辑
├── static/              # 静态数据目录 (运行时产出 JSON)
├── tests/               # 单元测试 (500+ Python + 81 JS)
├── Dockerfile           # Docker 镜像定义
├── docker-compose.yml   # 编排: web + cron
├── run_daily.py         # 每日定时任务入口
├── requirements.txt     # Python 依赖
└── .dockerignore        # Docker 忽略文件
```

## 核心数据文件 (运行时生成在 `static/`)

| 文件 | 说明 | 更新频率 |
|------|------|----------|
| `rps_data.json` | 板块 RPS 多周期 + 双层池标记 | 每日 18:30 |
| `recommendations.json` | 每日推荐股票 (含核心/备选标签) | 每日 18:30 |
| `daily_review.json` | 每日复盘 (8 大图表数据) | 每日 18:30 |
| `weekly_review.json` | 周度复盘 | 周五/周日 |
| `rps_run_status.json` | 运行状态标记 (供下游校验) | 每次运行 |

## API 端点

| 路径 | 说明 |
|------|------|
| `GET /` | 前端首页 |
| `GET /render.js` | 前端渲染脚本 |
| `GET /static/*.json` | 静态数据文件 (禁止缓存) |
| `GET /api/stock/realtime` | 个股实时行情 |
| `GET /api/stock/kline` | 个股 K 线 + 指标 |
| `GET /api/stock/score/risk/impression/...` | 个股多维分析 |
| `GET /api/version` | 版本信息 (APK 自动更新用) |

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `TZ` | `Asia/Shanghai` | 时区 |
| `PYTHONUNBUFFERED` | `1` | 无缓冲输出 |

## 许可证

MIT License