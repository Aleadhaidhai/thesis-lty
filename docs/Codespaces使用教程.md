# GitHub Codespaces 云端开发与运行教程

本教程帮助你在 **不占用本地 Mac 任何硬盘空间与运行资源** 的前提下，通过浏览器一键启动包含 **Java 21、Maven、Python 3.12、LibreOffice、Pandoc 3.14、中文字体及全套中间件（MySQL / Redis / Kafka / TDengine / Elasticsearch / Neo4j）** 的云端开发容器。

---

## 0. 一键启动入口与资源规格选择

- **一键创建快捷链接**：https://codespaces.new/Aleadhaidhai/thesis-lty?quickstart=1
- **推荐手动自选规格入口**（建议首次创建走此入口以确认 16 GB 内存）：
  1. 打开仓库主页：https://github.com/Aleadhaidhai/thesis-lty
  2. 点击绿色 **`<> Code`** 按钮 → 切换到 **`Codespaces`** 标签页
  3. 点击 **`+`** 号旁的 **`...`** → 选择 **`New with options...`**
  4. **Machine type** 务必选择 **4-core（16 GB RAM，32 GB 存储）**，再点击 **`Create codespace`**。

> **为什么不能选默认的 2-core / 8 GB？**  
> 本套环境同时运行 MySQL、Redis、Kafka、TDengine、Elasticsearch、Neo4j 共 6 个后台服务（限额合计约 6.4 GB 内存）以及 Java 21 编译与 IDE 语言服务器，8 GB 内存机器大概率触发 OOM 杀死容器。
>
> **关于免费额度与计费说明**：GitHub 个人免费账号每月赠送固定免费核·时额度（4 核机器每运行 1 小时消耗 4 core-hours；**具体额度与计费单价以 GitHub 当前计费政策为准**）。不用时请在 GitHub Codespaces 管理页或浏览器左下角菜单选择 **`Stop Current Codespace`**（暂停不计核时，仅占存储）或不用后直接 **`Delete`** 释放。

---

## 1. 首次构建说明

- 首次创建 Codespace 时，系统会自动拉取基础镜像、编译安装容器内的 `LibreOffice + Noto CJK/AR PL 字体 + Pandoc 3.14`、拉取 6 个中间件镜像并执行 `.devcontainer/post-create.sh` 安装 Python 包。
- **预计耗时**：首次冷启动约需 **10～20 分钟**；你可以在弹出提示中点击 **`View creation log`** 实时查看构建进度。之后只要未删除该 Codespace，再次开机仅需数十秒。

---

## 2. 环境自检与预期输出

容器就绪进入浏览器 VS Code 后，按 ``Ctrl + ` `` 打开集成终端，确认工具链并执行中间件连通性自检脚本：

```bash
# 查看后置脚本已核对的版本信息，如有需要可手动再查一次
java -version
mvn -v | head -n 1
python3 --version
soffice --version
pandoc --version | head -n 1

# 检查 6 大中间件连通性
bash .devcontainer/check-services.sh
```

若中间件已启动完成，终端将输出类似如下结果：

```text
=== 中间件服务连通性自检 ===
✅ MySQL 8.4 (mysql:3306) 就绪
✅ Redis 7.4 (redis:6379) 就绪
✅ Kafka 3.8 (kafka:9092) 就绪
✅ TDengine 3.3 (tdengine:6041) 就绪
✅ Elasticsearch 8 (elasticsearch:9200) 就绪
✅ Neo4j 5 (neo4j:7474) 就绪

🎉 全部 6 个核心中间件已健康运行。
```

如需查看容器状态与内存占用，可执行：

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

---

## 3. 中间件连接信息一览表

在 Codespaces 容器内部，Java / Python 服务**直接通过服务名（Hostname）通信**，无需填写 `localhost`：

| 中间件 | 容器内主机名 | 端口 | 默认账号 / 密码（仅开发环境） | 典型连接示例 |
| :--- | :--- | :---: | :--- | :--- |
| **MySQL 8.4** | `mysql` | `3306` | `root` / `campus_dev_123`（库名 `campus_aiops`） | `jdbc:mysql://mysql:3306/campus_aiops` |
| **Redis 7.4** | `redis` | `6379` | 无密码 | `redis://redis:6379` |
| **Kafka 3.8 (KRaft)** | `kafka` | `9092` | 无认证 | `kafka:9092` |
| **TDengine 3.3** | `tdengine` | `6030` (原) / `6041` (REST) | `root` / `taosdata` | `http://tdengine:6041` |
| **Elasticsearch 8.19** | `elasticsearch` | `9200` | 无认证（已关闭安全校验） | `http://elasticsearch:9200` |
| **Neo4j 5.26** | `neo4j` | `7474` (HTTP) / `7687` (Bolt) | `neo4j` / `campus_dev_123` | `bolt://neo4j:7687` |

