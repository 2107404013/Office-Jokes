# 办公室段子生成器 🫠

输入一个主题，生成三个让打工人会心一笑的办公室段子。

## 快速开始

```bash
pip install -r requirements.txt
python app.py
```

打开 http://127.0.0.1:5000

## AI 模式

设置环境变量 `ANTHROPIC_API_KEY` 即可启用 Claude API 智能生成：

```bash
export ANTHROPIC_API_KEY=your_api_key
python app.py
```

不设置 API Key 时会使用内置段子库（30 个预设段子 + 通用模板）。

## 项目结构

```
├── app.py              # Flask 后端
├── templates/
│   └── index.html      # 前端页面
├── static/
│   ├── style.css       # 样式
│   └── script.js       # 交互逻辑
└── requirements.txt
```
