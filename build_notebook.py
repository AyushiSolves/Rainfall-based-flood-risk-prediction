import json
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

cells.append(nbf.v4.new_markdown_cell(
"""# Rainfall-Based Next-Day Flood Risk Prediction
**Author:** Ayushi Agrawal  
**Data:** INDOFLOODS (Central India: 873 events, excluding Ganga/Brahmaputra) + NASA POWER daily weather  

- **Part A** predicts flood severity (`Low`, `Moderate`, `High`, `Severe`) from pre-flood rainfall (`T1d` to `T10d`) and catchment traits.
- **Part B** expands to all June-Oct days across 7 gauges using NASA POWER weather + `Basin`, evaluates both **5-class** (`No flood`, `Low`, `Moderate`, `High`, `Severe`) and **3-class merged** (`No flood`, `Flood`, `Severe`), adds balanced weights to Gradient Boosting, reports **new flood onset recall**, and compares rainfall time windows (`1d` vs `3d` vs `7d` vs `10d/15d`).
- **Limitation:** `river_gauge_lag1` is omitted because INDOFLOODS provides event peak levels rather than daily gauge water-level time series."""
))

cells.append(nbf.v4.new_code_cell(
"""import os, json, warnings
import numpy as np
import pandas as pd
import requests
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix, f1_score, recall_score, precision_score
from sklearn.utils.class_weight import compute_sample_weight

warnings.filterwarnings('ignore')

DRIVE_DIR = '/content/drive/MyDrive/FloodRisk_Prediction'
try:
    import google.colab  # noqa: F401
    IN_COLAB = True
    if not os.path.exists('/content/drive/MyDrive'):
        from google.colab import drive
        drive.mount('/content/drive')
except ImportError:
    IN_COLAB = False

def find_file(name, required=True):
    paths = [
        name,
        os.path.join(DRIVE_DIR, name),
        os.path.join('/content/drive/MyDrive', name),
        os.path.join('/', name),
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    if required:
        raise FileNotFoundError(
            f'Missing {name}. Upload it to Google Drive folder "FloodRisk_Prediction" (MyDrive/FloodRisk_Prediction/{name}) or Colab Files.'
        )
    return None

ev = pd.read_csv(find_file('flood_dataset_central_india.csv'))
meta = pd.read_csv(find_file('metadata_indofloods.csv'))
ev['Station'] = ev['Station'].str.strip()
ev['Basin'] = ev['Basin'].str.strip()
print('Events shape:', ev.shape)
print('Basins:', ev['Basin'].value_counts().to_dict())
print(ev['flood_risk_level'].value_counts())

plt.rcParams.update({'font.size': 10.5, 'axes.edgecolor': '#CBD5E1', 'axes.linewidth': 0.8})

# Chart 1 (Overview): Central India Flood Events by Basin & Severity
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.0))
sev_order = ['Low', 'Moderate', 'High', 'Severe']
sev_colors = {'Low': '#FACC15', 'Moderate': '#FB923C', 'High': '#EF4444', 'Severe': '#991B1B'}
ct = pd.crosstab(ev['Basin'], ev['flood_risk_level']).reindex(columns=sev_order, fill_value=0)
ct = ct.loc[ct.sum(axis=1).sort_values(ascending=False).index]
bottom = np.zeros(len(ct))
bx = np.arange(len(ct))
for sev in sev_order:
    vals = ct[sev].values
    axes[0].bar(bx, vals, bottom=bottom, label=sev, color=sev_colors[sev], width=0.55)
    bottom += vals
for i, tot in enumerate(bottom):
    axes[0].text(i, tot + 10, f'{int(tot)}', ha='center', va='bottom', fontweight='bold', fontsize=9.5)
axes[0].set_xticks(bx); axes[0].set_xticklabels(ct.index)
axes[0].set_ylim(0, bottom.max() + 65)
axes[0].set_ylabel('Flood Events')
axes[0].set_title('Central India Events by Basin & Severity (n=873)')
axes[0].legend(frameon=False, ncol=2, loc='upper right', fontsize=9)
axes[0].grid(axis='y', linestyle='--', alpha=0.35)

tot_sev = ev['flood_risk_level'].value_counts().reindex(sev_order)
sx = np.arange(len(sev_order))
sb = axes[1].bar(sx, tot_sev.values, color=[sev_colors[s] for s in sev_order], width=0.55)
for bar in sb:
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 8, f'{int(bar.get_height())}', ha='center', va='bottom', fontweight='bold', fontsize=9.5)
axes[1].set_xticks(sx); axes[1].set_xticklabels(sev_order)
axes[1].set_ylim(0, tot_sev.max() + 60)
axes[1].set_ylabel('Flood Events')
axes[1].set_title('Part A Label Distribution (4 Classes)')
axes[1].grid(axis='y', linestyle='--', alpha=0.35)
plt.tight_layout()
plt.savefig('chart_basin_overview.png', dpi=180)
plt.show()"""
))

