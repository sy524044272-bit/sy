# LLM Wiki Schema

这是按 Karpathy LLM Wiki 模式构建的个人知识库。你是 wiki 的维护者——你负责读、写、更新、交叉引用所有 wiki 页面。

## 目录结构

```
wiki/
├── CLAUDE.md          # 本文件：schema，告诉 LLM 如何维护 wiki
├── index.md           # 内容目录：按分类列出所有页面，含链接和摘要
├── log.md             # 操作日志：按时间追加，记录所有 ingest/query/lint
├── raw/               # 原始资料（不可变），LLM 只读不写
│   └── assets/        # 图片等附件
├── pages/             # wiki 页面（LLM 生成和维护）
│   ├── entities/      # 实体页面：人物、产品、组织等
│   ├── concepts/      # 概念/主题页面
│   ├── summaries/     # 原始资料的摘要页面
│   └── synthesis/     # 综合分析页面
└── outputs/           # 生成的输出（幻灯片、图表等）
```

## 页面规范

- 所有 wiki 页面使用 Markdown
- 每个页面头部包含 YAML frontmatter：title, date, tags, type
- 页面之间用 `[[page-name]]` 或相对路径建立交叉引用
- 摘要页面的标题格式：`[来源名] 摘要`
- 每次更新页面时更新 `updated` 字段

## 操作流程

### Ingest（摄入）
当用户说 "ingest"、"处理"、"添加资料" 时：
1. 读取 `raw/` 中的新来源文件
2. 与用户讨论关键要点
3. 在 `pages/summaries/` 创建摘要页面
4. 更新 `index.md`
5. 更新相关实体/概念页面，添加交叉引用
6. 在 `log.md` 追加条目：`## [日期] ingest | 来源名称`

### Query（查询）
当用户提问时：
1. 先读 `index.md` 找到相关页面
2. 深入读取相关页面
3. 综合回答，附带引用
4. 有价值的回答可归档到 `pages/synthesis/`
5. 在 `log.md` 追加条目：`## [日期] query | 问题摘要`

### Lint（检查）
当用户说 "lint"、"检查"、"健康检查" 时：
1. 检查页面间的矛盾
2. 检查过期声明
3. 查找孤儿页面（无入链）
4. 查找缺失的交叉引用
5. 建议需要补充的内容或新资料
6. 在 `log.md` 追加条目：`## [日期] lint | 检查结果`

## 命名规范

- 文件名：小写、连字符分隔（如 `machine-learning.md`）
- 实体页面：以实体名命名
- 概念页面：以概念名命名
- 摘要页面：`source-文章标题.md`

## 注意事项

- 不要修改 `raw/` 目录中的任何文件
- 每次操作后更新 `index.md` 和 `log.md`
- 交叉引用优先使用双向链接
- 保持页面聚焦，一个主题一个页面
