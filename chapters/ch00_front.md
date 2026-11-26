# META
TITLE_CN: 面向园区网络设备的智能运维管理系统设计与实现
TITLE_EN: Design and Implementation of an Intelligent Operation and Maintenance Management System for Campus Network Devices
AUTHOR_CN: 张明远
AUTHOR_EN: Zhang Mingyuan
SPECIALITY_CN: 计算机技术
SPECIALITY_EN: Computer Technology
SUPERVISOR_CN: 李维明  教授
SUPERVISOR_EN: Prof. Li Weiming
DATE_CN: 二〇二六年六月
DATE_EN: June 2026
DEGREE_TYPE: 硕士学位论文

# ABSTRACT_CN
随着高校与大型企业园区网络向多业务融合、无线有线一体化及多厂商异构共存演进，设备规模与拓扑复杂度持续攀升。传统基于静态阈值与人工排查的运维模式，在面对协议异构、流量潮汐干扰、级联告警风暴及自动变更风险时，已难以满足高可用园区网的运维需求。本文以 Java 21 技术栈为主导，融合深度学习与知识图谱技术，设计并实现了面向园区网络设备的智能运维管理系统。主要研究工作与创新点如下：

（1）针对多厂商异构设备纳管与固定轮询开销漏采矛盾，设计了基于 YANG 抽象的统一设备信息模型及 Java SPI 插件化南向适配框架；提出了融合滑动窗口状态熵与设备负载反馈的自适应动态采集算法及边缘背压策略，并设计了融合 LLDP、ARP、MAC 转发表与无线 AC/AP 关联的多维动态拓扑发现算法。仿真表明，本文采集策略在微突发捕获率达 88.75% 的同时，较固定 5 s 轮询降低设备 CPU 开销 72.8%、节省带宽 85.0%；多维拓扑发现 F1-Score 达 97.8%，变更收敛时延缩短至 3.4 s。

（2）针对潮汐波动干扰与级联告警风暴，提出了融合多尺度潮汐分解与改进 Drain 日志嵌入的多模态异常检测模型，并通过 ONNX Runtime 集成至 Java 端实现低延迟推理；构建了拓扑先验时空图注意力网络（ST-GAT）与因果滞后随机游走相结合的根因定位算法。实验表明，异常检测模型 F1-Score 达 0.935、AUC-PR 达 0.951；在 160 组级联故障测试中，告警压缩率达 89.4%，Top-1 与 Top-3 定位准确率分别达 88.8% 与 95.6%。

（3）针对黑盒推理缺乏可解释性与自动配置风险，构建了“设备—表征—根因—预案”四元组运维知识图谱，利用图谱增强 RAG 生成证据链可溯源的诊断报告（命中率达 93.8%）；设计了包含合规校验、影响面评分与 NETCONF 确认回滚的安全自愈状态机，对高危误操作平均拦截率达 98.0%。

基于 Spring Boot 3、Netty 4、Kafka、TDengine、Elasticsearch 与 Neo4j 完成了全系统实现与压测。系统在 5 000 台并发设备下采集吞吐量达 108 500 指标/s，将平均故障定位时间由 28.4 min 缩短至 1.4 min，平均修复时间缩短至 4.8 min。

KEYWORDS_CN: 园区网络；智能运维；自适应采集；时空图注意力网络；根因定位；知识图谱

# ABSTRACT_EN
With campus networks evolving toward multi-service convergence, wired-wireless integration, and multi-vendor heterogeneity, traditional O&M based on static thresholds and manual troubleshooting struggles with protocol heterogeneity, traffic tidal fluctuations, cascading alarm storms, and remediation risks. To address these challenges, this thesis designs and implements an intelligent O&M system for campus network devices on the Java 21 stack, integrating deep learning and knowledge graphs:

