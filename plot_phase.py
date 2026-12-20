"""
Phase Conditioning 시각화 — S1 각도 위에 phase 구간 색상 표시
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from pathlib import Path

try:
    fm.fontManager.addfont("C:/Windows/Fonts/malgun.ttf")
    plt.rcParams["font.family"] = "Malgun Gothic"
except:
    pass
plt.rcParams["axes.unicode_minus"] = False

DATASET_DIR = Path("C:/Users/parks/esp32_robot_arm/datasets")

PHASE_COLORS = {1: "#4CAF50", 2: "#2196F3", 3: "#FF9800", 4: "#E91E63"}
PHASE_LABELS = {1: "Phase 1\n잡기/들기", 2: "Phase 2\n입쪽이동", 3: "Phase 3\n복귀", 4: "Phase 4\n내려놓기"}

def moving_avg(arr, w=9):
    result = []
    for i in range(len(arr)):
        s = max(0, i - w // 2)
        e = min(len(arr), i + w // 2 + 1)
        result.append(sum(arr[s:e]) / (e - s))
    return result

# phase가 포함된 에피소드 찾기
ep_dir = None
for ep in sorted(DATASET_DIR.glob("episode_*")):
    af = ep / "angles.json"
    if not af.exists():
        continue
    with open(af) as f:
        d = json.load(f)
    if len(d["frames"][0]) >= 7:
        ep_dir = ep
        frames = d["frames"]
        break

if ep_dir is None:
    print("7차원(phase 포함) 에피소드 없음 — add_phases.py 먼저 실행 필요")
    exit()

arr = np.array(frames)
n = len(arr)
phases = arr[:, 6].astype(int)
x = np.arange(n)

# ── 그래프 ──────────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(14, 10))
fig.suptitle(f"Phase Conditioning 시각화 ({ep_dir.name}, {n}프레임)",
             fontsize=14, fontweight="bold", y=0.98)

# phase 경계 찾기
boundaries = [0]
for i in range(1, n):
    if phases[i] != phases[i-1]:
        boundaries.append(i)
boundaries.append(n)

def shade_phases(ax):
    for i in range(len(boundaries) - 1):
        s, e = boundaries[i], boundaries[i+1]
        p = phases[s]
        ax.axvspan(s, e, alpha=0.15, color=PHASE_COLORS[p], label=f"_p{p}")
    # 경계선
    for b in boundaries[1:-1]:
        ax.axvline(b, color="gray", linewidth=1.0, linestyle="--", alpha=0.6)

# ── 서브플롯 1: S1 + Phase 구간 ────────────────────────────────────
ax1 = axes[0]
shade_phases(ax1)
ax1.plot(x, arr[:, 0], color="#c0392b", linewidth=2.0, label="S1 각도")
ax1.plot(x, moving_avg(arr[:, 0].tolist(), 9), color="#7f0000",
         linewidth=1.2, linestyle="--", alpha=0.7, label="S1 이동평균")
ax1.set_ylabel("각도 (°)", fontsize=11)
ax1.set_title("S1 (기저 관절) — Phase 전환 기준 축", fontsize=11)
ax1.set_ylim(0, 195)
ax1.legend(loc="upper right", fontsize=9)
ax1.grid(True, alpha=0.3)

# phase 레이블 상단에 표시
for i in range(len(boundaries) - 1):
    s, e = boundaries[i], boundaries[i+1]
    p = phases[s]
    mid = (s + e) / 2
    ax1.text(mid, 183, f"P{p}", ha="center", va="top", fontsize=10,
             fontweight="bold", color=PHASE_COLORS[p])

# ── 서브플롯 2: S2~S5 전체 ─────────────────────────────────────────
ax2 = axes[1]
shade_phases(ax2)
servo_colors = ["#3498db", "#2ecc71", "#f39c12", "#9b59b6"]
for i, (cidx, clr) in enumerate(zip([1, 2, 3, 4], servo_colors)):
    ax2.plot(x, arr[:, cidx], color=clr, linewidth=1.5, alpha=0.85, label=f"S{cidx+1}")
ax2.set_ylabel("각도 (°)", fontsize=11)
ax2.set_title("S2~S5 관절 각도", fontsize=11)
ax2.set_ylim(0, 195)
ax2.legend(loc="upper right", fontsize=9, ncol=2)
ax2.grid(True, alpha=0.3)

# ── 서브플롯 3: Phase 값 자체 ─────────────────────────────────────
ax3 = axes[2]
for i in range(len(boundaries) - 1):
    s, e = boundaries[i], boundaries[i+1]
    p = phases[s]
    ax3.fill_between(x[s:e], 0, phases[s:e],
                     color=PHASE_COLORS[p], alpha=0.7, label=f"Phase {p}: {PHASE_LABELS[p].split(chr(10))[1]}")
ax3.set_ylabel("Phase", fontsize=11)
ax3.set_xlabel("프레임 (30fps)", fontsize=11)
ax3.set_title("Phase 값 (7번째 차원)", fontsize=11)
ax3.set_ylim(0, 5)
ax3.set_yticks([1, 2, 3, 4])
ax3.set_yticklabels(["P1\n잡기/들기", "P2\n입쪽이동", "P3\n복귀", "P4\n내려놓기"], fontsize=8)
ax3.grid(True, alpha=0.3)

# 범례 (중복 제거)
handles = [plt.Rectangle((0,0),1,1, color=PHASE_COLORS[p], alpha=0.7)
           for p in [1, 2, 3, 4]]
lbls = [f"Phase {p}: {PHASE_LABELS[p].split(chr(10))[1]}" for p in [1, 2, 3, 4]]
ax3.legend(handles, lbls, loc="upper right", fontsize=9, ncol=2)

plt.tight_layout()
out = "C:/Users/parks/esp32_robot_arm/phase_visualization.png"
plt.savefig(out, dpi=150, bbox_inches="tight")
print(f"저장 완료: {out}")
print(f"에피소드: {ep_dir.name}, 프레임: {n}")
print("Phase 분포:", {p: int((phases==p).sum()) for p in [1,2,3,4]})
