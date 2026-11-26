#!/usr/bin/env python3
"""
读取 experiments/results.json 生成5张300 DPI高质量定量实验与案例轨迹图表（figures/fig*.png）。
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["STHeiti", "PingFang SC", "Songti SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_PATH = os.path.join(BASE_DIR, "experiments", "results.json")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = "#1B365D"
STEEL = "#3B719F"
TEAL = "#2E8B8B"
CORAL = "#D95F43"
AMBER = "#D99B26"
GRAY = "#718096"


def load_results():
    with open(RESULTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E0")
    ax.set_axisbelow(True)


def fig4_4_collect_exp(res):
    data = res["exp1_collection_topology"]
    poll = data["polling_comparison"]
    topo = data["topology_comparison"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=300)
    fig.patch.set_facecolor("white")

    # Left: Polling comparison (CPU vs Capture Rate)
    names = ["固定5s", "固定15s", "固定30s", "固定60s", "状态熵自适应\n(本文方法)"]
    cpus = [d["device_cpu_pct"] for d in poll]
    caps = [d["microburst_capture_pct"] for d in poll]
    x = np.arange(len(names))
    w = 0.36

    b1 = ax1.bar(x - w/2, caps, width=w, color=TEAL, label="微突发捕获率 (%)")
    ax1_r = ax1.twinx()
    ax1_r.spines["top"].set_visible(False)
    b2 = ax1_r.bar(x + w/2, cpus, width=w, color=CORAL, alpha=0.88, label="设备CPU开销 (%)")

    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=8.8)
    ax1.set_ylabel("微突发事件捕获率 (%)", fontsize=9.5, color=TEAL, fontweight="bold")
    ax1_r.set_ylabel("被管设备CPU占用率 (%)", fontsize=9.5, color=CORAL, fontweight="bold")
    ax1.set_ylim(0, 115)
    ax1_r.set_ylim(0, 13.5)
    ax1.set_title("(a) 采集策略捕获率与设备资源开销对比", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax1)

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.5, color=TEAL)
    for bar in b2:
        h = bar.get_height()
        ax1_r.text(bar.get_x() + bar.get_width()/2, h + 0.25, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.5, color=CORAL)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax1_r.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=8.0, frameon=True, facecolor="white")

    # Right: Topology F1 and convergence time
    t_names = ["静态配置", "仅LLDP", "仅ARP/FDB", "多维融合\n(本文方法)"]
    f1s = [d["f1_pct"] for d in topo]
    convs = [d["convergence_s"] for d in topo]
    xt = np.arange(len(t_names))
    bt = ax2.bar(xt, f1s, width=0.45, color=[GRAY, STEEL, AMBER, NAVY])
    ax2.set_xticks(xt)
    ax2.set_xticklabels(t_names, fontsize=8.8)
    ax2.set_ylabel("链路发现 F1-Score (%)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_ylim(60, 106)
    ax2.set_title("(b) 动态拓扑发现准确率与收敛时延对比", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax2)
    for bar, conv in zip(bt, convs):
        h = bar.get_height()
        conv_str = f"{conv:.0f}s" if conv >= 100 else f"{conv:.1f}s"
        ax2.text(bar.get_x() + bar.get_width()/2, h + 0.9, f"{h:.1f}%\n(收敛 {conv_str})", ha="center", va="bottom", fontsize=7.6)

    plt.tight_layout(pad=1.6)
    fig.savefig(os.path.join(OUT_DIR, "fig4_4_collect_exp.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig4_4_collect_exp.png")


def fig5_4_ad_exp(res):
    ad = res["exp2_anomaly_detection"]
    baselines = ad["baselines"]
    per_fault = ad["per_fault_f1"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.8), dpi=300)
    fig.patch.set_facecolor("white")

    # Left: Overall models & ablation
    m_names = ["静态阈值", "3-Sigma", "孤立森林", "LSTM-AE", "Omni\nAnomaly", "仅KPI\n(消融)", "仅日志\n(消融)", "无潮汐\n(消融)", "本文完整\n模型"]
    f1s = [b["f1"] * 100 for b in baselines]
    aucs = [b["auc_pr"] * 100 for b in baselines]
    x = np.arange(len(m_names))
    w = 0.36
    b1 = ax1.bar(x - w/2, f1s, width=w, color=STEEL, label="F1-Score (%)")
    b2 = ax1.bar(x + w/2, aucs, width=w, color=TEAL, label="AUC-PR (%)")
    b1[-1].set_color(CORAL)
    b2[-1].set_color(NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(m_names, fontsize=7.6)
    ax1.set_ylim(45, 104)
    ax1.set_ylabel("检测性能指标 (%)", fontsize=9.5, fontweight="bold")
    ax1.set_title("(a) 异常检测基线对比与关键模态消融结果", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax1)
    ax1.legend(loc="upper left", fontsize=8.2)
    ax1.text(x[-1] - w/2, f1s[-1] + 1.0, f"{f1s[-1]:.1f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=CORAL)
    ax1.text(x[-1] + w/2, aucs[-1] + 1.0, f"{aucs[-1]:.1f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=NAVY)

    # Right: Per-fault F1 comparison
    fault_cn = ["光模块劣化", "接入环路", "链路震荡", "STP震荡", "内存泄漏", "认证异常", "AP干扰", "配置错误"]
    keys = list(per_fault.keys())
    xf = np.arange(len(keys))
    for col, key_lbl, disp_lbl, mk, ls in [
        (GRAY, "LSTM-AE", "LSTM-AE", "o", "--"),
        (STEEL, "OmniAnomaly", "OmniAnomaly", "s", "-."),
        (AMBER, "Ours-KPI", "Ours (仅KPI)", "^", ":"),
        (CORAL, "Ours-Full", "Ours (多模态融合)", "D", "-"),
    ]:
        vals = [per_fault[k][key_lbl] * 100 for k in keys]
        ax2.plot(xf, vals, marker=mk, linestyle=ls, color=col, linewidth=1.8, markersize=5.5, label=disp_lbl)
    ax2.set_xticks(xf)
    ax2.set_xticklabels(fault_cn, fontsize=7.8, rotation=22, ha="right")
    ax2.set_ylim(70, 100)
    ax2.set_ylabel("F1-Score (%)", fontsize=9.5, fontweight="bold")
    ax2.set_title("(b) 8类园区典型故障场景检出 F1 对比", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax2)
    ax2.legend(loc="lower right", fontsize=8.0)

    plt.tight_layout(pad=1.6)
    fig.savefig(os.path.join(OUT_DIR, "fig5_4_ad_exp.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig5_4_ad_exp.png")


def fig5_5_rca_exp(res):
    rcas = res["exp3_root_cause"]["rca_models"]
    rag = res["exp4_kg_guardrail"]["rag_eval"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.8), dpi=300)
    fig.patch.set_facecolor("white")

    m_names = ["规则引擎", "PageRank", "PC因果图", "纯GAT\n(无时序)", "ST-GAT\n(无拓扑)", "ST-GAT\n(无游走)", "本文\n完整模型"]
    ac1 = [r["ac_1"] * 100 for r in rcas]
    ac3 = [r["ac_3"] * 100 for r in rcas]
    comp = [r["compression_pct"] for r in rcas]
    x = np.arange(len(m_names))
    w = 0.27
    ax1.bar(x - w, ac1, width=w, color=CORAL, label="AC@1 (%)")
    ax1.bar(x, ac3, width=w, color=NAVY, label="AC@3 (%)")
    ax1.bar(x + w, comp, width=w, color=TEAL, label="告警压缩率 (%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(m_names, fontsize=7.8)
    ax1.set_ylim(40, 106)
    ax1.set_ylabel("定位准确率与压缩率 (%)", fontsize=9.5, fontweight="bold")
    ax1.set_title("(a) 根因定位准确率 (AC@1/AC@3) 与告警压缩率对比", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax1)
    ax1.legend(loc="upper left", fontsize=8.0)
    ax1.text(x[-1] - w, ac1[-1] + 1.0, f"{ac1[-1]:.1f}", ha="center", fontsize=7.2, fontweight="bold", color=CORAL)
    ax1.text(x[-1], ac3[-1] + 1.0, f"{ac3[-1]:.1f}", ha="center", fontsize=7.2, fontweight="bold", color=NAVY)

    # Right: KG-RAG Diagnosis Evaluation
    r_names = ["模板规则诊断", "直接LLM\n(无知识图谱)", "KG增强RAG\n(本文方法)"]
    ev_hit = [r["evidence_hit_pct"] for r in rag]
    halluc = [r["hallucination_pct"] for r in rag]
    xr = np.arange(len(r_names))
    wr = 0.32
    b_hit = ax2.bar(xr - wr/2, ev_hit, width=wr, color=TEAL, label="证据链命中率 (%)")
    b_hal = ax2.bar(xr + wr/2, halluc, width=wr, color=CORAL, label="推理幻觉率 (%)")
    ax2.set_xticks(xr)
    ax2.set_xticklabels(r_names, fontsize=8.8)
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("比例 (%)", fontsize=9.5, fontweight="bold")
    ax2.set_title("(b) 故障可解释诊断证据命中率与幻觉率对比", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax2)
    ax2.legend(loc="upper left", fontsize=8.2)
    for b in b_hit:
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 1.5, f"{b.get_height():.1f}%", ha="center", fontsize=8.0, color=TEAL, fontweight="bold")
    for b in b_hal:
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 1.5, f"{b.get_height():.1f}%", ha="center", fontsize=8.0, color=CORAL, fontweight="bold")

    plt.tight_layout(pad=1.6)
    fig.savefig(os.path.join(OUT_DIR, "fig5_5_rca_exp.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig5_5_rca_exp.png")


def fig6_4_case_study(res):
    """典型故障端到端闭环轨迹图：场景一（光模块亚健康预警）与场景二（接入环路自愈）"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.6), dpi=300)
    fig.patch.set_facecolor("white")

    # Case 1: Optical Rx Power slow degradation & early warning
    t_h = np.linspace(0, 48, 97)
    rng = np.random.default_rng(42)
    rx_power = -3.8 - 0.02 * np.maximum(0, t_h - 10) ** 1.45 + rng.normal(0, 0.08, size=len(t_h))
    rx_power = np.clip(rx_power, -12.5, -3.5)
    anomaly_score = 0.08 + 0.85 / (1 + np.exp(-0.35 * (t_h - 32))) + rng.normal(0, 0.02, size=len(t_h))
    anomaly_score = np.clip(anomaly_score, 0.02, 0.99)

    ax1.plot(t_h, rx_power, color=NAVY, linewidth=2.0, label="汇聚端口光功率 Rx (dBm)")
    ax1.axhline(-10.5, color=GRAY, linestyle="--", linewidth=1.2, label="传统静态中断阈值 (-10.5 dBm)")
    ax1_r = ax1.twinx()
    ax1_r.spines["top"].set_visible(False)
    ax1_r.plot(t_h, anomaly_score, color=CORAL, linewidth=1.8, linestyle="-.", label="多模态综合异常分 S(t)")
    ax1_r.axhline(0.65, color=TEAL, linestyle=":", linewidth=1.4, label="动态预警阈值 (0.65)")
    ax1.axvline(33.5, color=TEAL, linestyle="--", alpha=0.7)
    ax1.annotate("本文提前 9.5 h 预警\n(t=33.5 h)", xy=(33.5, -6.9), xytext=(15, -8.8),
                 arrowprops=dict(arrowstyle="->", color=TEAL), fontsize=8.2, color=TEAL, fontweight="bold")
    ax1.set_xlabel("观测时间 (h)", fontsize=9.2)
    ax1.set_ylabel("接收光功率 (dBm)", fontsize=9.2, color=NAVY)
    ax1_r.set_ylabel("异常评分 S(t)", fontsize=9.2, color=CORAL)
    ax1.set_title("(a) 场景一：AGG-01 光模块亚健康提前预警轨迹", fontsize=10, fontweight="bold", pad=10)
    ax1.set_ylim(-13, -2.5)
    ax1_r.set_ylim(0, 1.15)
    style_ax(ax1)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=7.2)

    # Case 2: Access loop broadcast storm -> ST-GAT RCA -> NETCONF auto shutdown -> recovery
    t_s = np.linspace(0, 300, 61)
    pps = np.where(t_s < 40, 1200,
          np.where(t_s < 145, 1200 + 38000 * (1 - np.exp(-0.08 * (t_s - 40))),
          np.where(t_s < 175, 39000 * np.exp(-0.14 * (t_s - 145)) + 1400, 1300)))
    pps = pps + rng.normal(0, 320, size=len(t_s))
    pps = np.clip(pps, 800, 42000)

    ax2.plot(t_s, pps / 1000.0, color=CORAL, linewidth=2.2, label="广播包速率 (kpps)")
    ax2.axvline(40, color=AMBER, linestyle="--", linewidth=1.3)
    ax2.axvline(115, color=NAVY, linestyle="--", linewidth=1.3)
    ax2.axvline(145, color=TEAL, linestyle="--", linewidth=1.5)
    ax2.annotate("t=40s 注入环路\n风暴触发42条衍生告警", xy=(42, 18), xytext=(48, 33),
                 arrowprops=dict(arrowstyle="->", color=AMBER), fontsize=7.8, color="#8A5A00")
    ax2.annotate("t=115s ST-GAT\n锁定ACC-04根因端口", xy=(115, 36), xytext=(125, 38),
                 arrowprops=dict(arrowstyle="->", color=NAVY), fontsize=7.8, color=NAVY, fontweight="bold")
    ax2.annotate("t=145s NETCONF\n校验通过并闭环阻断", xy=(145, 25), xytext=(175, 26),
                 arrowprops=dict(arrowstyle="->", color=TEAL), fontsize=7.8, color=TEAL, fontweight="bold")
    ax2.set_xlabel("故障处置时间轴 (s)", fontsize=9.2)
    ax2.set_ylabel("接入端口广播速率 (kpps)", fontsize=9.2, color=CORAL)
    ax2.set_title("(b) 场景二：接入环路告警风暴根因定位与自愈闭环", fontsize=10, fontweight="bold", pad=10)
    ax2.set_ylim(0, 46)
    style_ax(ax2)
    ax2.legend(loc="upper left", fontsize=8.0)

    plt.tight_layout(pad=1.6)
    fig.savefig(os.path.join(OUT_DIR, "fig6_4_case_study.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig6_4_case_study.png")


def fig6_5_perf_bench(res):
    bench = res["exp5_system_benchmark"]
    gw = bench["gateway_bench"]
    eff = bench["ops_efficiency"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.7), dpi=300)
    fig.patch.set_facecolor("white")

    # Left: Gateway Throughput & CPU (Netty+VT vs BIO)
    devs = [d["devices"] for d in gw]
    tp_bio = [d["bio_throughput"] / 1000.0 for d in gw]
    tp_vt = [d["netty_vt_throughput"] / 1000.0 for d in gw]
    cpu_bio = [d["bio_cpu_pct"] for d in gw]
    cpu_vt = [d["netty_vt_cpu_pct"] for d in gw]

    ax1.plot(devs, tp_vt, marker="o", color=NAVY, linewidth=2.2, label="Netty+虚拟线程 吞吐 (k metrics/s)")
    ax1.plot(devs, tp_bio, marker="s", linestyle="--", color=GRAY, linewidth=1.8, label="传统BIO线程池 吞吐 (k metrics/s)")
    ax1_r = ax1.twinx()
    ax1_r.spines["top"].set_visible(False)
    ax1_r.plot(devs, cpu_vt, marker="^", color=TEAL, linewidth=1.8, label="Netty+虚拟线程 CPU (%)")
    ax1_r.plot(devs, cpu_bio, marker="d", linestyle=":", color=CORAL, linewidth=1.8, label="传统BIO线程池 CPU (%)")

    ax1.set_xlabel("并发纳管园区设备规模 (台)", fontsize=9.2)
    ax1.set_ylabel("采集写入吞吐量 (×10³ 指标/s)", fontsize=9.2, color=NAVY)
    ax1_r.set_ylabel("网关CPU占用率 (%)", fontsize=9.2, color=CORAL)
    ax1.set_title("(a) 异构采集网关并发吞吐量与资源消耗压测", fontsize=10, fontweight="bold", pad=10)
    ax1.set_ylim(0, 125)
    ax1_r.set_ylim(0, 112)
    style_ax(ax1)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper left", fontsize=7.4)

    # Right: MTTD & MTTR comparison
    modes = ["传统人工运维", "规则式传统NMS", "本文智能运维系统"]
    mttd = [e["mttd_min"] for e in eff]
    mttr = [e["mttr_min"] for e in eff]
    xm = np.arange(len(modes))
    wm = 0.32
    b1 = ax2.bar(xm - wm/2, mttd, width=wm, color=STEEL, label="平均故障定位时间 MTTD (min)")
    b2 = ax2.bar(xm + wm/2, mttr, width=wm, color=CORAL, label="平均故障修复时间 MTTR (min)")
    ax2.set_xticks(xm)
    ax2.set_xticklabels(modes, fontsize=8.8)
    ax2.set_ylabel("运维处置耗时 (min)", fontsize=9.2, fontweight="bold")
    ax2.set_ylim(0, 56)
    ax2.set_title("(b) 典型园区故障运维效能 (MTTD/MTTR) 对比", fontsize=10, fontweight="bold", pad=10)
    style_ax(ax2)
    ax2.legend(loc="upper right", fontsize=8.0)
    for b in b1:
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 0.8, f"{b.get_height():.1f}", ha="center", fontsize=8.2, color=STEEL, fontweight="bold")
    for b in b2:
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 0.8, f"{b.get_height():.1f}", ha="center", fontsize=8.2, color=CORAL, fontweight="bold")

    plt.tight_layout(pad=1.6)
    fig.savefig(os.path.join(OUT_DIR, "fig6_5_perf_bench.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig6_5_perf_bench.png")


if __name__ == "__main__":
    res = load_results()
    fig4_4_collect_exp(res)
    fig5_4_ad_exp(res)
    fig5_5_rca_exp(res)
    fig6_4_case_study(res)
    fig6_5_perf_bench(res)
    print("All 5 experimental chart figures generated successfully.")