First, to resolve protocol heterogeneity and polling overhead versus missed micro-bursts, a YANG-based unified device model and Java SPI adapter framework are designed. An adaptive collection algorithm combining state entropy with load backpressure and a multi-protocol topology discovery algorithm (LLDP, ARP, MAC-FDB, and AC/AP associations) are proposed. Simulations show 88.75% micro-burst capture with 72.8% less CPU overhead and 85.0% less bandwidth than 5 s polling, while topology discovery achieves 97.8% F1-Score within 3.4 s convergence.

Second, to handle tidal fluctuations and cascading storms, a multimodal anomaly detector combining multi-scale tidal decomposition and improved Drain log embedding is deployed into Java via ONNX Runtime. A Topology-Prior ST-GAT coupled with causal lag random walk is developed for root cause localization. Experiments achieve 0.935 anomaly F1-Score (AUC-PR 0.951), 89.4% alert compression, and 88.8%/95.6% Top-1/Top-3 accuracies across 160 cascading cases.

Third, to overcome black-box uninterpretability and configuration risks, a four-tuple O&M knowledge graph enables KG-RAG to generate evidence-traceable reports (93.8% hit rate). A safety-guarded self-healing state machine with compliance checks, blast-radius scoring, and NETCONF confirmed-commit rollback intercepts 98.0% of high-risk misconfigurations.

Engineered with Spring Boot 3, Netty 4, Kafka, TDengine, Elasticsearch, and Neo4j, the system sustains 108 500 metrics/s under 5 000 devices, reducing MTTD from 28.4 min to 1.4 min and MTTR to 4.8 min.

KEYWORDS_EN: Campus Network; AIOps; Adaptive Collection; Spatial-Temporal Graph Attention Network; Root Cause Localization; Knowledge Graph

# SYMBOLS
| 符号/缩略语 | 英文全称或物理意义 | 所属章节 |
| :--- | :--- | :--- |
| AIOps | Artificial Intelligence for IT Operations（智能运维） | 第1章 |
| SNMP | Simple Network Management Protocol（简单网络管理协议） | 第2章 |
| NETCONF | Network Configuration Protocol（网络配置协议） | 第2章 |
| YANG | Yet Another Next Generation（下一代数据建模语言） | 第2章 |
| gNMI | gRPC Network Management Interface（gRPC 网络管理接口） | 第2章 |
| LLDP | Link Layer Discovery Protocol（链路层发现协议） | 第2章 |
| SPI | Service Provider Interface（Java 服务提供者接口） | 第4章 |
| ST-GAT | Spatial-Temporal Graph Attention Network（时空图注意力网络） | 第5章 |
| TCN | Temporal Convolutional Network（时间卷积网络） | 第5章 |
| KG | Knowledge Graph（知识图谱） | 第5章 |
| RAG | Retrieval-Augmented Generation（检索增强生成） | 第5章 |
| ONNX | Open Neural Network Exchange（开放神经网络交换格式） | 第3章 |
| MTTD | Mean Time to Detect（平均故障检测与定位时间） | 第6章 |
| MTTR | Mean Time to Repair（平均故障修复时间） | 第6章 |
| $H_t$ | 时刻 $t$ 滑动窗口内的指标离散状态熵 | 第4章 |
| $\Delta t_i$ | 第 $i$ 台被管设备的自适应采样周期（单位：s） | 第4章 |
| $G_t = (V_t, E_t)$ | 时刻 $t$ 的园区网络动态拓扑图 | 第4章 |
| $\boldsymbol{X}_t \in \mathbb{R}^{W \times D}$ | 长度为 $W$、维度为 $D$ 的多维设备 KPI 滑动窗口张量 | 第5章 |
| $\boldsymbol{A} \in \{0,1\}^{N \times N}$ | 园区网络 $N$ 节点拓扑邻接矩阵 | 第5章 |
| $\alpha_{ij}^{(l)}$ | 图注意力网络第 $l$ 层节点 $j$ 对节点 $i$ 的归一化注意力权重 | 第5章 |
| $R_{\text{blast}}(a)$ | 拟执行自愈动作 $a$ 的拓扑影响面与业务风险综合评分 | 第5章 |
