# SB Monitor Dashboard

## 项目简介

SB Monitor Dashboard 是一个用于监控 Service Bulletin (SB，服务通告) 执行情况的 Web 数据看板。该项目从 SB_Monitor 项目的数据文件夹读取数据，通过可视化界面展示 SB 的完成进度、到期预警等信息，帮助航空公司和维修团队及时掌握 SB 执行状态。

### 核心功能

- **总体统计概览**：展示当前监控的 SB 总数、机型总数、完成情况统计
- **SB 详情列表**：显示每个 SB 的完成度、监控机型数、即将到期数量
- **智能到期预警**：可配置阈值和类型，筛选即将到期的飞机
- **公司维度统计**：按航空公司统计 SB 完成情况
- **可视化图表**：完成率分布图、类别分布饼图等

## 技术栈

- **后端框架**：Flask 3.0.0
- **数据处理**：Pandas 2.1.4 + OpenPyXL 3.1.2
- **可视化**：Plotly 5.18.0
- **前端**：Bootstrap 5 + jQuery
- **数值计算**：NumPy 1.26.2

## 项目结构

```
SB_Monitor_Dashboard/
├── app.py                  # Flask 应用主文件
├── data_loader.py          # 数据加载和处理模块
├── start.py                # 应用启动脚本（自动检测虚拟环境）
├── start.bat               # Windows 快速启动脚本
├── explore_data.py         # 数据探索脚本
├── requirements.txt        # Python 依赖列表
├── templates/              # HTML 模板文件夹
│   └── index.html          # 主页面模板
├── static/                 # 静态资源文件夹
│   ├── css/                # 样式文件
│   └── js/                 # JavaScript 文件
└── README.md               # 项目说明文档
```

## 快速开始

### 1. 环境准备

确保已安装 Python 3.8 或更高版本：

```bash
python --version
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

或使用虚拟环境（推荐）：

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置数据源

项目使用的数据文件夹位于：`D:\Code\SB_Monitor\data`

需要确保该文件夹下包含以下文件：
- `C909紧急重要类SB-20260225v2.xlsx` - SB 主文件
- `SB_One_Time/*.xlsx` - SB 详细数据文件

> **注意**：本项目需要与 [SB_Monitor](https://github.com/MiserableKnight/SB_Monitor) 主项目配合使用，数据文件夹由主项目生成和维护。

### 4. 启动应用

#### Windows 系统

双击运行 `start.bat` 或在命令行执行：

```bash
python start.py
```

#### Linux/Mac 系统

```bash
python3 start.py
```

#### 手动启动（需在虚拟环境中）

```bash
# Windows
.venv\Scripts\python app.py

# Linux/Mac
.venv/bin/python app.py
```

### 5. 访问应用

启动成功后，在浏览器中访问：

```
http://localhost:5001
```

## 使用指南

### 到期预警配置

在主页面可以设置以下参数：

- **到期阈值**：剩余百分比（1-100），默认 10%
  - 例如：设置为 10%，表示显示剩余期限在 10% 以内的飞机
- **类型筛选**：
  - `ALL` - 显示所有类型
  - `FH` - 仅显示飞行小时（Flight Hours）
  - `FC` - 仅显示飞行循环（Flight Cycles）
  - `MO` - 仅显示月数（Months）

### 数据刷新

当前版本需要手动刷新浏览器页面来更新数据。如需自动刷新功能，可联系开发者添加。

## API 接口

### 获取总体统计

```
GET /api/stats/total
```

**响应示例**：

```json
{
  "success": true,
  "data": {
    "总SB数": 15,
    "监控机型总数": 120,
    "已完成总数": 45,
    "即将到期总数": 12,
    "已过期总数": 3,
    "未开始总数": 60,
    "平均完成率": 37.5
  }
}
```

### 获取 SB 汇总

```
GET /api/stats/summary
```

**响应示例**：

```json
{
  "success": true,
  "data": [
    {
      "SB序号": 1,
      "SB编号": "SB2024-001",
      "SB名称": "水平安定面后梁检查",
      "类别": "紧急",
      "完成期限": "9000FH（以2016年4月7日为起点）",
      "监控机型数": 8,
      "已完成": 2,
      "即将到期": 3,
      "已过期": 1,
      "未开始": 2,
      "完成率": 25.0
    }
  ]
}
```

### 获取即将到期飞机

```
GET /api/stats/soon-due?threshold=10&type=ALL
```

**参数**：
- `threshold`：到期阈值百分比（可选，默认 10）
- `type`：筛选类型（可选，默认 ALL，可选值：FH、FC、MO）

### 获取公司统计

```
GET /api/stats/company
```

**响应示例**：

```json
{
  "success": true,
  "data": {
    "航空公司A": {
      "total": 15,
      "completed": 5,
      "pending": 10,
      "data": [...]
    }
  }
}
```

### 获取配置信息

```
GET /api/config
```

## 开发说明

### 数据加载器

`data_loader.py` 中的 `SBDataLoader` 类负责加载和处理数据，主要方法：

- `get_total_stats()` - 获取总体统计
- `get_sb_summary()` - 获取 SB 汇总信息
- `get_soon_due_aircraft()` - 获取即将到期飞机
- `get_company_summary()` - 获取公司汇总信息

### 扩展开发

如需添加新功能：

1. 在 `data_loader.py` 中添加数据处理方法
2. 在 `app.py` 中添加对应的 API 路由
3. 在 `templates/index.html` 中添加前端界面

## 常见问题

### Q: 启动时提示找不到虚拟环境？

**A**: 请先创建虚拟环境并安装依赖：

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### Q: 页面显示数据为空？

**A**: 请检查数据文件夹路径是否正确，并确保数据文件存在：

```
D:\Code\SB_Monitor\data\C909紧急重要类SB-20260225v2.xlsx
D:\Code\SB_Monitor\data\SB_One_Time\*.xlsx
```

### Q: 如何修改数据文件夹路径？

**A**: 编辑 `app.py` 中的 `get_data_loader()` 函数：

```python
data_folder = project_root / "your_custom_data_path"
```

## 相关项目

- **[SB_Monitor](https://github.com/MiserableKnight/SB_Monitor)** - SB 数据处理主项目
  - 处理原始飞行数据
  - 计算 SB 执行进度
  - 生成数据文件供本 Dashboard 使用

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。

---

**最后更新**：2026-03-09