cells.append(nbf.v4.new_markdown_cell(
"""## Part A: Flood Event Severity (`Low`, `Moderate`, `High`, `Severe`) & `T1d` vs `T3d` vs `T10d` Study
Labels come from official CWC thresholds: **Severe** = peak above danger level; below it, the warning-to-danger gap is split in thirds (`Low`, `Moderate`, `High`). Chronological 80/20 split by `Start Date`."""
))

cells.append(nbf.v4.new_code_cell(
"""rain_cols = [f'T{i}d' for i in range(1, 11)]
cat_cols = [
    'Stream Order', 'Drainage Area', 'Catchment Relief', 'Relief Ratio',
    'Drainage Density', 'Annual Precipitation', 'Precipitation Seasonality',
    'Annual Mean Temperature', 'Population Density', 'Urban percentage', 'Road Density'
]
base_a = ['month', 'latitude', 'longitude'] + cat_cols
fs_a = rain_cols + base_a

a = ev.sort_values('Start Date').reset_index(drop=True)
cut_a = int(len(a) * 0.8)
tr_a, te_a = a.iloc[:cut_a], a.iloc[cut_a:]
med_a = tr_a[fs_a].median()
X_tr_a, X_te_a = tr_a[fs_a].fillna(med_a), te_a[fs_a].fillna(med_a)
y_tr_a, y_te_a = tr_a['flood_risk_level'], te_a['flood_risk_level']

sw_a = compute_sample_weight('balanced', y_tr_a)
models_a = {
    'DecisionTree': (DecisionTreeClassifier(max_depth=6, class_weight='balanced', random_state=0), None),
    'RandomForest': (RandomForestClassifier(400, class_weight='balanced', min_samples_leaf=2, random_state=0, n_jobs=-1), None),
    'GradientBoosting (unweighted)': (GradientBoostingClassifier(random_state=0), None),
    'GradientBoosting (balanced)': (GradientBoostingClassifier(random_state=0), sw_a),
}

part_a_results = {}
for name, (clf, sw) in models_a.items():
    clf.fit(X_tr_a, y_tr_a, sample_weight=sw) if sw is not None else clf.fit(X_tr_a, y_tr_a)
    pred = clf.predict(X_te_a)
    mf1 = round(float(f1_score(y_te_a, pred, average='macro')), 3)
    part_a_results[name] = {'macro_f1': mf1}
    print(f'{name}: macro-F1 = {mf1}')

print('\\nBalanced GradientBoosting classification report (Part A):')
print(classification_report(y_te_a, pred, zero_division=0))

# Part A Rainfall Window Comparison: T1d vs T3d vs T7d vs T10d vs All (T1d..T10d)
window_sets_a = {
    'T1d only': ['T1d'],
    'T3d only': ['T3d'],
    'T7d only': ['T7d'],
    'T10d only': ['T10d'],
    'All (T1d-T10d)': rain_cols,
}
win_rows_a = []
for wname, rcols in window_sets_a.items():
    cols = rcols + base_a
    m_tr, m_te = tr_a[cols].fillna(med_a[cols]), te_a[cols].fillna(med_a[cols])
    row = {'window': wname}
    for mname, clf, sw in [
        ('DecisionTree', DecisionTreeClassifier(max_depth=6, class_weight='balanced', random_state=0), None),
        ('RandomForest', RandomForestClassifier(400, class_weight='balanced', min_samples_leaf=2, random_state=0, n_jobs=-1), None),
        ('GradientBoosting', GradientBoostingClassifier(random_state=0), sw_a),
    ]:
        clf.fit(m_tr, y_tr_a, sample_weight=sw) if sw is not None else clf.fit(m_tr, y_tr_a)
        p = clf.predict(m_te)
        row[mname] = round(float(f1_score(y_te_a, p, average='macro')), 3)
    win_rows_a.append(row)

win_df_a = pd.DataFrame(win_rows_a)
print('\\nPart A Rainfall Window Comparison (Macro-F1):')
print(win_df_a.to_string(index=False))

# Chart 2 (Part A): T1d vs T3d vs T7d vs T10d vs All
fig, ax = plt.subplots(figsize=(8.2, 4.1))
ax_x = np.arange(len(win_df_a))
a_colors = {'DecisionTree': '#94A3B8', 'RandomForest': '#0F766E', 'GradientBoosting': '#D97706'}
for idx_m, mname in enumerate(['DecisionTree', 'RandomForest', 'GradientBoosting']):
    vals = win_df_a[mname].values
    bars = ax.bar(ax_x + (idx_m - 1) * 0.25, vals, width=0.24, label=mname, color=a_colors[mname])
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.005, f'{bar.get_height():.3f}', ha='center', va='bottom', fontsize=8.2)
ax.axhline(0.25, color='#DC2626', linestyle='--', linewidth=1.1, label='Random Chance (0.25)')
ax.set_xticks(ax_x); ax.set_xticklabels(win_df_a['window'], fontsize=9.5)
ax.set_ylim(0, win_df_a[['DecisionTree', 'RandomForest', 'GradientBoosting']].values.max() + 0.09)
ax.set_ylabel('4-Class Macro-F1')
ax.set_title('Part A: Pre-Flood Rainfall Window Study (T1d vs T3d vs T7d vs T10d)')
ax.legend(frameon=False, loc='upper center', ncol=4, fontsize=8.5)
ax.grid(axis='y', linestyle='--', alpha=0.35)
plt.tight_layout()
plt.savefig('chart_part_a_windows.png', dpi=180)
plt.show()"""
))

