"""
필터 전/후 각도 데이터 비교 시각화 — 노이즈 구간 자동 확대
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

try:
    fm.fontManager.addfont("C:/Windows/Fonts/malgun.ttf")
    plt.rcParams["font.family"] = "Malgun Gothic"
except:
    pass
plt.rcParams["axes.unicode_minus"] = False

EPISODE = "episode_000"
RAW_PATH = f"C:/Users/parks/esp32_robot_arm/datasets/{EPISODE}/angles.json"

def filter_s6_noise(frames, jump_threshold=20, s6_threshold=1):
    frames = [list(f) for f in frames]
    for i in range(1, len(frames)):
        s6_delta = abs(frames[i][5] - frames[i-1][5])
        if s6_delta >= s6_threshold:
            for s in range(5):
                if abs(frames[i][s] - frames[i-1][s]) >= jump_threshold:
                    frames[i][s] = frames[i-1][s]
    return frames

def filter_spikes(frames, threshold=20):
    frames = [list(f) for f in frames]
    for i in range(1, len(frames) - 1):
        for s in range(6):
            delta_prev = abs(frames[i][s] - frames[i-1][s])
            delta_next = abs(frames[i][s] - frames[i+1][s])
            if delta_prev >= threshold and delta_next >= threshold:
                frames[i][s] = frames[i-1][s]
    return frames

with open(RAW_PATH) as f:
    data = json.load(f)
raw = data["frames"]

filtered = filter_spikes(filter_s6_noise(raw))
raw_arr = np.array(raw)
flt_arr = np.array(filtered)

# 노이즈 발생 구간 자동 탐지 (가장 큰 차이가 나는 구간)
diff = np.abs(raw_arr - flt_arr)
noise_frames = np.where(diff.sum(axis=1) > 5)[0]

if len(noise_frames) > 0:
    center = noise_frames[len(noise_frames) // 2]
    zoom_start = max(0, center - 60)
    zoom_end   = min(len(raw_arr), center + 60)
else:
    zoom_start, zoom_end = 0, min(120, len(raw_arr))

labels = ["S1", "S2", "S3", "S4", "S5", "S6"]

# ── Figure 1: 전체 구간 (S1~S5만) ──────────────────────────────────
fig1, axes1 = plt.subplots(5, 1, figsize=(14, 12), sharex=True)
fig1.suptitle("ADC 노이즈 필터 전/후 비교 — 전체 구간 (S1~S5)", fontsize=14, fontweight="bold")

for idx in range(5):
    ax = axes1[idx]
    ax.plot(raw_arr[:, idx], color="tomato",    linewidth=1.5, alpha=0.9, label="필터 전 (raw)")
    ax.plot(flt_arr[:, idx], color="steelblue", linewidth=1.5, alpha=0.9, label="필터 후")
    # 필터된 구간 배경 표시
    corrected = np.where(np.abs(raw_arr[:, idx] - flt_arr[:, idx]) > 2)[0]
    for fc in corrected:
        ax.axvspan(fc - 0.5, fc + 0.5, color="yellow", alpha=0.5)
    ax.set_ylabel(f"{labels[idx]} (°)", fontsize=10)
    ax.set_ylim(-5, 195)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)

axes1[-1].set_xlabel("프레임", fontsize=11)
plt.tight_layout()
fig1.savefig("C:/Users/parks/esp32_robot_arm/filter_full.png", dpi=150, bbox_inches="tight")
print("저장: filter_full.png")

# ── Figure 2: 노이즈 구간 확대 ────────────────────────────────────
fig2, axes2 = plt.subplots(5, 1, figsize=(12, 10), sharex=True)
fig2.suptitle(f"노이즈 구간 확대 (프레임 {zoom_start}~{zoom_end})", fontsize=14, fontweight="bold")

x = np.arange(zoom_start, zoom_end)
for idx in range(5):
    ax = axes2[idx]
    raw_z = raw_arr[zoom_start:zoom_end, idx]
    flt_z = flt_arr[zoom_start:zoom_end, idx]
    ax.plot(x, raw_z, "o-", color="tomato",    linewidth=2.0, markersize=3, alpha=0.9, label="필터 전 (raw)")
    ax.plot(x, flt_z, "o-", color="steelblue", linewidth=2.0, markersize=3, alpha=0.9, label="필터 후")
    # 보정된 포인트 강조
    for i, (r, f) in enumerate(zip(raw_z, flt_z)):
        if abs(r - f) > 2:
            ax.annotate("", xy=(x[i], f), xytext=(x[i], r),
                        arrowprops=dict(arrowstyle="->", color="orange", lw=2))
    ax.set_ylabel(f"{labels[idx]} (°)", fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)

axes2[-1].set_xlabel("프레임", fontsize=11)
plt.tight_layout()
fig2.savefig("C:/Users/parks/esp32_robot_arm/filter_zoom.png", dpi=150, bbox_inches="tight")
print("저장: filter_zoom.png")

print(f"노이즈 감지 프레임 수: {len(noise_frames)}개")
if len(noise_frames) > 0:
    print(f"확대 구간: {zoom_start}~{zoom_end} (중심: {center})")
