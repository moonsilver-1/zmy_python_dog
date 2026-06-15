# 🐾 MoodPaws — 小狗陪你写心情日记

> 一个基于 Python 的治愈系心情日记与虚拟小狗互动系统

## ✨ 功能特点

- **心情记录**：选择主心情和副心情，记录每一天的情绪
- **生活事件**：内置 100+ 生活事件标签（运动、娱乐、学习、社交等）
- **日记书写**：自由书写每日感悟
- **小狗互动**：虚拟宠物小狗「Moon」陪你写日记，可以摸、喂、散步、聊天、哄睡、洗澡
- **智能回应**：根据心情、事件、时间生成小狗的个性化温暖回应
- **昼夜主题**：自动根据系统时间切换清晨/白天/黄昏/夜晚四套主题
- **历史回顾**：搜索、筛选、查看、删除历史日记
- **心情统计**：心情趋势图、压力趋势图、事件排行、亲密度变化
- **月度小报**：自动生成本月心情总结
- **本地存档**：所有数据使用 SQLite 本地存储，不依赖网络
- **数据导入导出**：支持存档文件的导出和导入

## 🛠 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.10+ | 主语言 |
| uv | 项目管理与依赖管理 |
| CustomTkinter | GUI 界面 |
| SQLite | 本地数据库 |
| matplotlib | 统计图表 |
| pandas | 数据分析 |
| Pillow | 图片处理 |
| reportlab | PDF 报告生成 |

## 📁 项目结构

```
moodpaws/
├── pyproject.toml          # 项目配置与依赖
├── README.md
├── .gitignore
├── data/
│   └── moodpaws.db         # SQLite 数据库（自动创建）
├── assets/
│   ├── dogs/               # 小狗状态图片
│   │   ├── dog_happy.png
│   │   ├── dog_calm.png
│   │   ├── dog_worried.png
│   │   ├── dog_sleepy.png
│   │   ├── dog_pet.png
│   │   ├── dog_eating.png
│   │   ├── dog_walking.png
│   │   ├── dog_chatting.png
│   │   ├── dog_excited.png
│   │   ├── dog_relaxing.png
│   │   ├── dog_sitting.png
│   │   └── dog_sleeping.png
│   ├── icons/              # 心情/事件图标（待替换）
│   └── backgrounds/        # 场景背景图
│       ├── bg_morning.png
│       ├── bg_daytime.png
│       ├── bg_dusk.png
│       └── bg_night.png
└── src/
    └── moodpaws/
        ├── __init__.py
        ├── app.py           # 主应用入口
        ├── database.py      # SQLite 数据库操作
        ├── theme.py         # 昼夜主题系统
        ├── mood_library.py  # 心情定义库
        ├── event_library.py # 事件定义库
        ├── dog_engine.py    # 小狗回应引擎
        ├── charts.py        # matplotlib 统计图表
        ├── report.py        # 月度小报生成
        └── pages/
            ├── __init__.py
            ├── home_page.py     # 首页：今日心情
            ├── dog_page.py      # 小狗小窝页
            ├── diary_page.py    # 历史日记页
            ├── stats_page.py    # 心情统计页
            └── settings_page.py # 设置页
```

## 🚀 安装和运行

### 1. 安装 uv

```bash
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 或使用 pip
pip install uv
```

### 2. 初始化项目

```bash
cd moodpaws
uv sync
```

### 3. 运行

```bash
# 方式一：使用入口命令
uv run moodpaws

# 方式二：使用模块方式
uv run python -m moodpaws.app
```

## 📖 使用说明

### 首页 · 今日心情
- 查看当前时间段问候语和小狗状态
- 选择今天的主心情（必选）
- 勾选副心情和今日事件（可选）
- 写一段日记（可选）
- 点击保存，小狗会生成个性化回应

### 小狗小窝
- 查看小狗的亲密度、快乐值、饱食度、体力值、清洁度
- 通过互动按钮和小狗玩耍：
  - 🤗 摸摸小狗
  - 🍖 喂小狗
  - 🚶 带小狗散步
  - 💬 和小狗聊天
  - 💤 让小狗睡觉

### 历史日记
- 按日期倒序浏览所有日记
- 支持关键词搜索和心情筛选
- 点击日记查看完整内容
- 可删除单条日记

### 心情统计
- 近 7 天心情趋势折线图
- 近 30 天压力趋势图
- 本月心情分布柱状图
- 事件出现次数 Top 10
- 小狗亲密度变化曲线
- 总记录天数、连续记录天数
- 本月心情总结

### 设置
- 修改用户名和小狗名字
- 选择主题模式（跟随时间/固定主题）
- 开启/关闭夜晚提醒
- 导出/导入存档文件
- 清空全部数据

## 📸 截图

> *(待补充：运行后截图)*

## 🔮 后续可扩展功能

- [ ] 添加心情日记标签系统
- [ ] 年度心情报告生成
- [ ] 自定义小狗外观
- [ ] 成就系统（连续打卡、特殊事件）
- [ ] 更多小狗互动动作
- [ ] 日记模板
- [ ] 天气记录
- [ ] 数据云同步（可选）
- [ ] 打包为 exe 独立应用

## 📦 打包成 exe 建议

```bash
# 安装 PyInstaller
uv add --dev pyinstaller

# 打包
uv run pyinstaller --name MoodPaws --windowed --onedir src/moodpaws/app.py

# 带图标
uv run pyinstaller --name MoodPaws --windowed --icon=assets/icons/app.ico src/moodpaws/app.py
```

打包后记得将 `assets/` 和 `data/` 目录复制到 exe 同级目录。

## 📝 课程答辩介绍

> 本项目设计并实现了一个基于 Python GUI 的心情日记与虚拟小狗互动系统。系统支持用户记录每日心情、选择生活事件、填写日记内容，并通过内置事件库和情绪反馈规则生成个性化小狗回应。同时，系统使用 SQLite 实现本地存档，保存历史日记和虚拟小狗状态，并通过数据可视化展示用户心情变化趋势。系统还基于本地实时时间实现清晨、白天、黄昏和夜晚主题切换，使心情日记不再是静态记录工具，而是具备时间氛围感和陪伴感的桌面应用。

## License

MIT