cells.append(nbf.v4.new_markdown_cell(
"""## Part B: Daily Next-Day Flood Prediction (June-Oct, 7 Stations + `Basin`)
Daily weather (`PRECTOTCORR`, `T2M`, `RH2M`) from NASA POWER is aligned with INDOFLOODS flood events so day `t` uses only rainfall up to day `t` to predict whether day `t+1` has a flood (`No flood`, `Low`, `Moderate`, `High`, `Severe`). `flood_today` is recorded solely to measure **new flood onset recall** (days when today is normal and tomorrow floods), never as a training input."""
))

cells.append(nbf.v4.new_code_cell(
"""CLASSES_5 = ['No flood', 'Low', 'Moderate', 'High', 'Severe']
CLASSES_3 = ['No flood', 'Flood', 'Severe']
MERGE_3 = {'No flood': 'No flood', 'Low': 'Flood', 'Moderate': 'Flood', 'High': 'Flood', 'Severe': 'Severe'}
STATIONS = ['Burhanpur', 'Pauni', 'Jagdalpur', 'Yerli', 'Hoshangabad', 'Bamni (balharsha)', 'Barmanghat']

def build_station(w, events, gstart, gend):
    d = w[['PRECTOTCORR', 'T2M', 'RH2M']].copy()
    d.columns = ['rain_t0', 'T2M', 'RH2M']
    d['rain_t-1'] = d['rain_t0'].shift(1)
    for k in (3, 7, 15):
        d[f'rain_cum_{k}d'] = d['rain_t0'].rolling(k).sum()
    d['month'] = d.index.month
    rank = {c: i for i, c in enumerate(CLASSES_5)}
    sev = pd.Series(0, index=d.index)
    for _, e in events.iterrows():
        s = pd.to_datetime(e['Start Date'])
        n = int(e['duration_days'])
        idx = pd.date_range(s, periods=max(n, 1)).intersection(d.index)
        sev.loc[idx] = np.maximum(sev.loc[idx], rank[e['flood_risk_level']])
    d['flood_today'] = (sev > 0).astype(int)
    d['sev_next'] = sev.shift(-1)
    d = d[(d.index >= gstart) & (d.index <= gend) & d['month'].between(6, 10)].dropna()
    d['flood_next_day'] = d['sev_next'].astype(int).map(dict(enumerate(CLASSES_5)))
    return d.drop(columns='sev_next')

def nasa(lat, lon, start='19810101', end='20201231'):
    u = ('https://power.larc.nasa.gov/api/temporal/daily/point?parameters=PRECTOTCORR,T2M,RH2M'
         f'&community=AG&longitude={lon}&latitude={lat}&start={start}&end={end}&format=JSON')
    j = requests.get(u, timeout=180).json()['properties']['parameter']
    w = pd.DataFrame(j)
    w.index = pd.to_datetime(w.index, format='%Y%m%d')
    return w.replace(-999, np.nan)

cached_daily = find_file('daily_flood_dataset_v2.csv', required=False)
if cached_daily:
    daily = pd.read_csv(cached_daily, index_col=0, parse_dates=True)
    print(f'Loaded cached {cached_daily}:', daily.shape)
else:
    frames = []
    for s in STATIONS:
        e = ev[ev['Station'] == s]
        if e.empty:
            print('Missing station:', s)
            continue
        g = meta[meta['GaugeID'] == e['GaugeID'].iloc[0]].iloc[0]
        w = nasa(e['latitude'].iloc[0], e['longitude'].iloc[0])
        d = build_station(w, e, g['Start_date'], g['End_date'])
        d['station'] = s
        d['basin'] = e['Basin'].iloc[0]
        d['latitude'] = e['latitude'].iloc[0]
        d['longitude'] = e['longitude'].iloc[0]
        frames.append(d)
        print(s, f'({d["basin"].iloc[0]})', len(d), d['flood_next_day'].value_counts().to_dict())
    daily = pd.concat(frames).sort_index()
    daily.to_csv('daily_flood_dataset_v2.csv')
    if IN_COLAB and os.path.isdir(DRIVE_DIR):
        daily.to_csv(os.path.join(DRIVE_DIR, 'daily_flood_dataset_v2.csv'))

daily['flood_next_3'] = daily['flood_next_day'].map(MERGE_3)
basin_dummies = pd.get_dummies(daily['basin'], prefix='basin', dtype=int)
for col in basin_dummies.columns:
    daily[col] = basin_dummies[col]
basin_cols = sorted(list(basin_dummies.columns))

print('\\nTotal rows:', len(daily), '| Date range:', daily.index.min().date(), 'to', daily.index.max().date())
print('5-class counts:', daily['flood_next_day'].value_counts().to_dict())
print('3-class counts:', daily['flood_next_3'].value_counts().to_dict())
print('Basin columns:', basin_cols)"""
))