**打开 Neo4j 图数据库网页控制台**：在底部面板切换到 **`PORTS`（端口）** 标签页 → 找到端口 **`7474 (Neo4j Browser)`** → 点击右侧的地球图标（Open in Browser），即可在浏览器中以 `neo4j / campus_dev_123` 登录查看拓扑图谱。

---

## 4. 在云端重新编译与校验论文

如需在云端修改章节后重新生成 Word 与 PDF 正稿：

```bash
python3 build/build_docx.py && python3 build/verify_thesis.py
```

> **重要排版提醒**：Linux 容器内通过 `build/fonts_override_linux.conf` 使用开源字体 `Noto Serif CJK SC / Noto Sans CJK SC / AR PL UKai CN / Liberation` 替代 Windows/macOS 商业字库（宋体/黑体/仿宋/Times New Roman），因此云端渲染生成的 PDF **总页数与断行可能与本地 Mac 版（89 页）存在轻微差异**。最终送审定稿前，请务必在安装有完整中英文字库的 Windows/macOS **Microsoft Word** 中打开生成的 `.docx` 文件做最终页码与版式核验。**如非刻意更新仓库正文输出，切勿随意将 Linux 重编译覆盖后的 `output/` 提交回仓库。**

---

## 5. 常见问题与排查

1. **某个中间件显示 `❌` 或 OOM 退出**：
   ```bash
   docker ps -a
   docker logs <容器名> --tail 100
   docker restart <容器名>
   ```
   若暂时只做论文写作或仅调试采集网关，可先暂停最吃内存的检索与图数据库：
   ```bash
   docker stop $(docker ps -q --filter "name=elasticsearch" --filter "name=neo4j")
   ```
2. **修改了 `.devcontainer/` 后如何重建容器**：
   按 `Cmd+Shift+P`（Mac）或 `Ctrl+Shift+P` 打开命令面板 → 输入并执行 **`Codespaces: Rebuild Container`**（日常更新可用 Rebuild，彻底清缓存可选 Full Rebuild）。
3. **如何按需启动可选的 NETCONF/YANG 设备模拟器**：
   本环境已启用 `docker-outside-of-docker`，可在仓库根目录执行（默认不随 Codespace 启动以节省资源）：
   ```bash
   docker compose --profile netconf up -d netconf-sim
   ```
   不用时执行 `docker compose --profile netconf stop netconf-sim` 停止。
4. **国内访问 Codespaces 较慢**：
   可尽量在浏览器轻量操作终端，或使用本地 VS Code 安装 “GitHub Codespaces” 插件直连远程主机以减轻浏览器渲染开销；亦可直接使用本仓库根目录的 `docker-compose.yml` 部署到国内按量计费云服务器。

---

## 6. 在自己的云主机上复用同一套中间件

若后续租用阿里云/腾讯云主机（推荐 4 核 16 GB Ubuntu）：

```bash
git clone https://github.com/Aleadhaidhai/thesis-lty.git
cd thesis-lty
cp .env.example .env    # 务必修改其中的数据库与 Neo4j 密码！
docker compose up -d
```

> **云主机安全提示**：切勿在云厂商安全组中对公网开放 `3306`、`6379`、`9092`、`6041`、`9200`、`7474`、`7687` 端口！仅保留 SSH 端口，本地查看 Neo4j 或调试时请使用 SSH 端口转发隧道（例如 `ssh -L 7474:127.0.0.1:7474 your-host`）。

---

## 7. 下一步规划与本地环境声明

- **后续工程开发**：接下来可按路线规划，直接在本 Codespaces 环境中逐步搭建 Java 21 采集网关、ONNX 异常检测、ST-GAT 根因定位、KG-RAG 诊断服务与 NETCONF 联调工程，并用真实跑测结果替换 [待实测替换数据清单.md](./待实测替换数据清单.md) 中的预设数据。
- **本地 Mac 零依赖**：你在本地 Mac 上**不需要安装 Java、Maven、Docker 或任何数据库中间件**；所有云端容器依赖完全运行在 GitHub Codespaces 中，删除 Codespace 即自动销毁，不留任何本地残留。
