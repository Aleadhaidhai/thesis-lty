# 面向园区网络设备的智能运维管理系统设计与实现

本仓库用于管理硕士学位论文正稿、自动化 Word/PDF 排版构建校验、仿真原型脚本以及后续工程实现的云端开发环境。

- **云端一键打开开发环境（GitHub Codespaces）**：  
  [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Aleadhaidhai/thesis-lty?quickstart=1)  
  详细操作步骤、中间件连接参数与注意事项请参阅：**[GitHub Codespaces 使用教程](docs/Codespaces使用教程.md)**（创建时请选择 **4 核 16 GB** 规格）。

## 目录结构

| 目录 / 文件 | 用途说明 |
| :--- | :--- |
| `chapters/` | 论文全稿 Markdown 章节源文件（`ch00_front.md`–`ch08_back.md`） |
| `build/` | 论文自动化 Word（原生 OMML 公式）与 PDF 构建脚本及中文字体映射配置 |
| `output/` | 生成的硕士学位论文 `.docx` 与 `.pdf` 正稿 |
| `figures/` | 论文架构图与实验图表生成脚本及 20 张高分辨率 PNG 插图 |
| `experiments/` | 样稿阶段的数值仿真脚本与汇总 JSON |
| `docs/` | [待实测替换数据清单](docs/待实测替换数据清单.md)、[Codespaces 使用教程](docs/Codespaces使用教程.md) |
| `review/` | 模拟盲审评阅报告与待修改清单 |
| `.devcontainer/` 与 `docker-compose.yml` | Java 21 + Maven + Python 3.12 + LibreOffice + Pandoc + 6 大中间件云端容器配置 |

> **重要提醒**：当前论文正稿中的部分模型性能、压测及人工对照指标来自写作样稿阶段的仿真或预设数据；**送审与答辩前，须按 [待实测替换数据清单](docs/待实测替换数据清单.md) 完成真实工程开发、模型训练及实机压测替换。**