cells.append(nbf.v4.new_code_cell(
"""# Chronological 80/20 split (matching original notebook)
cut_b = daily.index[int(len(daily) * 0.8)]
tr_b = daily[daily.index < cut_b].copy()
te_b = daily[daily.index >= cut_b].copy()
print(f'Train: {len(tr_b)} rows ({tr_b.index.min().date()} to {tr_b.index.max().date()})')
print(f'Test : {len(te_b)} rows ({te_b.index.min().date()} to {te_b.index.max().date()})')

rain_fs2 = ['rain_t0', 'rain_t-1', 'rain_cum_3d', 'rain_cum_7d', 'rain_cum_15d']
other_fs2 = ['T2M', 'RH2M', 'month', 'latitude', 'longitude'] + basin_cols
fs2 = rain_fs2 + other_fs2

def eval_models(target_col, class_order, tag):
    y_tr, y_te = tr_b[target_col], te_b[target_col]
    sw = compute_sample_weight('balanced', y_tr)
    onset_mask = (te_b['flood_today'] == 0) & (y_te != 'No flood')
    onset_sev_mask = (te_b['flood_today'] == 0) & (y_te == 'Severe')
    any_flood_mask = (y_te != 'No flood')

    specs = {
        'DecisionTree': (DecisionTreeClassifier(max_depth=8, class_weight='balanced', random_state=0), None),
        'RandomForest': (RandomForestClassifier(400, class_weight='balanced_subsample', min_samples_leaf=3, random_state=0, n_jobs=-1), None),
        'GradientBoosting (unweighted)': (GradientBoostingClassifier(random_state=0), None),
        'GradientBoosting (balanced)': (GradientBoostingClassifier(random_state=0), sw),
    }
    rows = []
    preds = {}
    fitted = {}
    print(f'\\n================ {tag} ================')
    print(f'Test flood days: {int(any_flood_mask.sum())} | New flood onsets: {int(onset_mask.sum())} | Onset-to-Severe: {int(onset_sev_mask.sum())}')
    for mname, (clf, w) in specs.items():
        clf.fit(tr_b[fs2], y_tr, sample_weight=w) if w is not None else clf.fit(tr_b[fs2], y_tr)
        p = clf.predict(te_b[fs2])
        preds[mname] = p
        fitted[mname] = clf
        mf1 = f1_score(y_te, p, average='macro', zero_division=0)
        sev_rec = recall_score(y_te == 'Severe', p == 'Severe', zero_division=0)
        sev_prec = precision_score(y_te == 'Severe', p == 'Severe', zero_division=0)
        sev_f1 = f1_score(y_te == 'Severe', p == 'Severe', zero_division=0)
        any_rec = float((p[any_flood_mask] != 'No flood').mean()) if any_flood_mask.sum() else 0.0
        onset_rec = float((p[onset_mask] != 'No flood').mean()) if onset_mask.sum() else 0.0
        onset_sev_rec = float((p[onset_sev_mask] != 'No flood').mean()) if onset_sev_mask.sum() else 0.0

        row = {
            'model': mname,
            'macro_f1': round(float(mf1), 3),
            'severe_recall': round(float(sev_rec), 3),
            'severe_precision': round(float(sev_prec), 3),
            'severe_f1': round(float(sev_f1), 3),
            'any_flood_recall': round(any_rec, 3),
            'new_onset_recall': round(onset_rec, 3),
            'onset_severe_recall': round(onset_sev_rec, 3),
        }
        if 'Flood' in class_order:
            row['flood_recall'] = round(float(recall_score(y_te == 'Flood', p == 'Flood', zero_division=0)), 3)
            row['flood_precision'] = round(float(precision_score(y_te == 'Flood', p == 'Flood', zero_division=0)), 3)
            row['flood_f1'] = round(float(f1_score(y_te == 'Flood', p == 'Flood', zero_division=0)), 3)
        rows.append(row)
        print(f'--- {mname} (macro-F1={row["macro_f1"]}, new-onset recall={row["new_onset_recall"]}) ---')
        print(classification_report(y_te, p, labels=class_order, zero_division=0))
    return pd.DataFrame(rows), preds, fitted

df_5, preds_5, fitted_5 = eval_models('flood_next_day', CLASSES_5, 'Part B: 5-Class (No flood / Low / Mod / High / Severe)')
df_3, preds_3, fitted_3 = eval_models('flood_next_3', CLASSES_3, 'Part B: 3-Class Merged (No flood / Flood / Severe)')

print('\\n5-Class Summary:')
print(df_5.to_string(index=False))
print('\\n3-Class Summary:')
print(df_3.to_string(index=False))

# Chart 3 (Part B): Model Comparison (5-class vs 3-class Macro-F1 & New Onset Recall)
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
m_order = ['DecisionTree', 'RandomForest', 'GradientBoosting (unweighted)', 'GradientBoosting (balanced)']
short_names = ['Decision\\nTree', 'Random\\nForest', 'GradBoost\\n(Unweighted)', 'GradBoost\\n(Balanced)']
f1_5 = [df_5.set_index('model').loc[m, 'macro_f1'] for m in m_order]
f1_3 = [df_3.set_index('model').loc[m, 'macro_f1'] for m in m_order]
x = np.arange(len(m_order))
b1 = axes[0].bar(x - 0.18, f1_5, width=0.34, label='5-Class', color='#64748B')
b2 = axes[0].bar(x + 0.18, f1_3, width=0.34, label='3-Class Merged', color='#0F766E')
axes[0].set_xticks(x); axes[0].set_xticklabels(short_names, fontsize=9.5)
axes[0].set_ylim(0, max(f1_3) + 0.16)
axes[0].set_ylabel('Macro-F1 Score')
axes[0].set_title('Model Comparison: Macro-F1')
axes[0].legend(frameon=False, loc='upper left', ncol=2, fontsize=9)
axes[0].grid(axis='y', linestyle='--', alpha=0.35)
for bars in (b1, b2):
    for bar in bars:
        axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.008, f'{bar.get_height():.3f}', ha='center', va='bottom', fontsize=8.5)

rec_all3 = [df_3.set_index('model').loc[m, 'any_flood_recall'] for m in m_order]
rec_onset3 = [df_3.set_index('model').loc[m, 'new_onset_recall'] for m in m_order]
b3 = axes[1].bar(x - 0.18, rec_all3, width=0.34, label='All Flood Days', color='#2563EB')
b4 = axes[1].bar(x + 0.18, rec_onset3, width=0.34, label='New Flood Onsets', color='#DC2626')
axes[1].set_xticks(x); axes[1].set_xticklabels(short_names, fontsize=9.5)
axes[1].set_ylim(0, 1.18)
axes[1].set_ylabel('Recall')
axes[1].set_title('3-Class Recall: All Floods vs New Onsets')
axes[1].legend(frameon=False, loc='upper center', ncol=2, fontsize=9)
axes[1].grid(axis='y', linestyle='--', alpha=0.35)
for bars in (b3, b4):
    for bar in bars:
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, f'{bar.get_height():.2f}', ha='center', va='bottom', fontsize=8.5)

plt.tight_layout()
plt.savefig('chart_models.png', dpi=200)
plt.show()

# Chart 4 (Part B): Confusion Matrix for Best 3-Class Model (by Macro-F1)
best_3_name = df_3.sort_values('macro_f1', ascending=False).iloc[0]['model']
cm3 = confusion_matrix(te_b['flood_next_3'], preds_3[best_3_name], labels=CLASSES_3)
fig, ax = plt.subplots(figsize=(5.2, 4.2))
im = ax.imshow(cm3, cmap='YlGnBu')
ax.set_xticks(range(3)); ax.set_xticklabels(CLASSES_3)
ax.set_yticks(range(3)); ax.set_yticklabels(CLASSES_3)
ax.set_xlabel('Predicted'); ax.set_ylabel('Actual')
ax.set_title(f'Confusion Matrix: {best_3_name} (3-Class)')
for i in range(3):
    for j in range(3):
        color = 'white' if cm3[i, j] > cm3.max() * 0.5 else '#0F172A'
        ax.text(j, i, f'{cm3[i, j]:,}', ha='center', va='center', color=color, fontweight='bold')
plt.tight_layout()
plt.savefig('chart_confusion_3class.png', dpi=200)
plt.show()"""
))

