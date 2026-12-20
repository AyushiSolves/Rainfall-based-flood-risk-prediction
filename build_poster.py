import base64, json, os

def b64(path):
    with open(path, 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode('ascii')

with open('results_summary.json', 'r', encoding='utf-8') as f:
    res = json.load(f)

img_models = b64('chart_models.png')
img_windows = b64('chart_windows.png')
img_importance = b64('chart_importance.png')
img_cm = b64('chart_confusion_3class.png')

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Research Poster: Rainfall-Based Flood Risk Prediction</title>
<style>
  @page {{
    size: A3 landscape;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #EFF4F8;
    color: #0F172A;
    width: 420mm;
    height: 296mm;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    padding: 6.5mm 9mm 5.5mm 9mm;
    gap: 4mm;
  }}
  /* Header */
  .header {{
    background: linear-gradient(120deg, #0B3B49 0%, #0F766E 65%, #115E59 100%);
    color: #FFFFFF;
    border-radius: 10px;
    padding: 4.5mm 7.5mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.14);
  }}
  .header-left {{
    max-width: 72%;
  }}
  .badge {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.32);
    color: #CCFBF1;
    font-size: 9.5pt;
    font-weight: 700;
    letter-spacing: 0.5px;
    padding: 2px 9px;
    border-radius: 999px;
    margin-bottom: 4px;
    text-transform: uppercase;
  }}
  .header h1 {{
    font-size: 22pt;
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -0.3px;
  }}
  .header .subtitle {{
    font-size: 10.5pt;
    color: #E2E8F0;
    margin-top: 3px;
  }}
  .header-right {{
    text-align: right;
    background: rgba(15, 23, 42, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 8px;
    padding: 4mm 5.5mm;
    font-size: 9.3pt;
    line-height: 1.45;
  }}
  .header-right .team-title {{
    font-weight: 700;
    color: #99F6E4;
    font-size: 9.5pt;
    margin-bottom: 2px;
  }}

  /* 3-Column Body */
  .columns {{
    display: grid;
    grid-template-columns: 1fr 1.12fr 1.05fr;
    gap: 4.5mm;
    flex: 1;
    min-height: 0;
  }}
  .col {{
    display: flex;
    flex-direction: column;
    gap: 3.5mm;
    min-height: 0;
  }}
  .card {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-top: 4px solid #0F766E;
    border-radius: 8px;
    padding: 3.4mm 4.5mm;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
  }}
  .card.amber {{ border-top-color: #D97706; }}
  .card.blue {{ border-top-color: #1D4ED8; }}
  .card.red {{ border-top-color: #DC2626; }}
  .card.grow {{ flex: 1; }}

  .card-title {{
    font-size: 11.5pt;
    font-weight: 800;
    color: #0B3B49;
    margin-bottom: 2.8mm;
    display: flex;
    align-items: center;
    gap: 6px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }}
  .num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: #0F766E;
    color: #FFF;
    font-size: 9pt;
    font-weight: 800;
    flex-shrink: 0;
  }}
  .card.amber .num {{ background: #D97706; }}
  .card.blue .num {{ background: #1D4ED8; }}
  .card.red .num {{ background: #DC2626; }}

  p, li {{
    font-size: 9.2pt;
    line-height: 1.35;
    color: #1E293B;
  }}
  ul {{
    padding-left: 14px;
    margin: 4px 0 0;
  }}
  li {{
    margin-bottom: 4px;
    line-height: 1.35;
  }}
  .nowrap {{
    white-space: nowrap;
  }}
  .highlight {{
    font-weight: 700;
    color: #0F766E;
  }}
  .warn {{
    font-weight: 700;
    color: #B45309;
  }}

  /* KPI Strip */
  .kpis {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 3mm;
    margin-bottom: 2.5mm;
  }}
  .kpi {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 2.5mm 3mm;
    text-align: center;
  }}
  .kpi .val {{
    font-size: 14.5pt;
    font-weight: 800;
    color: #0F766E;
    line-height: 1.1;
  }}
  .kpi.amber .val {{ color: #D97706; }}
  .kpi.red .val {{ color: #DC2626; }}
  .kpi .lbl {{
    font-size: 7.8pt;
    color: #475569;
    margin-top: 2px;
    font-weight: 600;
  }}

  /* Pipeline Flow */
  .flow {{
    display: flex;
    flex-direction: column;
    gap: 7px;
  }}
  .flow-step {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #1D4ED8;
    border-radius: 5px;
    padding: 8px 10px;
    font-size: 8.6pt;
    line-height: 1.32;
  }}
  .flow-arrow {{
    text-align: center;
    font-size: 9pt;
    color: #64748B;
    font-weight: 800;
    line-height: 0.9;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.4pt;
    margin-top: 1.5mm;
    font-variant-numeric: tabular-nums;
  }}
  th, td {{
    border: 1px solid #E2E8F0;
    padding: 4.5px 6px;
    text-align: center;
  }}
  th {{
    background: #0B3B49;
    color: #FFFFFF;
    font-weight: 700;
  }}
  td:first-child, th:first-child {{
    text-align: left;
    font-weight: 600;
  }}
  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  tr.best td {{
    background: #ECFDF5;
    font-weight: 700;
  }}

  /* Label Chips */
  .chips {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 2mm;
    margin-top: 2mm;
  }}
  .chip {{
    border-radius: 5px;
    padding: 2mm;
    text-align: center;
    font-size: 8pt;
    font-weight: 700;
  }}
  .c-low {{ background: #FEF9C3; color: #854D0E; border: 1px solid #FDE047; }}
  .c-mod {{ background: #FFEDD5; color: #9A3412; border: 1px solid #FDBA74; }}
  .c-high {{ background: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }}
  .c-sev {{ background: #991B1B; color: #FFFFFF; }}

  /* Images */
  .chart-box {{
    text-align: center;
  }}
  .chart-box img {{
    max-width: 100%;
    height: auto;
    border-radius: 6px;
    border: 1px solid #E2E8F0;
  }}
  .chart-col3 {{
    width: 100%;
    max-height: 155px;
    object-fit: contain;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    background: #FFFFFF;
  }}
  .split-charts {{
    display: flex;
    gap: 12px;
    align-items: flex-start;
  }}
  .split-left {{
    width: 56%;
    flex-shrink: 0;
  }}
  .split-right {{
    flex: 1;
    min-width: 0;
  }}

  .note-box {{
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-radius: 5px;
    padding: 2.2mm 3mm;
    font-size: 8.4pt;
    color: #78350F;
    margin-top: 2mm;
  }}

  .footer {{
    display: flex;
    justify-content: space-between;
    font-size: 8.5pt;
    color: #475569;
    padding: 5px 2mm 0 2mm;
    border-top: 1px solid #CBD5E1;
  }}
</style>
</head>
<body>

<div class="header">
  <div class="header-left">
    <div class="badge">Hydro-Meteorological Machine Learning · Central India Basins</div>
    <h1>Rainfall-Based Flood Risk Prediction</h1>
    <div class="subtitle">Next-Day Flood Forecasting &amp; Multi-Window Rainfall Analysis Across Central Indian River Basins</div>
  </div>
  <div class="header-right">
    <div class="team-title">Research Poster · December 2026</div>
<div><b>Ayushi Agrawal</b></div>
  </div>
</div>

<div class="columns">

  <!-- COLUMN 1 -->
  <div class="col">
    <div class="card">
      <div class="card-title"><span class="num">1</span>Problem &amp; Objective</div>
      <ul>
        <li><span class="highlight">Goal:</span> Predict flood risk levels ahead of time using historical rainfall, weather, location, and river basin traits.</li>
        <li><span class="highlight">Two-Part Design:</span> Part A classifies event severity from pre-flood rain; Part B adds non-flood days to predict <b>whether tomorrow floods</b>.</li>
        <li><span class="highlight">Research Focus:</span> Quantify how short (1-day) vs cumulative (3d, 7d, 10d, 15d) rainfall windows affect forecast skill.</li>
      </ul>
    </div>

    <div class="card blue">
      <div class="card-title"><span class="num">2</span>Data &amp; Official CWC Labels</div>
      <ul>
        <li><b>INDOFLOODS (IIT Delhi, CC BY 4.0):</b> Central India gauges (excludes Ganga/Brahmaputra; dropped Yelli &amp; zero-gap gauges).</li>
        <li><b>NASA POWER Daily Weather:</b> Rain (<code>PRECTOTCORR</code>), Temp (<code>T2M</code>), Humidity (<code>RH2M</code>) from 1981 to 2019 (Jun-Oct monsoon).</li>
        <li><b>Part A:</b> <b>873</b> flood events (Godavari 430, Tapi 338, Narmada 99, Mahi 6).</li>
        <li><b>Part B:</b> <b>41,625</b> daily rows across <b>7 gauges</b> (3 basins): 39,537 No flood (95.0%), 1,453 Severe, 249 Moderate, 203 Low, 183 High.</li>
      </ul>
      <div class="chips">
        <div class="chip c-low">Low<br>Bottom 1/3 Gap</div>
        <div class="chip c-mod">Moderate<br>Middle 1/3 Gap</div>
        <div class="chip c-high">High<br>Top 1/3 Gap</div>
        <div class="chip c-sev">Severe<br>&gt; Danger Level</div>
      </div>
      <div class="note-box">
        <b>Why 3-Class Merge Helps:</b> Low/Mod/High combined have only 102 test days (vs 7,994 No flood). Grouping them into <b>Flood</b> keeps Severe separate while fixing sparse-class collapse.
      </div>
    </div>

    <div class="card grow">
      <div class="card-title"><span class="num">3</span>End-to-End Pipeline</div>
      <div class="flow">
        <div class="flow-step"><b>1. Merge Sources:</b> Align INDOFLOODS event spans (Start Date + Duration) with daily NASA POWER weather by gauge &amp; date.</div>
        <div class="flow-arrow">&#8595;</div>
        <div class="flow-step"><b>2. Engineer Features (Day t):</b> <code>rain_t0</code>, <code>rain_t-1</code>, rolling <code>3d / 7d / 15d</code> rain, <code>T2M</code>, <code>RH2M</code>, <code>month</code>, <code>lat/lon</code>, and <code>Basin</code> (one-hot).</div>
        <div class="flow-arrow">&#8595;</div>
        <div class="flow-step"><b>3. Leak-Free Chronological Split:</b> Train on 1981-2012 (33,299 days); Test on 2012-2019 (8,326 days, including <b>73 new flood onsets</b>).</div>
        <div class="flow-arrow">&#8595;</div>
        <div class="flow-step"><b>4. Train &amp; Balance Models:</b> Decision Tree, Random Forest, and Gradient Boosting (unweighted vs balanced sample weights).</div>
      </div>
    </div>
  </div>

  <!-- COLUMN 2 -->
  <div class="col">
    <div class="card amber">
      <div class="card-title"><span class="num">4</span>Model Comparison (5-Class vs 3-Class)</div>
      <div class="kpis">
        <div class="kpi"><div class="val">0.483</div><div class="lbl">Best 3-Class Macro-F1 (RF)</div></div>
        <div class="kpi red"><div class="val">95.9%</div><div class="lbl">New Onset Recall (Bal. GB)</div></div>
        <div class="kpi amber"><div class="val">0.323</div><div class="lbl">Part A Event Macro-F1 (RF)</div></div>
      </div>
      <div class="chart-box">
        <img src="{img_models}" alt="Model comparison chart" style="max-height: 75mm;">
      </div>
      <table>
        <thead>
          <tr>
            <th>Part B Model (3-Class Test, n=8,326)</th>
            <th>Macro-F1</th>
            <th>Severe Rec</th>
            <th>Severe Prec</th>
            <th>New Onset Rec</th>
          </tr>
        </thead>
        <tbody>
          <tr><td>Decision Tree (balanced)</td><td>0.366</td><td>40.4%</td><td>7.7%</td><td>93.2%</td></tr>
          <tr class="best"><td>Random Forest (balanced)</td><td>0.483</td><td>48.7%</td><td>18.9%</td><td>56.2%</td></tr>
          <tr><td>Gradient Boosting (unweighted)</td><td>0.483</td><td>33.9%</td><td>29.1%</td><td>27.4%</td></tr>
          <tr><td>Gradient Boosting (balanced)</td><td>0.397</td><td>53.9%</td><td>10.7%</td><td>95.9%</td></tr>
        </tbody>
      </table>
      <p style="margin-top:2mm; font-size:8.6pt;">
        <b>Key Takeaway:</b> Always predicting "No flood" gives <b>96.0% accuracy</b> but 0% recall. Unweighted GB misses 72.6% of new flood starts; adding balanced weights pushes onset recall to <b>95.9%</b> (70/73) at higher false-alarm cost. Random Forest gives the best overall F1 balance.
      </p>
    </div>

    <div class="card grow">
      <div class="card-title"><span class="num">5</span>Best Model Error Profile &amp; Part A Check</div>
      <div class="split-charts">
        <div class="split-left">
          <div class="chart-box">
            <img src="{img_cm}" alt="Random Forest 3-Class Confusion Matrix" style="max-height: 58mm;">
          </div>
          <p style="margin-top: 5px; font-size: 8.4pt; color: #334155;">RF correctly flags <b>112/230</b> Severe days with far fewer false alarms than Balanced GB.</p>
        </div>
        <div class="split-right">
          <p style="font-size:8.8pt; margin-bottom:4px;"><b>Part A <span class="nowrap">Macro-F1</span> (873 Events):</b></p>
          <ul style="font-size:8.5pt;">
            <li><b>Random Forest:</b> 0.323</li>
            <li><b>GradBoost (bal):</b> 0.310</li>
            <li><b>GradBoost (unw):</b> 0.298</li>
            <li><b>Decision Tree:</b> 0.277</li>
          </ul>
          <p style="font-size:8.3pt; margin-top:6px; color:#475569;">Pre-flood rain alone explains only part of peak water height (chance = 0.25).</p>
        </div>
      </div>
    </div>
  </div>

  <!-- COLUMN 3 -->
  <div class="col">
    <div class="card blue">
      <div class="card-title"><span class="num">6</span>Rainfall Time-Window Findings</div>
      <div class="chart-box">
        <img class="chart-col3" src="{img_windows}" alt="Rainfall window comparison">
      </div>
      <ul style="margin-top:1.5mm;">
        <li><span class="highlight">Cumulative Rain Beats Single-Day Rain:</span> On Part B (RF), 3-class Macro-F1 climbs steadily from <b>1-day (0.454)</b> &rarr; <b>3-day (0.455)</b> &rarr; <b>7-day (0.464)</b> &rarr; <b>15-day (0.468)</b> &rarr; <b>All combined (0.483)</b>.</li>
        <li><span class="highlight">Severe Flood Sensitivity:</span> Severe recall rises from <b>35.7%</b> (1-day) to <b>45.2%</b> (7d/15d) and <b>48.7%</b> when short + multi-day windows are combined.</li>
        <li><span class="highlight">Why Both Matter:</span> Multi-day totals capture wet soil saturation, while 1-day rain flags sudden storm spikes (in Part A, <code>T1d</code> &amp; <code>T3d</code> led single windows).</li>
      </ul>
    </div>

    <div class="card">
      <div class="card-title"><span class="num">7</span>Drivers &amp; Basin Impact</div>
      <div class="chart-box">
        <img class="chart-col3" src="{img_importance}" alt="Feature importance">
      </div>
      <p style="margin-top:1.5mm; font-size:8.6pt;">
        <b>Top Predictors (RF):</b> Humidity <code>RH2M</code> (15.1%), <code>15d rain</code> (12.2%), <code>7d rain</code> (12.1%), <code>3d rain</code> (10.7%). Adding <code>Basin</code> lifted RF Macro-F1 (0.477 &rarr; 0.483) and onset recall (53.4% &rarr; 56.2%).
      </p>
    </div>

    <div class="card red grow">
      <div class="card-title"><span class="num">8</span>Limitations &amp; Next Upgrade</div>
      <ul>
        <li><span class="warn">Missing <code>river_gauge_lag1</code>:</span> INDOFLOODS stores peak flood heights, not daily river water levels, capping next-day precision (RF Severe precision 18.9%).</li>
        <li><span class="warn">Coarse Rainfall Grid:</span> NASA POWER (0.5&deg;) averages out localized intense cloudbursts.</li>
        <li><span class="warn">Future Work:</span> Adding yesterday's CWC river gauge reading and station-level rain gauges is the fastest path to operational early warning.</li>
      </ul>
    </div>
  </div>

</div>

<div class="footer">
  <span>Sources: INDOFLOODS (Zenodo 14584655, CC BY 4.0) &amp; NASA POWER Agroclimatology Daily API (1981-2019, Jun-Oct)</span>
  <span>7 Stations: Burhanpur, Pauni, Jagdalpur, Yerli, Hoshangabad, Bamni (balharsha), Barmanghat · Basins: Godavari, Tapi, Narmada</span>
</div>

</body>
</html>
"""

with open('research_poster.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Wrote research_poster.html')
