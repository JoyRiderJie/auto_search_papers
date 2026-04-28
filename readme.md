# 论文开源代码检索工具 (命令行版)
一个检索学术论文 + 匹配GitHub开源代码的命令行工具，基于**DBLP论文库** + **GitHub API**开发，支持批量检索、多条件筛选、格式化报告导出。

---

## 📋 环境依赖
1.  Python 3.7 及以上版本
2.  安装核心依赖库：
```bash
pip install pandas requests
```
3.  **GitHub Access Token（必填）**：用于调用GitHub API检索代码仓库

---


## 配置GitHub Token
在代码中找到 `GITHUB_TOKEN` 变量，替换为你的个人令牌：
1.  获取令牌：GitHub → Settings → Developer settings → Personal access tokens
2.  权限：勾选 `public_repo` 即可
3.  替换：`GITHUB_TOKEN = "你的令牌"`

## 🚀 快速开始
### 1. 项目目录结构
先创建固定目录结构（`txt`文件夹需手动新建, 或者直接使用参数）：
```
项目根目录/
├── paper.py    # 主程序文件
└── txt/               # 配置文件夹（必须创建）
    ├── keywords.txt   # 关键词配置文件
    └── venues.txt     # 会议/期刊配置文件
```

### 2. 配置文件（txt模式，推荐）
- `txt/keywords.txt`：**每行一个关键词**
  ```
  Backdoor Attack
  Adversarial Attack
  ```
- `txt/venues.txt`：**每行一个会议/期刊**
  ```
  CVPR
  TIFS
  TDSC
  ```


### 3. 运行程序
```bash
python paper.py
```

---

## 🛠️ 命令行参数说明
| 完整参数   | 简写 | 类型   | 默认值 | 说明                     |
| ---------- | ---- | ------ | ------ | ------------------------ |
| --keywords | -k   | 字符串 | None   | 搜索关键词 |
| --venues   | -v   | 字符串 | None   | 目标会议/期刊，多个用逗号分隔 |
| --start    | -s   | 整数   | 2025   | 论文检索起始年份         |
| --end      | -e   | 整数   | 2026   | 论文检索结束年份         |
| --output_dir | -o | 字符串 | ./results | 输出文件夹路径 |

> **优先级**：命令行传参 > 本地txt文件（传参后会忽略对应txt配置）

---

## ⚠️ 重要注意事项
1.  **API频率限制**：工具已内置`2~2.5秒`随机延迟，**请勿修改**，避免GitHub API封禁
2.  **配置校验**：若关键词/会议为空，程序会自动终止并提示错误
3.  **年份规则**：起始年份 ≤ 结束年份，否则无检索结果