cells.append(nbf.v4.new_code_cell(
"""# Basin impact check on 3-class (with vs without Basin columns)
no_basin_fs = rain_fs2 + ['T2M', 'RH2M', 'month', 'latitude', 'longitude']
y_tr3, y_te3 = tr_b['flood_next_3'], te_b['flood_next_3']
sw3 = compute_sample_weight('balanced', y_tr3)
onset_mask3 = (te_b['flood_today'] == 0) & (y_te3 != 'No flood')

basin_ablation = []
for label, cols in [('Without Basin', no_basin_fs), ('With Basin', fs2)]:
    for mname, clf, w in [
        ('RandomForest', RandomForestClassifier(400, class_weight='balanced_subsample', min_samples_leaf=3, random_state=0, n_jobs=-1), None),
        ('GradientBoosting (balanced)', GradientBoostingClassifier(random_state=0), sw3),
    ]:
        clf.fit(tr_b[cols], y_tr3, sample_weight=w) if w is not None else clf.fit(tr_b[cols], y_tr3)
        p = clf.predict(te_b[cols])
        basin_ablation.append({
            'setup': label,
            'model': mname,
            'macro_f1': round(float(f1_score(y_te3, p, average='macro', zero_division=0)), 3),
            'new_onset_recall': round(float((p[onset_mask3] != 'No flood').mean()), 3),
        })
print('Basin impact (3-class):')
print(pd.DataFrame(basin_ablation).to_string(index=False))

# Part B Rainfall Time-Window Study (1d vs 3d vs 7d vs 15d vs All windows)
window_sets_b = {
    '1-day (t0, t-1)': ['rain_t0', 'rain_t-1'],
    '3-day cum': ['rain_cum_3d'],
    '7-day cum': ['rain_cum_7d'],
    '15-day cum': ['rain_cum_15d'],
    'All windows': rain_fs2,
}
win_rows_b = []
for wname, rcols in window_sets_b.items():
    cols = rcols + other_fs2
    for mname, clf, w in [
        ('DecisionTree', DecisionTreeClassifier(max_depth=8, class_weight='balanced', random_state=0), None),
        ('RandomForest', RandomForestClassifier(400, class_weight='balanced_subsample', min_samples_leaf=3, random_state=0, n_jobs=-1), None),
        ('GradientBoosting (balanced)', GradientBoostingClassifier(random_state=0), sw3),
    ]:
        clf.fit(tr_b[cols], y_tr3, sample_weight=w) if w is not None else clf.fit(tr_b[cols], y_tr3)
        p = clf.predict(te_b[cols])
        win_rows_b.append({
            'window': wname,
            'model': mname,
            'macro_f1': round(float(f1_score(y_te3, p, average='macro', zero_division=0)), 3),
            'severe_recall': round(float(recall_score(y_te3 == 'Severe', p == 'Severe', zero_division=0)), 3),
            'new_onset_recall': round(float((p[onset_mask3] != 'No flood').mean()), 3),
        })
win_df_b = pd.DataFrame(win_rows_b)
print('\\nPart B Rainfall Window Study (3-class):')
print(win_df_b.pivot(index='window', columns='model', values='macro_f1').loc[list(window_sets_b.keys())])

# Chart 5 (Part B): Rainfall Window Comparison (3-Class Macro-F1)
piv = win_df_b.pivot(index='window', columns='model', values='macro_f1').loc[list(window_sets_b.keys())]
fig, ax = plt.subplots(figsize=(7.8, 4.3))
wx = np.arange(len(piv.index))
w_colors = {'DecisionTree': '#94A3B8', 'RandomForest': '#0F766E', 'GradientBoosting (balanced)': '#D97706'}
for idx_m, mname in enumerate(['DecisionTree', 'RandomForest', 'GradientBoosting (balanced)']):
    vals = piv[mname].values
    bars = ax.bar(wx + (idx_m - 1) * 0.25, vals, width=0.24, label=mname, color=w_colors[mname])
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.006, f'{bar.get_height():.3f}', ha='center', va='bottom', fontsize=8)
ax.set_xticks(wx)
ax.set_xticklabels(piv.index, fontsize=9.5)
ax.set_ylim(0, piv.values.max() + 0.13)
ax.set_ylabel('3-Class Macro-F1')
ax.set_title('Rainfall Time-Window Contribution (Part B, 3-Class)')
ax.legend(frameon=False, loc='upper center', ncol=3, fontsize=8.8)
ax.grid(axis='y', linestyle='--', alpha=0.35)
plt.tight_layout()
plt.savefig('chart_windows.png', dpi=200)
plt.show()"""
))

