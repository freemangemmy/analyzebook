# AnalyzeBook

书籍分析工具 — 自动提取、解析和分析电子书内容。

## 功能

- 📖 支持 EPUB / PDF / MOBI 格式解析
- 📊 自动提取书籍元数据（作者、出版日期、章节结构）
- 🔍 关键词与主题分析
- 📈 阅读统计与可视化
- 🤖 AI 辅助书籍摘要与洞察

## 快速开始

```bash
pip install -r requirements.txt

# 分析一本书
python analyzebook.py --input 书籍.epub --output report.json
```

## 项目结构

```
analyzebook/
├── analyzebook.py        # 主入口
├── parsers/              # 格式解析器
│   ├── epub_parser.py
│   ├── pdf_parser.py
│   └── mobi_parser.py
├── analyzers/            # 分析引擎
│   ├── metadata.py       # 元数据提取
│   ├── keywords.py       # 关键词分析
│   └── summary.py        # AI摘要
├── output/               # 输出报告
├── tests/                # 单元测试
├── requirements.txt
└── README.md
```

## 许可证

MIT
