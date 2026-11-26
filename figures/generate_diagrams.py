#!/usr/bin/env python3
"""
生成12张300 DPI高清学术架构图、流程图、状态机图与时序图（figures/fig*.png）。
统一学术配色与中文字体（Heiti SC / Songti SC / Arial Unicode MS），无重叠无截断。
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

plt.rcParams["font.sans-serif"] = ["STHeiti", "PingFang SC", "Songti SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = "#1B365D"
STEEL = "#3B719F"
TEAL = "#2E8B8B"
CORAL = "#D95F43"
AMBER = "#C88A1E"
SLATE = "#4A5568"
BG_LIGHT = "#F7F9FC"
FILL_BLUE = "#EAF1F8"
FILL_TEAL = "#E8F5F5"
FILL_CORAL = "#FCEEE9"
FILL_AMBER = "#FCF5E5"
FILL_GRAY = "#F0F2F5"


def new_canvas(w=11.0, h=6.4):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def draw_box(ax, x, y, w, h, text, fc=FILL_BLUE, ec=NAVY, tc="#111827", fs=9.5, lw=1.3, bold=False, radius=1.2, alpha=1.0, linestyle="-", ls=None):
    if ls is not None:
        linestyle = ls
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.3,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=linestyle, alpha=alpha, zorder=3
    )
    ax.add_patch(box)
    weight = "bold" if bold else "normal"
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, fontweight=weight, zorder=4, linespacing=1.35)
    return box


def draw_arrow(ax, x1, y1, x2, y2, color=SLATE, lw=1.3, style="-|>", rad=0.0, ls="-", label=None, lx=None, ly=None, fs=8.0, ms=12):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=ms,
        linewidth=lw, color=color, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}", zorder=2
    )
    ax.add_patch(arr)
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2
        ax.text(tx, ty, label, ha="center", va="center", fontsize=fs, color=color,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88), zorder=5)


def save_fig(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print(f"Saved {name}")


def fig1_1_roadmap():
    fig, ax = new_canvas(11, 6.8)
    # Title banner
    draw_box(ax, 4, 88, 92, 8.5, "课题研究主线：面向园区网络设备的智能运维管理系统设计与实现", fc=NAVY, ec=NAVY, tc="white", fs=11, bold=True)

    # Row 1: Problems
    draw_box(ax, 4, 69, 28, 13, "痛点1：异构多源与静默盲区\n多厂商设备协议混杂\n固定轮询引发CPU过载或漏采", fc=FILL_CORAL, ec=CORAL, fs=8.8)
    draw_box(ax, 36, 69, 28, 13, "痛点2：潮汐波动与告警风暴\n园区流量日夜潮汐差异大\n单点故障引发级联衍生告警", fc=FILL_CORAL, ec=CORAL, fs=8.8)
    draw_box(ax, 68, 69, 28, 13, "痛点3：黑盒推理与自愈风险\n深度学习根因缺少证据溯源\n盲目下发配置易致现网雪崩", fc=FILL_CORAL, ec=CORAL, fs=8.8)

    for cx in [18, 50, 82]:
        draw_arrow(ax, cx, 88, cx, 82.5, color=NAVY)

    # Row 2: Innovations & Core Methods
    draw_box(ax, 4, 44, 28, 18, "第4章 核心研究（创新点1）\n• YANG统一设备信息模型\n• 状态熵自适应调频采集算法\n• 多维协议融合动态拓扑发现", fc=FILL_BLUE, ec=STEEL, fs=8.8, bold=False)
    draw_box(ax, 36, 44, 28, 18, "第5章 感知与定位（创新点2）\n• 潮汐分解+Drain语义联合检测\n• 拓扑先验ST-GAT时空注意力\n• 因果滞后随机游走根因排序", fc=FILL_BLUE, ec=STEEL, fs=8.8, bold=False)
    draw_box(ax, 68, 44, 28, 18, "第5章 诊断与自愈（创新点3）\n• 园区运维四元组知识图谱\n• 图谱增强RAG可解释诊断\n• NETCONF安全护栏与回滚闭环", fc=FILL_BLUE, ec=STEEL, fs=8.8, bold=False)

    for cx in [18, 50, 82]:
        draw_arrow(ax, cx, 69, cx, 62.5, color=CORAL)

    draw_arrow(ax, 32.5, 53, 35.5, 53, color=STEEL, lw=1.6)
    draw_arrow(ax, 64.5, 53, 67.5, 53, color=STEEL, lw=1.6)

    # Row 3: Java Engineering Implementation
    draw_box(ax, 4, 21, 92, 16, "第3章 & 第6章 Java 21 企业级工程实现与多模态数据底座\nSpring Boot 3 + Netty 4 + Java虚拟线程 + Kafka + TDengine/ES/Neo4j/MySQL + ONNX Runtime Java + gRPC + Vue 3", fc=FILL_TEAL, ec=TEAL, fs=9.2, bold=True)
    for cx in [18, 50, 82]:
        draw_arrow(ax, cx, 44, cx, 37.5, color=TEAL)

    # Row 4: Verification
    draw_box(ax, 4, 4, 92, 11, "第4~6章 实验验证：48节点多厂商混合仿真测试床 · 8类典型故障注入 · 基线对比/消融实验 · 高并发压测与MTTD/MTTR评估", fc=FILL_AMBER, ec=AMBER, fs=9.0, bold=True)
    draw_arrow(ax, 50, 21, 50, 15.5, color=AMBER, lw=1.6)
    save_fig(fig, "fig1_1_roadmap.png")


def fig2_1_campus_arch():
    fig, ax = new_canvas(11, 6.4)
    # Layer backgrounds
    draw_box(ax, 3, 73, 62, 22, "", fc=FILL_BLUE, ec=STEEL, lw=1.0, ls="--", radius=1.5)
    ax.text(5, 92, "核心层 (Core)", fontsize=9.5, fontweight="bold", color=NAVY)
    draw_box(ax, 3, 47, 62, 22, "", fc=FILL_TEAL, ec=TEAL, lw=1.0, ls="--", radius=1.5)
    ax.text(5, 66, "汇聚层 (Aggregation)", fontsize=9.5, fontweight="bold", color=TEAL)
    draw_box(ax, 3, 21, 62, 22, "", fc=FILL_GRAY, ec=SLATE, lw=1.0, ls="--", radius=1.5)
    ax.text(5, 40, "接入层 (Access)", fontsize=9.5, fontweight="bold", color=SLATE)
    draw_box(ax, 3, 3, 62, 15, "", fc=FILL_AMBER, ec=AMBER, lw=1.0, ls="--", radius=1.5)
    ax.text(5, 15.2, "无线与终端层 (AP / Terminal)", fontsize=9.5, fontweight="bold", color=AMBER)

    # Core nodes
    draw_box(ax, 18, 77, 14, 11, "CORE-01\n(华为 CE12800)", fc="white", ec=NAVY, fs=8.5, bold=True)
    draw_box(ax, 40, 77, 14, 11, "CORE-02\n(华三 S12500)", fc="white", ec=NAVY, fs=8.5, bold=True)
    draw_arrow(ax, 32.3, 82.5, 39.7, 82.5, style="<->", color=NAVY, lw=1.6, label="40G堆叠")

    # Agg nodes
    agg_xs = [10, 29, 48]
    agg_labels = ["AGG-01\n(教学区汇聚)\n[故障根因点]", "AGG-02\n(实验楼汇聚)", "AGG-03\n(宿舍区汇聚)"]
    for idx, (ax_x, lbl) in enumerate(zip(agg_xs, agg_labels)):
        fc = FILL_CORAL if idx == 0 else "white"
        ec = CORAL if idx == 0 else TEAL
        draw_box(ax, ax_x, 51, 14, 12, lbl, fc=fc, ec=ec, fs=8.0, bold=(idx == 0))
        draw_arrow(ax, ax_x + 7, 63.3, 25, 76.7, style="-", color=STEEL, lw=1.1)
        draw_arrow(ax, ax_x + 7, 63.3, 47, 76.7, style="-", color=STEEL, lw=1.1)

    # Access nodes
    acc_xs = [6, 20, 35, 50]
    acc_labels = ["ACC-01\n(衍生告警)", "ACC-02\n(衍生告警)", "ACC-03\n(正常)", "ACC-04\n(环路测试)"]
    for idx, (ac_x, lbl) in enumerate(zip(acc_xs, acc_labels)):
        fc = FILL_CORAL if idx in (0, 1) else "white"
        ec = CORAL if idx in (0, 1) else SLATE
        draw_box(ax, ac_x, 24, 12, 11, lbl, fc=fc, ec=ec, fs=7.8)
        target_agg = 17 if idx < 2 else (36 if idx == 2 else 55)
        draw_arrow(ax, ac_x + 6, 35.3, target_agg, 50.7, style="-", color=CORAL if idx < 2 else SLATE, lw=1.4 if idx < 2 else 1.0)

    # APs
    for idx, ap_x in enumerate([6, 20, 35, 50]):
        fc = FILL_CORAL if idx < 2 else "white"
        ec = CORAL if idx < 2 else AMBER
        draw_box(ax, ap_x + 0.5, 5, 11, 8.5, f"AP-0{idx+1}\n({'离线告警' if idx < 2 else '在线'})", fc=fc, ec=ec, fs=7.8)
        draw_arrow(ax, ap_x + 6, 13.8, ap_x + 6, 23.7, style="-", color=CORAL if idx < 2 else AMBER, lw=1.3 if idx < 2 else 1.0)

    # Right side callout: Cascade propagation explanation
    draw_box(ax, 68, 5, 29, 90, "", fc=BG_LIGHT, ec=NAVY, lw=1.2)
    ax.text(82.5, 90.5, "级联故障传播机制示意", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
    draw_box(ax, 70.5, 71, 24, 14, "1. 根因发生 (t=0 s)\nAGG-01 上行光模块突发\n光功率劣化与CRC错包激增", fc=FILL_CORAL, ec=CORAL, fs=8.3, bold=True)
    draw_box(ax, 70.5, 49, 24, 15, "2. 一级传播 (t=2~5 s)\n下联 ACC-01/02 探测丢包\n触发BFD/OSPF邻居震荡日志", fc=FILL_AMBER, ec=AMBER, fs=8.3)
    draw_box(ax, 70.5, 27, 24, 15, "3. 二级告警风暴 (t=6~15 s)\n大量 AP-01/02 脱管失联\n终端认证超时引发百条告警", fc=FILL_GRAY, ec=SLATE, fs=8.3)
    draw_box(ax, 70.5, 8, 24, 13, "传统NMS痛点：\n表象告警淹没根因位置\n人工逐跳排查耗时 > 30 min", fc="white", ec=NAVY, fs=8.3, bold=True)
    draw_arrow(ax, 82.5, 71, 82.5, 64.5, color=CORAL, lw=1.5)
    draw_arrow(ax, 82.5, 49, 82.5, 42.5, color=AMBER, lw=1.5)
    draw_arrow(ax, 82.5, 27, 82.5, 21.5, color=SLATE, lw=1.5)
    save_fig(fig, "fig2_1_campus_arch.png")


def fig2_2_protocols():
    fig, ax = new_canvas(11, 5.8)
    draw_box(ax, 3, 6, 44, 88, "", fc=FILL_GRAY, ec=SLATE, lw=1.2)
    ax.text(25, 90, "传统网管协议交互模式（SNMP + CLI + Syslog）", ha="center", va="center", fontsize=10, fontweight="bold", color=SLATE)
    draw_box(ax, 7, 71, 36, 12, "网管中心轮询调度器\n固定周期发出 SNMP GetBulk", fc="white", ec=SLATE, fs=8.8)
    draw_box(ax, 7, 45, 36, 14, "异构设备端 Agent\nASN.1 BER 编解码 · 私有 MIB 解析\n频繁轮询占用低算力设备 CPU", fc="white", ec=CORAL, fs=8.5)
    draw_box(ax, 7, 21, 36, 14, "非结构化 CLI 与 Syslog\n正则脆弱 · 厂商命令语法差异大\n无事务回滚机制，配置下发风险高", fc=FILL_CORAL, ec=CORAL, fs=8.5)
    draw_arrow(ax, 19, 71, 19, 59.5, color=SLATE, label="周期轮询")
    draw_arrow(ax, 31, 59.5, 31, 71, color=SLATE, label="响应报文")
    draw_arrow(ax, 25, 45, 25, 35.5, color=CORAL, label="UDP Trap/Syslog")

    draw_box(ax, 53, 6, 44, 88, "", fc=FILL_BLUE, ec=NAVY, lw=1.2)
    ax.text(75, 90, "模型驱动智能采集与配置模式（Telemetry + NETCONF/YANG）", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
    draw_box(ax, 57, 71, 36, 12, "Java 21 采集与控制网关\ngRPC 流式接收 + NETCONF 事务客户端", fc="white", ec=NAVY, fs=8.8, bold=True)
    draw_box(ax, 57, 45, 36, 14, "gNMI / MDT 流式遥测推送\nProtobuf 二进制编码 · HTTP/2 多路复用\n亚秒级按需订阅，零轮询阻塞开销", fc=FILL_TEAL, ec=TEAL, fs=8.5)
    draw_box(ax, 57, 21, 36, 14, "NETCONF / YANG 模型驱动配置\nXML 结构化报文 · Candidate 配置库\n支持 validate / commit / confirmed-rollback", fc="white", ec=TEAL, fs=8.5)
    draw_arrow(ax, 68, 59.5, 68, 71, color=TEAL, lw=1.5, label="流式推送")
    draw_arrow(ax, 82, 71, 82, 35.5, color=NAVY, lw=1.5, style="<->", label="事务控制")

    draw_box(ax, 7, 9, 36, 8, "适用场景：老旧接入交换机与哑终端", fc="white", ec=SLATE, fs=8.5)
    draw_box(ax, 57, 9, 36, 8, "适用场景：核心/汇聚及新型园区交换机", fc="white", ec=NAVY, fs=8.5, bold=True)
    save_fig(fig, "fig2_2_protocols.png")


def fig3_1_usecase():
    fig, ax = new_canvas(11, 6.2)
    draw_box(ax, 3, 8, 94, 86, "", fc=BG_LIGHT, ec=NAVY, lw=1.2)
    ax.text(50, 90, "面向园区网络设备的智能运维管理系统核心业务用例", ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    # Actors
    draw_box(ax, 5, 62, 16, 17, "园区一线\n网络运维工程师", fc=FILL_BLUE, ec=NAVY, fs=9.0, bold=True)
    draw_box(ax, 5, 36, 16, 17, "高级网络架构师\n/ 安全审批员", fc=FILL_TEAL, ec=TEAL, fs=9.0, bold=True)
    draw_box(ax, 5, 12, 16, 17, "被管园区设备\n(核心/汇聚/接入/AP)", fc=FILL_AMBER, ec=AMBER, fs=8.8, bold=True)

    # Use case groups
    ucs = [
        (28, 70, 28, 13, "UC-01 异构设备纳管与模型映射\n设备自动发现 · YANG统一建模 · 状态查看"),
        (28, 52, 28, 13, "UC-02 动态拓扑与链路态势感知\n二三层物理/AP拓扑 · 链路质量热力渲染"),
        (28, 34, 28, 13, "UC-03 自适应采集与潮汐监控\n状态熵动态调频 · 指标时序与日志检索"),
        (28, 14, 28, 13, "UC-04 异常检测与级联告警压缩\n多模态实时预警 · 衍生告警关联收敛"),
        (64, 65, 29, 15, "UC-05 根因定位与可解释诊断\nST-GAT根因排序 · 知识图谱RAG诊断报告"),
        (64, 42, 29, 15, "UC-06 安全护栏校验与自愈执行\n变更影响面评估 · 人工复核与自动回滚"),
        (64, 16, 29, 16, "UC-07 工单闭环与权限审计\nRBAC访问控制 · 配置快照与操作全审计"),
    ]
    for x, y, w, h, txt in ucs:
        draw_box(ax, x, y, w, h, txt, fc="white", ec=STEEL, fs=8.3)

    # Connections
    for y_t in [76, 58, 40, 20]:
        draw_arrow(ax, 21.3, 70, 27.7, y_t, color=NAVY, style="-")
    draw_arrow(ax, 21.3, 44, 63.7, 49, color=TEAL, style="-")
    draw_arrow(ax, 21.3, 44, 63.7, 24, color=TEAL, style="-")
    draw_arrow(ax, 21.3, 20, 27.7, 40, color=AMBER, style="-")
    draw_arrow(ax, 56.3, 20, 63.7, 72, color=CORAL, ls="--", label="触发定位")
    draw_arrow(ax, 78.5, 64.7, 78.5, 57.5, color=CORAL, ls="--", label="生成预案")
    draw_arrow(ax, 78.5, 41.7, 78.5, 32.5, color=TEAL, ls="--", label="记录快照")
    save_fig(fig, "fig3_1_usecase.png")


def fig3_2_system_arch():
    fig, ax = new_canvas(11, 7.0)
    # Top: Presentation Layer
    draw_box(ax, 3, 83, 94, 13, "", fc=FILL_BLUE, ec=NAVY, lw=1.2)
    ax.text(50, 93.2, "表现与交互层 (Vue 3 + TypeScript + AntV G6 + ECharts)", ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    for i, t in enumerate(["园区动态拓扑大屏", "多模态告警与根因视图", "KG-RAG 诊断助手工作台", "自愈审批与审计中心"]):
        draw_box(ax, 5 + i * 23, 84.5, 21, 6.2, t, fc="white", ec=STEEL, fs=8.3)

    # Business & AI Microservices (Java 21 Spring Boot 3)
    draw_box(ax, 3, 51, 94, 29, "", fc=BG_LIGHT, ec=STEEL, lw=1.2)
    ax.text(50, 77.5, "智能运维服务与决策层 (Java 21 / Spring Boot 3 / Spring Security + gRPC)", ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    svcs = [
        ("设备资产与拓扑服务\nYANG 模型映射\n多协议增量拓扑构建", 5),
        ("在线异常检测服务\nONNX Runtime Java\n潮汐基线 + 日志语义", 28),
        ("根因定位服务 (gRPC)\nPyTorch ST-GAT 推理\n因果滞后随机游走", 51),
        ("KG-RAG 与自愈引擎\nSpring AI + Neo4j Cypher\n合规校验 + NETCONF 回滚", 74),
    ]
    for txt, x in svcs:
        draw_box(ax, x, 53.5, 21, 21, txt, fc="white", ec=TEAL if x > 45 else STEEL, fs=8.2)

    # Data & Messaging Layer
    draw_box(ax, 3, 29, 94, 19, "", fc=FILL_TEAL, ec=TEAL, lw=1.2)
    ax.text(50, 45.5, "流式总线与多模态数据底座", ha="center", va="center", fontsize=9.5, fontweight="bold", color=TEAL)
    dbs = [
        ("Apache Kafka\n指标/日志/告警削峰", 5, 17),
        ("TDengine\n高频KPI超级表", 24, 17),
        ("Elasticsearch 8\nSyslog模板与全文检索", 43, 17),
        ("Neo4j 5\n物理拓扑 & 运维图谱", 62, 17),
        ("MySQL 8 & Redis 7\n资产审计 & 调频状态机", 81, 14),
    ]
    for txt, x, w in dbs:
        draw_box(ax, x, 31, w, 12, txt, fc="white", ec=TEAL, fs=8.0)

    # Edge Collection Gateway
    draw_box(ax, 3, 4, 94, 22, "", fc=FILL_AMBER, ec=AMBER, lw=1.2)
    ax.text(50, 23.5, "边缘南向采集与控制网关 (Netty 4 + Java 21 Virtual Threads + Java SPI 插件化适配)", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#7B4F0A")
    gws = [
        ("gNMI / MDT 流式接入\ngRPC-Java 客户端", 5),
        ("SNMP4J 异步轮询池\n状态熵自适应调频器", 24),
        ("Netty Syslog/Trap 接收\n环形缓冲与背压削峰", 43),
        ("NETCONF4J / SSH 引擎\n配置校验与事务回滚", 62),
        ("多厂商设备群\n华为/华三/锐捷/思科", 81),
    ]
    for txt, x in gws:
        draw_box(ax, x, 6, 16 if x < 80 else 14, 14.5, txt, fc=FILL_CORAL if x > 80 else "white", ec=CORAL if x > 80 else AMBER, fs=7.8)

    for x in [15, 38, 61, 84]:
        draw_arrow(ax, x, 83.2, x, 79.8, style="<->", color=NAVY, ms=8)
        draw_arrow(ax, x, 51.2, x, 47.8, style="<->", color=TEAL, ms=8)
        draw_arrow(ax, x, 29.2, x, 25.8, style="<->", color=AMBER, ms=8)
    save_fig(fig, "fig3_2_system_arch.png")


def fig3_3_dataflow():
    fig, ax = new_canvas(11, 5.8)
    draw_box(ax, 3, 62, 16, 26, "南向异构数据源\n• KPI 指标流\n• Syslog 日志流\n• Trap / LLDP 报文", fc=FILL_AMBER, ec=AMBER, fs=8.5, bold=True)
    draw_box(ax, 23, 62, 18, 26, "Netty + 虚拟线程网关\n• SPI 协议解码\n• YANG 统一归一化\n• 状态熵反馈调频", fc=FILL_BLUE, ec=NAVY, fs=8.5)
    draw_box(ax, 45, 62, 15, 26, "Kafka 事件总线\ntopic.kpi\ntopic.syslog\ntopic.topo.event", fc=FILL_TEAL, ec=TEAL, fs=8.3, bold=True)
    draw_box(ax, 64, 62, 15, 26, "多模态并行入库\n• TDengine 时序\n• ES 日志模板\n• Neo4j 拓扑图", fc="white", ec=TEAL, fs=8.3)
    draw_box(ax, 83, 62, 14, 26, "ONNX 在线检测\n• 潮汐特征分解\n• 日志语义融合\n• 异常事件发布", fc=FILL_CORAL, ec=CORAL, fs=8.3)

    draw_arrow(ax, 19.3, 75, 22.7, 75, color=NAVY)
    draw_arrow(ax, 41.3, 75, 44.7, 75, color=NAVY)
    draw_arrow(ax, 60.3, 75, 63.7, 75, color=TEAL)
    draw_arrow(ax, 79.3, 75, 82.7, 75, color=CORAL)

    # Bottom row: RCA -> KG-RAG -> NETCONF -> Feedback
    draw_box(ax, 75, 16, 22, 26, "ST-GAT 根因定位\n• 时空告警窗口聚合\n• 拓扑先验图注意力\n• 因果游走排序 Top-K", fc=FILL_BLUE, ec=NAVY, fs=8.5)
    draw_box(ax, 49, 16, 22, 26, "KG-RAG 辅助诊断\n• Cypher 检索实体预案\n• 生成证据链诊断报告\n• 匹配安全自愈策略", fc=FILL_TEAL, ec=TEAL, fs=8.5)
    draw_box(ax, 23, 16, 22, 26, "安全护栏与自愈执行\n• 合规校验 & 影响面评分\n• 低危自动 / 高危审批\n• NETCONF 下发与回滚", fc=FILL_CORAL, ec=CORAL, fs=8.5)
    draw_box(ax, 3, 16, 16, 26, "运维闭环与审计\n• 工单状态更新\n• 指标恢复验证\n• 知识图谱增量沉淀", fc=FILL_GRAY, ec=SLATE, fs=8.3)

    draw_arrow(ax, 90, 61.5, 86, 42.5, color=CORAL, label="异常事件流")
    draw_arrow(ax, 74.7, 29, 71.3, 29, color=NAVY)
    draw_arrow(ax, 48.7, 29, 45.3, 29, color=TEAL)
    draw_arrow(ax, 22.7, 29, 19.3, 29, color=CORAL)
    draw_arrow(ax, 11, 42.5, 32, 61.5, color=AMBER, ls="--", rad=-0.2, label="采集调频与配置反馈")
    save_fig(fig, "fig3_3_dataflow.png")


def fig4_1_yang_model():
    fig, ax = new_canvas(11, 6.2)
    draw_box(ax, 4, 73, 92, 21, "", fc=FILL_BLUE, ec=NAVY, lw=1.2)
    ax.text(50, 90.5, "统一园区设备 YANG 数据模型抽象层 (campus-device-unified.yang)", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
    sub_y = [
        ("campus-device-base\n设备ID / 厂商 / 角色 / CPU / 内存", 6, 21),
        ("campus-interface-kpi\n端口速率 / 丢包率 / CRC错包 / 光功率", 29, 22),
        ("campus-topo-neighbor\nLLDP邻接 / ARP表项 / MAC-FDB / AP关联", 53, 22),
        ("campus-config-action\n端口隔离 / VLAN修剪 / QoS限速事务", 77, 17),
    ]
    for txt, x, w in sub_y:
        draw_box(ax, x, 75, w, 12.5, txt, fc="white", ec=STEEL, fs=8.0)

    draw_box(ax, 4, 41, 92, 24, "", fc=FILL_TEAL, ec=TEAL, lw=1.2)
    ax.text(50, 62, "Java SPI 插件化厂商协议适配层 (VendorAdapterSPI)", ha="center", va="center", fontsize=10, fontweight="bold", color=TEAL)
    spis = [
        ("HuaweiAdapterImpl\nVRP YANG / HW-MIB\nStream Telemetry", 6),
        ("H3CAdapterImpl\nComware V7 NETCONF\nH3C-ENTITY-EXT", 29),
        ("RuijieAdapterImpl\nRGOS SNMP/CLI解析\n无线AC/AP关联适配", 52),
        ("CiscoAdapterImpl\nIOS-XE gNMI/YANG\nCDP/LLDP统一转换", 75),
    ]
    for txt, x in spis:
        draw_box(ax, x, 43.5, 20, 14.5, txt, fc="white", ec=TEAL, fs=8.2)

    draw_box(ax, 4, 8, 92, 24, "", fc=FILL_AMBER, ec=AMBER, lw=1.2)
    ax.text(50, 29, "异构物理设备南向接口", ha="center", va="center", fontsize=10, fontweight="bold", color="#7B4F0A")
    devs = [
        ("华为 CloudEngine / S5735\ngRPC + NETCONF + SNMP", 6),
        ("新华三 S12500 / S5130\nNETCONF + SNMP + Syslog", 29),
        ("锐捷 RG-S6510 / RG-AP\nSNMPv3 + CLI + CAPWAP", 52),
        ("思科 Catalyst 9300/9500\ngNMI + NETCONF + CDP", 75),
    ]
    for txt, x in devs:
        draw_box(ax, x, 10.5, 20, 14.5, txt, fc="white", ec=AMBER, fs=8.0)

    for x in [16, 39, 62, 85]:
        draw_arrow(ax, x, 72.5, x, 65.5, style="<->", color=NAVY)
        draw_arrow(ax, x, 40.5, x, 32.5, style="<->", color=TEAL)
    save_fig(fig, "fig4_1_yang_model.png")


def fig4_2_adaptive_fsm():
    fig, ax = new_canvas(11, 6.2)
    # Left: State machine
    draw_box(ax, 3, 8, 56, 86, "", fc=BG_LIGHT, ec=NAVY, lw=1.2)
    ax.text(31, 90, "三态自适应采集频率状态机", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)

    draw_box(ax, 8, 63, 21, 17, "稳态低频态 (S_low)\n采样周期 Δt = 60 s\n适用：指标平稳、高置信", fc=FILL_TEAL, ec=TEAL, fs=8.5, bold=True)
    draw_box(ax, 33, 63, 22, 17, "波动中频态 (S_mid)\n采样周期 Δt = 15 s\n适用：状态熵或方差上升", fc=FILL_AMBER, ec=AMBER, fs=8.5, bold=True)
    draw_box(ax, 20, 22, 23, 18, "高敏细粒度态 (S_high)\n采样周期 Δt = 5 s\n适用：异常苗头/Trap触发", fc=FILL_CORAL, ec=CORAL, fs=8.5, bold=True)

    draw_arrow(ax, 29.3, 74, 32.7, 74, color=AMBER, lw=1.5, label="H_t > θ1", ly=77.5)
    draw_arrow(ax, 32.7, 68, 29.3, 68, color=TEAL, lw=1.5, label="连续平稳 k 次", ly=64.5)
    draw_arrow(ax, 44, 62.7, 37, 40.5, color=CORAL, lw=1.5, label="H_t > θ2 或突变")
    draw_arrow(ax, 25, 40.5, 17, 62.7, color=TEAL, lw=1.4, label="恢复稳态退避")
    draw_arrow(ax, 15, 62.7, 23, 40.5, color=CORAL, lw=1.4, ls="--", rad=0.2, label="Syslog/Trap直跳")

    draw_box(ax, 7, 10, 48, 8, "负载安全护栏：若设备 CPU > 75% 或队列积压 > γ，强制回退降频", fc="white", ec=CORAL, fs=8.3, bold=True)

    # Right: Closed-loop control flow
    draw_box(ax, 63, 8, 34, 86, "", fc=FILL_BLUE, ec=STEEL, lw=1.2)
    ax.text(80, 90, "状态熵计算与背压控制流程", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
    steps = [
        ("1. 滑动窗口 KPI 缓存 (Redis/内存)\n维护最近 W 个采样点序列", 73),
        ("2. 离散状态熵与变异系数计算\n评估信息不确定度 H_t 与突变度 Δx_t", 55),
        ("3. 融合设备负载惩罚项计算效用\nU(Δt) = 捕获收益 - λ · CPU开销", 37),
        ("4. 更新时间轮调度槽 & RingBuffer\n触发虚拟线程异步下发采集指令", 19),
    ]
    for txt, y in steps:
        draw_box(ax, 66, y, 28, 12, txt, fc="white", ec=STEEL, fs=8.2)
    for y in [73, 55, 37]:
        draw_arrow(ax, 80, y - 0.3, 80, y - 5.7, color=NAVY, lw=1.5)
    save_fig(fig, "fig4_2_adaptive_fsm.png")


def fig4_3_topo_fusion():
    fig, ax = new_canvas(11, 5.8)
    sources = [
        ("LLDP / CDP 邻接表\n核心-汇聚-接入直连关系", 4, 72),
        ("ARP 表与 MAC-FDB\n跨哑交换机/多跳推演", 4, 48),
        ("OSPF/BGP 路由与接口\n三层逻辑互连与VLAN检验", 4, 24),
        ("无线 AC/CAPWAP 状态\nAP 与接入交换机PoE关联", 4, 4),
    ]
    for txt, x, y in sources:
        draw_box(ax, x, y, 22, 15, txt, fc=FILL_AMBER, ec=AMBER, fs=8.2)

    draw_box(ax, 32, 34, 22, 34, "多维证据融合引擎\n• 端口MAC集合子集匹配\n• 双向邻接对称性校验\n• 链路置信度加权融合\n• 虚节点与哑设备识别", fc=FILL_BLUE, ec=NAVY, fs=8.5, bold=True)
    for y in [79, 55, 31, 11]:
        draw_arrow(ax, 26.3, y, 31.7, 51, color=NAVY)

    draw_box(ax, 60, 54, 17, 26, "拓扑增量更新器\n• Trap/LLDP变更触发\n• 仅重算局部子图\n• 收敛时延 < 4 s", fc=FILL_TEAL, ec=TEAL, fs=8.3)
    draw_box(ax, 60, 18, 17, 26, "版本快照与持久化\n• Neo4j 属性图存储\n• 历史拓扑时间轴\n• 环路/孤岛自检", fc="white", ec=TEAL, fs=8.3)

    draw_arrow(ax, 54.3, 58, 59.7, 67, color=TEAL)
    draw_arrow(ax, 54.3, 44, 59.7, 31, color=TEAL)
    draw_arrow(ax, 68.5, 53.7, 68.5, 44.3, style="<->", color=TEAL)

    draw_box(ax, 82, 22, 15, 56, "下游赋能\n\n1. AntV G6\n物理/逻辑视图\n\n2. ST-GAT\n结构先验矩阵\n\n3. 影响面评估\n变更安全护栏", fc=FILL_CORAL, ec=CORAL, fs=8.3, bold=True)
    draw_arrow(ax, 77.3, 67, 81.7, 56, color=CORAL)
    draw_arrow(ax, 77.3, 31, 81.7, 42, color=CORAL)
    save_fig(fig, "fig4_3_topo_fusion.png")


def fig5_1_multimodal_ad():
    fig, ax = new_canvas(11, 6.2)
    # Left inputs
    draw_box(ax, 3, 60, 17, 26, "多维 KPI 时序输入\nX ∈ R^(T×D)\nCPU/内存/流量/\n光功率/CRC错包", fc=FILL_BLUE, ec=NAVY, fs=8.4, bold=True)
    draw_box(ax, 3, 14, 17, 26, "非结构化 Syslog 流\nL = {l_1, l_2, ...}\n多厂商告警与状态日志", fc=FILL_AMBER, ec=AMBER, fs=8.4, bold=True)

    # Top branch: Time series
    draw_box(ax, 24, 60, 21, 26, "多尺度潮汐时序分解\n• 日/周周期平滑基线\n• 残差序列提取\n• 1D-CNN + GRU 编码", fc="white", ec=STEEL, fs=8.3)
    draw_box(ax, 49, 60, 16, 26, "时序隐状态表征\nh_kpi ∈ R^d", fc=FILL_BLUE, ec=STEEL, fs=8.5, bold=True)

    # Bottom branch: Logs
    draw_box(ax, 24, 14, 21, 26, "改进 Drain 日志解析\n• 厂商前缀归一化\n• 模板树匹配与语义嵌入\n• 滑窗模板频率+严重度", fc="white", ec=AMBER, fs=8.3)
    draw_box(ax, 49, 14, 16, 26, "日志语义表征\nh_log ∈ R^d", fc=FILL_AMBER, ec=AMBER, fs=8.5, bold=True)

    draw_arrow(ax, 20.3, 73, 23.7, 73, color=NAVY)
    draw_arrow(ax, 45.3, 73, 48.7, 73, color=NAVY)
    draw_arrow(ax, 20.3, 27, 23.7, 27, color=AMBER)
    draw_arrow(ax, 45.3, 27, 48.7, 27, color=AMBER)

    # Fusion & Scoring
    draw_box(ax, 69, 32, 14, 36, "跨模态\n门控注意力融合\n\n动态分配时序与\n日志模态权重\nz = g⊙h_kpi +\n(1-g)⊙h_log", fc=FILL_TEAL, ec=TEAL, fs=8.2, bold=True)
    draw_arrow(ax, 65.3, 70, 68.7, 56, color=NAVY)
    draw_arrow(ax, 65.3, 30, 68.7, 44, color=AMBER)

    draw_box(ax, 86, 32, 11, 36, "动态异常评分\n与ONNX推理\n\n异常分 S(t)\nSPOT自适应\n阈值判定", fc=FILL_CORAL, ec=CORAL, fs=8.2, bold=True)
    draw_arrow(ax, 83.3, 50, 85.7, 50, color=CORAL, lw=1.6)
    save_fig(fig, "fig5_1_multimodal_ad.png")


def fig5_2_stgat_rca():
    fig, ax = new_canvas(11, 6.4)
    draw_box(ax, 3, 60, 18, 28, "多设备异常告警流\n时间窗 [t-Δ, t]\n• 设备异常分向量\n• 衍生告警时间戳", fc=FILL_CORAL, ec=CORAL, fs=8.3, bold=True)
    draw_box(ax, 3, 14, 18, 28, "实时动态拓扑先验\nA ∈ {0,1}^(N×N)\n核心-汇聚-接入结构\n物理/逻辑边权重", fc=FILL_TEAL, ec=TEAL, fs=8.3, bold=True)

    draw_box(ax, 25, 36, 18, 30, "时空告警压缩器\n• 同源震荡合并\n• 上下游静默归并\n告警压缩率 ≈ 89.4%", fc="white", ec=STEEL, fs=8.3)
    draw_arrow(ax, 21.3, 72, 24.7, 56, color=CORAL)
    draw_arrow(ax, 21.3, 30, 24.7, 46, color=TEAL)

    draw_box(ax, 47, 22, 25, 58, "", fc=FILL_BLUE, ec=NAVY, lw=1.3)
    ax.text(59.5, 76, "拓扑感知时空图注意力网络\n(Topology-Prior ST-GAT)", ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY)
    draw_box(ax, 49.5, 56, 20, 14, "1. 拓扑掩码空间注意力\n融合多跳邻接与边权偏置", fc="white", ec=STEEL, fs=8.2)
    draw_box(ax, 49.5, 39, 20, 14, "2. 膨胀因果时间卷积(TCN)\n捕获级联传播时滞特征", fc="white", ec=STEEL, fs=8.2)
    draw_box(ax, 49.5, 24, 20, 12, "3. 残差融合与节点故障概率\np_i = σ(MLP(h_i^(L)))", fc="white", ec=NAVY, fs=8.2, bold=True)
    draw_arrow(ax, 59.5, 55.7, 59.5, 53.3, color=NAVY)
    draw_arrow(ax, 59.5, 38.7, 59.5, 36.3, color=NAVY)
    draw_arrow(ax, 43.3, 51, 46.7, 51, color=NAVY, lw=1.6)

    draw_box(ax, 76, 24, 21, 54, "因果随机游走重排\n• 计算格兰杰/互信息\n  时序滞后方向矩阵\n• 二阶有偏随机游走\n• 输出根因 Top-K 排序\n  (AC@1=88.8%)", fc=FILL_AMBER, ec=AMBER, fs=8.4, bold=True)
    draw_arrow(ax, 72.3, 51, 75.7, 51, color=AMBER, lw=1.6)
    save_fig(fig, "fig5_2_stgat_rca.png")


def fig5_3_kg_healing():
    fig, ax = new_canvas(11, 6.4)
    # Top: KG Ontology
    draw_box(ax, 3, 56, 94, 38, "", fc=BG_LIGHT, ec=NAVY, lw=1.2)
    ax.text(50, 90.5, "园区设备运维四元组知识图谱本体与 RAG 检索推理", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
    ents = [
        ("设备实体 (Device)\n角色 / 厂商 / 型号 / 端口", 6, FILL_BLUE, NAVY),
        ("异常表征 (Symptom)\n光功率跌落 / CRC飙升 / STP日志", 29, FILL_AMBER, AMBER),
        ("故障根因 (RootCause)\n光模块劣化 / 接入环路 / 拥塞", 53, FILL_CORAL, CORAL),
        ("处置预案 (Action)\n限速 / 端口Shutdown / 主备切换", 76, FILL_TEAL, TEAL),
    ]
    for txt, x, fc, ec in ents:
        draw_box(ax, x, 64, 19, 17, txt, fc=fc, ec=ec, fs=8.2, bold=True)
    draw_arrow(ax, 25.3, 72.5, 28.7, 72.5, color=NAVY, label="表现为")
    draw_arrow(ax, 48.3, 72.5, 52.7, 72.5, color=CORAL, label="由...引起")
    draw_arrow(ax, 72.3, 72.5, 75.7, 72.5, color=TEAL, label="对应预案")
    draw_box(ax, 6, 57.5, 89, 4.5, "Spring AI / LangChain4j + Neo4j Cypher 子图检索 → 生成带证据链的可解释故障诊断报告", fc="white", ec=STEEL, fs=8.3)

    # Bottom: Safety Healing FSM
    draw_box(ax, 3, 6, 94, 45, "", fc=FILL_TEAL, ec=TEAL, lw=1.2)
    ax.text(50, 47.5, "安全受控闭环自愈状态机 (Guardrail-Protected Self-Healing FSM)", ha="center", va="center", fontsize=10, fontweight="bold", color=TEAL)
    states = [
        ("1. 预案生成与参数化\n绑定目标设备与端口", 5, "white", SLATE),
        ("2. 变更前安全护栏\n防环/防失联/影响面评分", 24, FILL_AMBER, AMBER),
        ("3. 分级授权决策\n低风险自动 / 高风险复核", 43, FILL_BLUE, NAVY),
        ("4. NETCONF 事务提交\nPre-Snapshot + Commit", 62, "white", TEAL),
        ("5. 效果验证与回滚\n指标未恢复自动 Rollback", 81, FILL_CORAL, CORAL),
    ]
    for txt, x, fc, ec in states:
        draw_box(ax, x, 21, 16, 19, txt, fc=fc, ec=ec, fs=8.0, bold=True)
    for x in [21.3, 40.3, 59.3, 78.3]:
        draw_arrow(ax, x, 30.5, x + 2.4, 30.5, color=NAVY, lw=1.4)
    draw_box(ax, 24, 8.5, 54, 7.5, "拦截高危误操作 → 立即熔断并告警人工接管（不进入下发阶段）", fc=FILL_CORAL, ec=CORAL, fs=8.3, bold=True)
    draw_arrow(ax, 32, 20.7, 32, 16.3, color=CORAL, lw=1.4)
    draw_arrow(ax, 50, 56, 50, 51.3, color=NAVY, lw=1.5)
    save_fig(fig, "fig5_3_kg_healing.png")


def fig6_1_storage_arch():
    fig, ax = new_canvas(11, 6.0)
    draw_box(ax, 4, 77, 92, 16, "多模态数据写入与统一查询路由层 (Java 21 Spring Boot + Kafka Consumer Group)", fc=NAVY, ec=NAVY, tc="white", fs=9.8, bold=True)
    dbs = [
        ("MySQL 8.0\n(关系型元数据)\n• 设备台账与厂商映射\n• 告警工单与审批流\n• 配置快照与操作审计\n• 强事务 ACID 保障", 4, FILL_BLUE, STEEL),
        ("TDengine 3.x\n(时序超级表引擎)\n• 一设备一子表架构\n• 高压缩比列式存储\n• 毫秒级降采样聚合\n• 自动TTL生命周期", 23, FILL_TEAL, TEAL),
        ("Elasticsearch 8\n(日志检索与模板库)\n• Syslog 半结构化索引\n• Drain 模板ID聚合\n• 按天分片滚动(ILM)\n• 毫秒级全文检索", 42, FILL_AMBER, AMBER),
        ("Neo4j 5\n(图数据库双图谱)\n• 实时物理/逻辑拓扑\n• 运维四元组知识图谱\n• 多跳路径Cypher查询\n• 支撑ST-GAT与RAG", 61, FILL_CORAL, CORAL),
        ("Redis 7\n(内存热态缓存)\n• 滑动窗口特征缓存\n• 自适应调频状态机\n• 分布式锁与限流\n• ST-GAT推理缓存", 80, FILL_GRAY, SLATE),
    ]
    for txt, x, fc, ec in dbs:
        draw_box(ax, x, 12, 16.5, 56, txt, fc=fc, ec=ec, fs=8.2)
        draw_arrow(ax, x + 8.2, 76.7, x + 8.2, 68.5, style="<->", color=ec, lw=1.4)
    save_fig(fig, "fig6_1_storage_arch.png")


def fig6_2_gateway_seq():
    fig, ax = new_canvas(11, 6.4)
    actors = [("园区异构设备", 10), ("Netty IO线程", 30), ("虚拟线程调度器", 52), ("SPI与状态熵调频", 74), ("Kafka / TDengine", 91)]
    for name, x in actors:
        draw_box(ax, x - 7.5, 87, 15, 8, name, fc=NAVY, ec=NAVY, tc="white", fs=8.5, bold=True)
        ax.plot([x, x], [8, 86.7], linestyle="--", color=SLATE, linewidth=1.0, zorder=1)

    msgs = [
        (10, 30, 79, "1. 流式遥测 / Syslog Trap 报文到达", TEAL),
        (30, 52, 70, "2. 零拷贝解码并投递 Virtual Thread", NAVY),
        (52, 74, 61, "3. Java SPI 归一化为统一 YANG 指标", STEEL),
        (74, 74, 52, "4. 滑动窗口更新状态熵 H_t 并判定 Δt", AMBER),
        (74, 30, 43, "5. 若 H_t > θ2，时间轮下发 5s 升频轮询", CORAL),
        (30, 10, 34, "6. SNMP4J 异步非阻塞拉取细粒度指标", CORAL),
        (52, 91, 24, "7. 批量压缩异步写入 Kafka 与 TDengine", TEAL),
        (74, 52, 14, "8. 设备 CPU>75% 时触发背压降频保护", SLATE),
    ]
    for x1, x2, y, lbl, col in msgs:
        if x1 == x2:
            draw_box(ax, x1 - 11, y - 3.2, 22, 6.4, lbl, fc=FILL_AMBER, ec=AMBER, fs=7.8)
        else:
            draw_arrow(ax, x1, y, x2, y, color=col, lw=1.5, label=lbl, ly=y + 2.6, fs=8.0)
    save_fig(fig, "fig6_2_gateway_seq.png")


def fig6_3_healing_seq():
    fig, ax = new_canvas(11, 6.4)
    actors = [("ONNX/ST-GAT引擎", 10), ("KG-RAG服务", 30), ("安全护栏模块", 51), ("NETCONF4J引擎", 72), ("目标园区设备", 91)]
    for name, x in actors:
        draw_box(ax, x - 7.8, 87, 15.6, 8, name, fc=TEAL if x == 30 else NAVY, ec=NAVY, tc="white", fs=8.3, bold=True)
        ax.plot([x, x], [8, 86.7], linestyle="--", color=SLATE, linewidth=1.0, zorder=1)

    msgs = [
        (10, 30, 78, "1. 上报根因 Top-1 设备与异常表征", CORAL),
        (30, 30, 69, "2. Cypher 检索历史预案生成诊断报告", TEAL),
        (30, 51, 60, "3. 提交候选自愈动作 (如限速/Shutdown)", NAVY),
        (51, 51, 51, "4. 环路/失联/影响面评分校验", AMBER),
        (51, 72, 42, "5. 校验通过(高危经双人复核)触发执行", TEAL),
        (72, 91, 33, "6. <get-config> 备份并 <edit-config> 预提交", NAVY),
        (72, 91, 24, "7. <validate> 与 <commit confirmed=120s>", STEEL),
        (91, 10, 14, "8. 若120s内指标未恢复，自动触发配置回滚", CORAL),
    ]
    for x1, x2, y, lbl, col in msgs:
        if x1 == x2:
            draw_box(ax, x1 - 11.5, y - 3.2, 23, 6.4, lbl, fc=FILL_AMBER if col == AMBER else FILL_TEAL, ec=col, fs=7.8)
        else:
            draw_arrow(ax, x1, y, x2, y, color=col, lw=1.5, label=lbl, ly=y + 2.6, fs=8.0)
    save_fig(fig, "fig6_3_healing_seq.png")


if __name__ == "__main__":
    fig1_1_roadmap()
    fig2_1_campus_arch()
    fig2_2_protocols()
    fig3_1_usecase()
    fig3_2_system_arch()
    fig3_3_dataflow()
    fig4_1_yang_model()
    fig4_2_adaptive_fsm()
    fig4_3_topo_fusion()
    fig5_1_multimodal_ad()
    fig5_2_stgat_rca()
    fig5_3_kg_healing()
    fig6_1_storage_arch()
    fig6_2_gateway_seq()
    fig6_3_healing_seq()
    print("All 15 architectural/algorithmic diagrams generated successfully.")