cells.append(nbf.v4.new_code_cell(
"""# Chart 6: Feature Importance (3-class RandomForest & GradientBoosting) + save JSON summary
rf3 = fitted_3['RandomForest']
gb3 = fitted_3['GradientBoosting (balanced)']
imp_df = pd.DataFrame({
    'RandomForest': rf3.feature_importances_,
    'GradientBoosting': gb3.feature_importances_,
}, index=fs2)
basin_sum = imp_df.loc[basin_cols].sum()
imp_clean = imp_df.drop(index=basin_cols)
imp_clean.loc['Basin (3 basins)'] = basin_sum
imp_clean = imp_clean.sort_values('RandomForest', ascending=True)

fig, ax = plt.subplots(figsize=(7.5, 4.6))
y_pos = np.arange(len(imp_clean))
ax.barh(y_pos - 0.18, imp_clean['RandomForest'], height=0.34, label='Random Forest', color='#0F766E')
ax.barh(y_pos + 0.18, imp_clean['GradientBoosting'], height=0.34, label='Gradient Boosting (Balanced)', color='#D97706')
ax.set_yticks(y_pos)
ax.set_yticklabels(imp_clean.index)
ax.set_xlabel('Feature Importance Share')
ax.set_title('Feature Importance: 3-Class Next-Day Flood Prediction')
ax.legend(frameon=False)
ax.grid(axis='x', linestyle='--', alpha=0.35)
plt.tight_layout()
plt.savefig('chart_importance.png', dpi=200)
plt.show()

summary = {
    'part_a_events': int(len(ev)),
    'part_a_results': part_a_results,
    'part_a_windows': win_rows_a,
    'part_b_total_rows': int(len(daily)),
    'part_b_train_rows': int(len(tr_b)),
    'part_b_test_rows': int(len(te_b)),
    'part_b_train_range': [str(tr_b.index.min().date()), str(tr_b.index.max().date())],
    'part_b_test_range': [str(te_b.index.min().date()), str(te_b.index.max().date())],
    'part_b_5class_counts': {k: int(v) for k, v in daily['flood_next_day'].value_counts().to_dict().items()},
    'part_b_3class_counts': {k: int(v) for k, v in daily['flood_next_3'].value_counts().to_dict().items()},
    'part_b_test_5class_counts': {k: int(v) for k, v in te_b['flood_next_day'].value_counts().to_dict().items()},
    'part_b_test_3class_counts': {k: int(v) for k, v in te_b['flood_next_3'].value_counts().to_dict().items()},
    'part_b_test_onset_count': int(((te_b['flood_today'] == 0) & (te_b['flood_next_day'] != 'No flood')).sum()),
    'part_b_5class_metrics': df_5.to_dict(orient='records'),
    'part_b_3class_metrics': df_3.to_dict(orient='records'),
    'basin_ablation': basin_ablation,
    'part_b_windows': win_rows_b,
    'feature_importance_3class': imp_clean.round(4).to_dict(),
    'best_3class_model': best_3_name,
    'confusion_matrix_3class': cm3.tolist(),
}
with open('results_summary.json', 'w', encoding='utf-8') as fh:
    json.dump(summary, fh, indent=2)
print('Saved charts and results_summary.json successfully.')"""
))

nb['cells'] = cells
nb['metadata'] = {
    'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
    'language_info': {'name': 'python', 'version': '3.14'}
}

with open('Rainfall_Based_Flood_Risk_Prediction.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print('Wrote Rainfall_Based_Flood_Risk_Prediction.ipynb')
