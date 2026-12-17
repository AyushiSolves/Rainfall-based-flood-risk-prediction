import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=220)
ax.set_xlim(0, 10.5)
ax.set_ylim(0, 5.4)
ax.axis('off')

def box(x, y, w, h, title, lines, edge='#0F766E', fill='#F8FAFC', title_bg='#0B3B49'):
    outer = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.04,rounding_size=0.12',
                           facecolor=fill, edgecolor=edge, linewidth=1.6)
    ax.add_patch(outer)
    hdr = FancyBboxPatch((x, y + h - 0.42), w, 0.42, boxstyle='round,pad=0.04,rounding_size=0.10',
                         facecolor=title_bg, edgecolor=edge, linewidth=1.0)
    ax.add_patch(hdr)
    ax.text(x + w/2, y + h - 0.21, title, ha='center', va='center',
            color='white', fontsize=9.5, fontweight='bold', family='sans-serif')
    body_y = y + h - 0.68
    for ln in lines:
        ax.text(x + 0.12, body_y, ln, ha='left', va='top',
                color='#0F172A', fontsize=8.3, family='sans-serif')
        body_y -= 0.28

def arrow(x1, y1, x2, y2, color='#334155'):
    arr = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>,head_width=0.28,head_length=0.45',
                          color=color, linewidth=1.6, mutation_scale=12)
    ax.add_patch(arr)

# Title
ax.text(5.25, 5.15, 'Proposed Hybrid Flood Risk Prediction Architecture (GRP-05)',
        ha='center', va='center', fontsize=12.5, fontweight='bold', color='#0B3B49')

# Layer 1: Data Sources
box(0.25, 3.15, 2.35, 1.62, '1A. INDOFLOODS Data', [
    '• 873 Central India events',
    '• 7 gauges (Godavari, Tapi,',
    '  Narmada basins)',
    '• CWC Warning/Danger labels'
], edge='#1D4ED8', fill='#EFF6FF', title_bg='#1E3A8A')

box(0.25, 0.65, 2.35, 1.62, '1B. NASA POWER API', [
    '• Daily weather (1981-2019)',
    '• PRECTOTCORR (rain, mm)',
    '• T2M (temp) & RH2M (%)',
    '• Monsoon filter: Jun-Oct'
], edge='#0F766E', fill='#F0FDFA', title_bg='#0F766E')

# Layer 2: Hybrid Feature Engine
box(3.05, 1.55, 2.35, 2.65, '2. Feature Hybridization', [
    '• Short rain: rain_t0, rain_t-1',
    '• Rolling windows:',
    '  3-day, 7-day, 15-day sum',
    '• Weather: T2M, RH2M, month',
    '• Spatial: lat, lon, Basin',
    '  (one-hot: 3 basins)',
    '• Chronological 80/20 split'
], edge='#D97706', fill='#FFFBEB', title_bg='#B45309')

# Layer 3: Dual Modeling Tracks
box(5.85, 3.05, 2.25, 1.72, '3A. Part A: Event Severity', [
    '• 873 flood events only',
    '• T1d..T10d + catchment',
    '• 4 classes: Low, Mod,',
    '  High, Severe'
], edge='#475569', fill='#F8FAFC', title_bg='#334155')

box(5.85, 0.65, 2.25, 2.02, '3B. Part B: Daily Forecast', [
    '• 41,625 daily rows (day t->t+1)',
    '• DT + RF (balanced_subsample)',
    '• Gradient Boosting:',
    '  Unweighted vs Balanced w_c',
    '• 5-class & 3-class merged'
], edge='#0F766E', fill='#ECFDF5', title_bg='#0B3B49')

# Layer 4: Evaluation & Outputs
box(8.5, 1.45, 1.78, 2.75, '4. Evaluation', [
    '• Macro-F1 Score',
    '• Severe Precision',
    '  & Recall',
    '• New Flood Onset',
    '  Recall (t0=0, t1>0)',
    '• Rainfall Window',
    '  Ablation Study'
], edge='#DC2626', fill='#FEF2F2', title_bg='#991B1B')

# Arrows
arrow(2.64, 3.95, 3.01, 3.35)
arrow(2.64, 1.45, 3.01, 2.25)
arrow(5.44, 3.35, 5.81, 3.9)
arrow(5.44, 2.25, 5.81, 1.65)
arrow(8.14, 3.9, 8.46, 3.25)
arrow(8.14, 1.65, 8.46, 2.35)

plt.tight_layout()
plt.savefig('chart_architecture.png', dpi=220, bbox_inches='tight')
plt.close()
print('Saved chart_architecture.png')
