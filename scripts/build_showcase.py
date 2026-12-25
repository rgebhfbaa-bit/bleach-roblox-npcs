import os
import json
import base64
import shutil

BASE_DIR = "/home/antigravity/bleach_roblox_npcs"
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/18252841-4e24-47f6-a092-4d4048d7042c"
WEB_DIR = os.path.join(BASE_DIR, "website")

EXTRA_INFO = {
    "01_shinigami_trainee": {
        "role_ar": "مهمات / تدريب",
        "role_en": "Quest / Trainee",
        "zone_ar": "أكاديمية الشينيغامي (سيرييتي)",
        "tier": "Starter",
        "hp": 150,
        "dialogue": "تريد تصير شينيغامي؟ أمسك السيف الخشبي وأكمل التدريب الأول قبل لا أختبرك!",
        "accent": "#d9a441",
    },
    "02_gotei_captain": {
        "role_ar": "زعيم فرقة / مدرب مهارات",
        "role_en": "Captain / Trainer",
        "zone_ar": "مقر الفرقة (الغوتيه 13)",
        "tier": "Boss",
        "hp": 2500,
        "dialogue": "هل لديك القوة الكافية لإيقاظ البانكاي؟ أثبت جدارتك أمام قائد الفرقة.",
        "accent": "#e5e7eb",
    },
    "03_gotei_lieutenant": {
        "role_ar": "مقاتل / مهمات متقدمة",
        "role_en": "Lieutenant / Combat",
        "zone_ar": "ساحة التدريب العليا",
        "tier": "Elite",
        "hp": 950,
        "dialogue": "وصلتنا إشارة هولو قرب البوابة الشمالية. تحرّك بسرعة قبل فوات الأوان!",
        "accent": "#dc4a46",
    },
    "04_hollow_basic": {
        "role_ar": "عدو عادي",
        "role_en": "Hostile Mob",
        "zone_ar": "صحراء هويكو موندو / عالم الأحياء",
        "tier": "Mob",
        "hp": 320,
        "dialogue": "غووورر... طاقة روحية لذيذة تقترب!",
        "accent": "#ef4444",
    },
    "05_menos_grande": {
        "role_ar": "بوس عالم عملاق",
        "role_en": "World Boss",
        "zone_ar": "فالق الغارغانتا - هويكو موندو",
        "tier": "Raid Boss",
        "hp": 8000,
        "dialogue": "(زئير عميق يهز السماء — استعد لتفادي شعاع السيرو!)",
        "accent": "#f59e0b",
    },
    "06_arrancar_espada": {
        "role_ar": "بوس / خصم إسبادا",
        "role_en": "Espada Boss",
        "zone_ar": "قصر لاس نوتشيس",
        "tier": "Boss",
        "hp": 3200,
        "dialogue": "شينيغامي ضعيف... لا تستحق حتى أن أستلّ الزانباكتو ضدك.",
        "accent": "#cbd5e1",
    },
    "07_quincy_archer": {
        "role_ar": "مقاتل بعيد المدى",
        "role_en": "Ranged NPC",
        "zone_ar": "برج الكوينشي / المدينة الليلية",
        "tier": "Elite",
        "hp": 780,
        "dialogue": "سهام الريشي لا تخطئ هدفها. تراجع إن لم تكن مستعداً للمواجهة.",
        "accent": "#38bdf8",
    },
    "08_visored_fighter": {
        "role_ar": "مدرب قناع الهولو",
        "role_en": "Mask Trainer",
        "zone_ar": "المخزن السري المهجور",
        "tier": "Elite",
        "hp": 1400,
        "dialogue": "إذا تريد تسيطر على الهولو الي بداخلك، لازم تقاتلني وانت لابس القناع.",
        "accent": "#eab308",
    },
    "09_zanpakuto_merchant": {
        "role_ar": "تاجر / تطوير أسلحة",
        "role_en": "Shop / Upgrades",
        "zone_ar": "متجر الحلوى السري",
        "tier": "Merchant",
        "hp": 500,
        "dialogue": "أهلاً أهلاً! عندي لك أدوات نادرة ولفائف تطوير للزانباكتو بأسعار ممتازة.",
        "accent": "#34d399",
    },
    "10_soul_gate_sentinel": {
        "role_ar": "حارس بوابة",
        "role_en": "Gate Guard",
        "zone_ar": "بوابة سيرييتي الرئيسية",
        "tier": "Guard",
        "hp": 1100,
        "dialogue": "توقّف! الدخول إلى مجتمع الأرواح مسموح فقط لأصحاب الشارة الرسمية.",
        "accent": "#f59e0b",
    },
}

FACTION_AR = {
    "Soul Society": "مجتمع الأرواح",
    "Hueco Mundo": "هويكو موندو",
    "Wandenreich": "الكوينشي",
    "Rogue": "فايزورد / مستقل",
    "Merchant": "تاجر",
}


def build_html(items, embed_assets=True):
    total_verts = sum(x["vertices"] for x in items)
    total_tris = sum(x["triangles"] for x in items)
    total_kb = round(sum(x["glb_bytes"] for x in items) / 1024, 1)

    data_json = json.dumps(items, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>معرض مجسمات NPCs أنمي بليتش — Roblox 3D Showcase</title>
  <meta name="description" content="معرض تفاعلي ثلاثي الأبعاد لـ 10 مجسمات NPCs مستوحاة من أنمي بليتش ومصممة لروبلوكس باستخدام Blender." />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&family=Space+Grotesk:wght@500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #0a0d12;
      --surface: #121721;
      --surface-elevated: #171e2b;
      --border: rgba(255, 255, 255, 0.08);
      --border-strong: rgba(255, 255, 255, 0.16);
      --text: #f3f5f8;
      --text-muted: #98a2b3;
      --accent: #e5a93c;
      --accent-soft: rgba(229, 169, 60, 0.14);
      --radius: 16px;
      --radius-sm: 10px;
      --shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      background: var(--bg);
      color: var(--text);
      font-family: 'Tajawal', sans-serif;
      min-height: 100vh;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }}

    body {{
      background-image:
        radial-gradient(ellipse 65% 45% at 50% -10%, rgba(229, 169, 60, 0.10), transparent 65%),
        radial-gradient(ellipse 50% 40% at 15% 15%, rgba(56, 189, 248, 0.05), transparent 60%);
    }}

    .mono {{ font-family: 'JetBrains Mono', monospace; direction: ltr; unicode-bidi: embed; }}
    .latin {{ font-family: 'Space Grotesk', sans-serif; direction: ltr; unicode-bidi: embed; }}

    .container {{
      max-width: 1360px;
      margin: 0 auto;
      padding: 28px 24px 56px;
    }}

    /* Header */
    header {{
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 20px;
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }}

    .brand-title h1 {{
      font-size: clamp(1.65rem, 3vw, 2.35rem);
      font-weight: 800;
      letter-spacing: -0.01em;
      line-height: 1.18;
      margin-bottom: 6px;
    }}

    .brand-title p {{
      color: var(--text-muted);
      font-size: 0.98rem;
      max-width: 640px;
    }}

    .summary-metrics {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }}

    .metric-pill {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 8px 14px;
      display: flex;
      flex-direction: column;
      min-width: 106px;
    }}

    .metric-pill .val {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 1.1rem;
      font-weight: 700;
      color: var(--text);
      direction: ltr;
      text-align: right;
    }}

    .metric-pill .lbl {{
      font-size: 0.78rem;
      color: var(--text-muted);
    }}

    /* Main Stage Grid */
    .stage-layout {{
      display: grid;
      grid-template-columns: minmax(0, 1.55fr) minmax(300px, 0.85fr);
      gap: 20px;
      margin-bottom: 28px;
    }}

    @media (max-width: 980px) {{
      .stage-layout {{
        grid-template-columns: 1fr;
      }}
    }}

    .viewer-card {{
      position: relative;
      background: linear-gradient(180deg, #131924 0%, #0d1118 100%);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow: hidden;
      min-height: 500px;
      display: flex;
      flex-direction: column;
    }}

    #canvas-wrap {{
      position: relative;
      flex: 1;
      min-height: 460px;
      cursor: grab;
      user-select: none;
    }}
    #canvas-wrap:active {{ cursor: grabbing; }}
    #canvas-wrap canvas {{
      display: block;
      width: 100% !important;
      height: 100% !important;
    }}

    .viewer-overlay-top {{
      position: absolute;
      top: 14px;
      right: 14px;
      left: 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      pointer-events: none;
      z-index: 4;
      gap: 8px;
      flex-wrap: wrap;
    }}

    .viewer-badge {{
      pointer-events: auto;
      background: rgba(12, 16, 23, 0.78);
      backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      color: var(--text);
      border-radius: 999px;
      padding: 6px 13px;
      font-size: 0.82rem;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 7px;
    }}

    .dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent);
      display: inline-block;
    }}

    .viewer-toolbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 12px 14px;
      border-top: 1px solid var(--border);
      background: rgba(11, 14, 20, 0.88);
    }}

    .tool-group {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}

    .tool-btn {{
      background: var(--surface-elevated);
      color: var(--text-muted);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 12px;
      font-family: 'Tajawal', sans-serif;
      font-size: 0.84rem;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.18s ease;
    }}

    .tool-btn:hover {{
      color: var(--text);
      border-color: var(--border-strong);
      background: #1f293b;
    }}

    .tool-btn.active {{
      color: #0b0e13;
      background: var(--accent);
      border-color: var(--accent);
      font-weight: 700;
    }}

    .hint-text {{
      font-size: 0.78rem;
      color: var(--text-muted);
    }}

    .fallback-img {{
      position: absolute;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      flex-direction: column;
      gap: 10px;
      padding: 20px;
      background: #0e131b;
    }}
    .fallback-img img {{
      max-height: 82%;
      max-width: 82%;
      object-fit: contain;
      filter: drop-shadow(0 18px 28px rgba(0,0,0,0.6));
    }}

    /* Inspector Panel */
    .inspector {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 18px;
      box-shadow: var(--shadow);
    }}

    .inspector-head {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }}

    .inspector-eyebrow {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 0.82rem;
      color: var(--text-muted);
    }}

    .faction-tag {{
      background: rgba(255,255,255,0.06);
      border: 1px solid var(--border);
      padding: 3px 10px;
      border-radius: 999px;
      font-weight: 600;
      color: var(--text);
    }}

    .inspector-head h2 {{
      font-size: 1.55rem;
      font-weight: 800;
      line-height: 1.25;
    }}

    .inspector-head .en-sub {{
      font-size: 0.9rem;
      color: var(--text-muted);
    }}

    .stat-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
    }}

    .stat-box {{
      background: rgba(255,255,255,0.025);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 10px 12px;
    }}

    .stat-box .k {{
      font-size: 0.76rem;
      color: var(--text-muted);
      margin-bottom: 3px;
    }}

    .stat-box .v {{
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--text);
    }}

    .dialogue-box {{
      background: rgba(229, 169, 60, 0.06);
      border: 1px solid rgba(229, 169, 60, 0.2);
      border-radius: var(--radius-sm);
      padding: 12px 14px;
    }}

    .dialogue-box .k {{
      font-size: 0.76rem;
      color: var(--accent);
      font-weight: 700;
      margin-bottom: 4px;
    }}

    .dialogue-box p {{
      font-size: 0.94rem;
      line-height: 1.55;
      color: #e9edf3;
    }}

    .actions-row {{
      margin-top: auto;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}

    .btn-primary {{
      width: 100%;
      padding: 12px 16px;
      border-radius: 10px;
      border: none;
      background: var(--accent);
      color: #0b0e13;
      font-family: 'Tajawal', sans-serif;
      font-size: 0.98rem;
      font-weight: 800;
      cursor: pointer;
      transition: transform 0.14s ease, filter 0.14s ease;
    }}

    .btn-primary:hover {{
      filter: brightness(1.08);
      transform: translateY(-1px);
    }}

    .file-meta {{
      font-size: 0.76rem;
      color: var(--text-muted);
      text-align: center;
    }}

    /* Filter Bar */
    .gallery-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      margin-bottom: 16px;
    }}

    .gallery-header h3 {{
      font-size: 1.2rem;
      font-weight: 700;
    }}

    .filters {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}

    .filter-btn {{
      background: var(--surface);
      color: var(--text-muted);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 6px 14px;
      font-family: 'Tajawal', sans-serif;
      font-size: 0.86rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.18s ease;
    }}

    .filter-btn:hover {{
      color: var(--text);
      border-color: var(--border-strong);
    }}

    .filter-btn.active {{
      background: var(--accent-soft);
      color: var(--accent);
      border-color: rgba(229, 169, 60, 0.45);
    }}

    /* Gallery Grid */
    .npc-grid {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 14px;
    }}

    @media (max-width: 1180px) {{
      .npc-grid {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
    }}
    @media (max-width: 900px) {{
      .npc-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
    }}
    @media (max-width: 600px) {{
      .npc-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}

    .npc-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      overflow: hidden;
      cursor: pointer;
      transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
      display: flex;
      flex-direction: column;
      text-align: right;
    }}

    .npc-card:hover {{
      transform: translateY(-3px);
      border-color: var(--border-strong);
      background: var(--surface-elevated);
    }}

    .npc-card.selected {{
      border-color: var(--accent);
      background: #1a2130;
      box-shadow: 0 0 0 1px rgba(229, 169, 60, 0.35), 0 12px 28px rgba(0,0,0,0.35);
    }}

    .card-thumb {{
      position: relative;
      aspect-ratio: 1 / 1.05;
      background: radial-gradient(circle at 50% 60%, #1d2535 0%, #0d1118 82%);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 8px;
      overflow: hidden;
    }}

    .card-thumb img {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      transition: transform 0.24s ease;
    }}

    .npc-card:hover .card-thumb img {{
      transform: scale(1.05);
    }}

    .card-index {{
      position: absolute;
      top: 8px;
      right: 8px;
      background: rgba(10, 13, 18, 0.78);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 2px 7px;
      font-size: 0.72rem;
      color: var(--text-muted);
    }}

    .card-body {{
      padding: 11px 12px 13px;
      display: flex;
      flex-direction: column;
      gap: 3px;
    }}

    .card-body .title {{
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .card-body .sub {{
      font-size: 0.77rem;
      color: var(--text-muted);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 6px;
    }}

    /* Footer note */
    .export-note {{
      margin-top: 28px;
      padding: 16px 20px;
      border-radius: var(--radius-sm);
      background: var(--surface);
      border: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      font-size: 0.88rem;
      color: var(--text-muted);
    }}
    .export-note strong {{ color: var(--text); }}

    .loading-pill {{
      position: absolute;
      bottom: 16px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(10, 13, 18, 0.86);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 0.82rem;
      z-index: 5;
      display: none;
    }}
  </style>

  <script type="importmap">
  {{
    "imports": {{
      "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
      "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
    }}
  }}
  </script>
</head>
<body>
  <div class="container">
    <header>
      <div class="brand-title">
        <h1>مجسمات NPCs أنمي بليتش لروبلوكس</h1>
        <p>10 مجسمات ثلاثية الأبعاد مُنشأة بالكامل عبر Blender 4.0 وجاهزة للاستيراد داخل Roblox Studio بصيغ GLB و OBJ و Blend.</p>
      </div>
      <div class="summary-metrics">
        <div class="metric-pill">
          <span class="val">10</span>
          <span class="lbl">مجسم NPC</span>
        </div>
        <div class="metric-pill">
          <span class="val">{total_tris:,}</span>
          <span class="lbl">إجمالي المثلثات</span>
        </div>
        <div class="metric-pill">
          <span class="val">{total_kb} KB</span>
          <span class="lbl">حجم GLB الكلي</span>
        </div>
      </div>
    </header>

    <section class="stage-layout">
      <div class="viewer-card">
        <div class="viewer-overlay-top">
          <div class="viewer-badge">
            <span class="dot" id="stage-dot"></span>
            <span id="stage-name">متدرب شينيغامي</span>
          </div>
          <div class="viewer-badge mono" id="stage-poly">3,000 tris · 116 KB</div>
        </div>
        <div id="canvas-wrap">
          <div class="fallback-img" id="fallback-box">
            <img id="fallback-render" alt="NPC preview" />
            <span class="hint-text">عرض صورة الرندر المباشرة من Blender (تعذّر تحميل WebGL).</span>
          </div>
          <div class="loading-pill" id="loading-pill">جاري تحميل المجسم ثلاثي الأبعاد…</div>
        </div>
        <div class="viewer-toolbar">
          <div class="tool-group">
            <button class="tool-btn active" id="btn-rotate">دوران تلقائي</button>
            <button class="tool-btn" id="btn-wire">شبكة هندسية</button>
            <button class="tool-btn" id="btn-light">الإضاءة: استوديو</button>
            <button class="tool-btn" id="btn-reset">إعادة الكاميرا</button>
          </div>
          <span class="hint-text">اسحب للتدوير 360° · العجلة للتقريب</span>
        </div>
      </div>

      <aside class="inspector">
        <div class="inspector-head">
          <div class="inspector-eyebrow">
            <span class="mono" id="insp-id">NPC #01</span>
            <span class="faction-tag" id="insp-faction">مجتمع الأرواح</span>
          </div>
          <h2 id="insp-name-ar">متدرب شينيغامي</h2>
          <div class="en-sub latin" id="insp-name-en">Shinigami Trainee</div>
        </div>

        <div class="stat-grid">
          <div class="stat-box">
            <div class="k">الدور في الماب</div>
            <div class="v" id="insp-role">مهمات / تدريب</div>
          </div>
          <div class="stat-box">
            <div class="k">المستوى المقترح</div>
            <div class="v latin" id="insp-tier">Starter</div>
          </div>
          <div class="stat-box">
            <div class="k">نقاط الصحة (HP)</div>
            <div class="v latin" id="insp-hp">150</div>
          </div>
          <div class="stat-box">
            <div class="k">الـ Vertices</div>
            <div class="v latin" id="insp-verts">1,590</div>
          </div>
        </div>

        <div class="stat-box">
          <div class="k">المكان المقترح داخل ماب Roblox</div>
          <div class="v" id="insp-zone">أكاديمية الشينيغامي (سيرييتي)</div>
        </div>

        <div class="dialogue-box">
          <div class="k">مثال حوار NPC داخل اللعبة</div>
          <p id="insp-dialogue"></p>
        </div>

        <div class="actions-row">
          <button class="btn-primary" id="btn-download">تحميل ملف GLB مباشرة</button>
          <div class="file-meta mono" id="insp-filename">01_shinigami_trainee.glb</div>
        </div>
      </aside>
    </section>

    <section>
      <div class="gallery-header">
        <h3>اختر مجسماً لمعاينته</h3>
        <div class="filters" id="filter-bar">
          <button class="filter-btn active" data-faction="all">الكل (10)</button>
          <button class="filter-btn" data-faction="Soul Society">مجتمع الأرواح (4)</button>
          <button class="filter-btn" data-faction="Hueco Mundo">هويكو موندو (3)</button>
          <button class="filter-btn" data-faction="Wandenreich">الكوينشي (1)</button>
          <button class="filter-btn" data-faction="Other">مستقل وتاجر (2)</button>
        </div>
      </div>
      <div class="npc-grid" id="npc-grid"></div>
    </section>

    <footer class="export-note">
      <div><strong>مسار الملفات الكامل:</strong> <span class="mono">/home/antigravity/bleach_roblox_npcs/</span></div>
      <div>يشمل مجلدات <span class="mono">models/glb</span> و <span class="mono">models/obj</span> و <span class="mono">models/blend</span> و <span class="mono">renders</span></div>
    </footer>
  </div>

  <script>
    const NPCS = {data_json};
    const EMBEDDED = {"true" if embed_assets else "false"};
  </script>

  <script type="module">
    import * as THREE from 'three';
    import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
    import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';

    const gridEl = document.getElementById('npc-grid');
    const canvasWrap = document.getElementById('canvas-wrap');
    const fallbackBox = document.getElementById('fallback-box');
    const fallbackImg = document.getElementById('fallback-render');
    const loadingPill = document.getElementById('loading-pill');

    let selectedIndex = 0;
    let currentFilter = 'all';
    let autoRotate = true;
    let wireframe = false;
    let lightMode = 0; // 0 studio, 1 night, 2 hueco mundo
    let currentModel = null;
    let defaultCamPos = new THREE.Vector3(2.4, 2.1, 4.8);
    let defaultTarget = new THREE.Vector3(0, 1.2, 0);

    // Three.js Setup
    let renderer, scene, camera, controls, keyLight, fillLight, rimLight, hemiLight, floorRing, gridHelper;
    let webglOk = true;
    const loader = new GLTFLoader();
    const lightModes = [
      {{ label: 'الإضاءة: استوديو', bg: 0x0f141e, hemi: 0.72, key: 2.0, keyCol: 0xffffff, fill: 0.9, fillCol: 0xbdd4ff, rim: 1.4, rimCol: 0xffe8c2 }},
      {{ label: 'الإضاءة: ليل سيرييتي', bg: 0x070a12, hemi: 0.35, key: 1.4, keyCol: 0xaad2ff, fill: 0.5, fillCol: 0x45608a, rim: 2.1, rimCol: 0xf4c66a }},
      {{ label: 'الإضاءة: هويكو موندو', bg: 0x101116, hemi: 0.48, key: 1.8, keyCol: 0xe6eefc, fill: 0.65, fillCol: 0x802a2a, rim: 2.2, rimCol: 0xff5a52 }},
    ];

    try {{
      renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: false, powerPreference: 'high-performance' }});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.08;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      canvasWrap.appendChild(renderer.domElement);

      scene = new THREE.Scene();
      scene.background = new THREE.Color(lightModes[0].bg);
      scene.fog = new THREE.Fog(lightModes[0].bg, 12, 28);

      camera = new THREE.PerspectiveCamera(40, canvasWrap.clientWidth / Math.max(1, canvasWrap.clientHeight), 0.1, 60);
      camera.position.copy(defaultCamPos);

      controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.06;
      controls.autoRotate = autoRotate;
      controls.autoRotateSpeed = 1.4;
      controls.maxPolarAngle = Math.PI * 0.495;
      controls.minDistance = 2.0;
      controls.maxDistance = 12.0;
      controls.target.copy(defaultTarget);

      // Lights
      hemiLight = new THREE.HemisphereLight(0xdce6f5, 0x222630, lightModes[0].hemi);
      scene.add(hemiLight);

      keyLight = new THREE.DirectionalLight(lightModes[0].keyCol, lightModes[0].key);
      keyLight.position.set(4, 6.5, 5);
      keyLight.castShadow = true;
      keyLight.shadow.mapSize.set(1024, 1024);
      keyLight.shadow.camera.near = 1;
      keyLight.shadow.camera.far = 18;
      keyLight.shadow.camera.left = -4;
      keyLight.shadow.camera.right = 4;
      keyLight.shadow.camera.top = 5;
      keyLight.shadow.camera.bottom = -2;
      keyLight.shadow.bias = -0.0005;
      scene.add(keyLight);

      fillLight = new THREE.DirectionalLight(lightModes[0].fillCol, lightModes[0].fill);
      fillLight.position.set(-4.5, 3, 2.5);
      scene.add(fillLight);

      rimLight = new THREE.DirectionalLight(lightModes[0].rimCol, lightModes[0].rim);
      rimLight.position.set(-1.5, 4.5, -5);
      scene.add(rimLight);

      // Pedestal floor
      const floorGeo = new THREE.CircleGeometry(2.6, 48);
      const floorMat = new THREE.MeshStandardMaterial({{ color: 0x161c28, roughness: 0.78, metalness: 0.15 }});
      const floor = new THREE.Mesh(floorGeo, floorMat);
      floor.rotation.x = -Math.PI / 2;
      floor.receiveShadow = true;
      scene.add(floor);

      const ringGeo = new THREE.RingGeometry(1.55, 1.60, 48);
      const ringMat = new THREE.MeshBasicMaterial({{ color: 0xe5a93c, transparent: true, opacity: 0.45, side: THREE.DoubleSide }});
      floorRing = new THREE.Mesh(ringGeo, ringMat);
      floorRing.rotation.x = -Math.PI / 2;
      floorRing.position.y = 0.004;
      scene.add(floorRing);

      gridHelper = new THREE.GridHelper(16, 16, 0x2a3345, 0x19202e);
      gridHelper.position.y = -0.002;
      scene.add(gridHelper);

      const resize = () => {{
        const w = canvasWrap.clientWidth || 640;
        const h = canvasWrap.clientHeight || 460;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h, false);
      }};
      window.addEventListener('resize', resize);
      resize();

      const animate = () => {{
        requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
      }};
      animate();
    }} catch (err) {{
      webglOk = false;
      console.warn('WebGL unavailable:', err);
      fallbackBox.style.display = 'flex';
    }}

    function base64ToArrayBuffer(b64) {{
      const bin = atob(b64);
      const len = bin.length;
      const bytes = new Uint8Array(len);
      for (let i = 0; i < len; i++) bytes[i] = bin.charCodeAt(i);
      return bytes.buffer;
    }}

    function applyWireframe(model, enabled) {{
      if (!model) return;
      model.traverse((obj) => {{
        if (obj.isMesh && obj.material) {{
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach((m) => {{ m.wireframe = enabled; }});
        }}
      }});
    }}

    function frameObject(obj) {{
      const box = new THREE.Box3().setFromObject(obj);
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      // Place feet cleanly on floor
      obj.position.y -= box.min.y;
      box.setFromObject(obj);
      box.getCenter(center);
      const maxDim = Math.max(size.x, size.y, size.z);
      const dist = Math.max(3.6, maxDim * 1.92);
      defaultTarget.set(0, center.y * 0.96, 0);
      defaultCamPos.set(dist * 0.48, center.y + dist * 0.16, dist * 0.96);
      camera.position.copy(defaultCamPos);
      controls.target.copy(defaultTarget);
      controls.update();
    }}

    function loadNpcModel(npc) {{
      fallbackImg.src = npc.render_src;
      if (!webglOk) return;
      loadingPill.style.display = 'block';

      const onLoaded = (gltf) => {{
        loadingPill.style.display = 'none';
        fallbackBox.style.display = 'none';
        if (currentModel) scene.remove(currentModel);
        currentModel = gltf.scene;
        currentModel.traverse((child) => {{
          if (child.isMesh) {{
            child.castShadow = true;
            child.receiveShadow = true;
          }}
        }});
        scene.add(currentModel);
        applyWireframe(currentModel, wireframe);
        frameObject(currentModel);
        if (floorRing) floorRing.material.color.set(npc.accent || '#e5a93c');
      }};

      const onErr = (e) => {{
        loadingPill.style.display = 'none';
        console.error('GLB load failed:', e);
        fallbackBox.style.display = 'flex';
      }};

      if (EMBEDDED && npc.glb_b64) {{
        const ab = base64ToArrayBuffer(npc.glb_b64);
        loader.parse(ab, '', onLoaded, onErr);
      }} else {{
        loader.load(npc.glb_url, onLoaded, undefined, onErr);
      }}
    }}

    function updateInspector(npc, idx) {{
      document.getElementById('stage-name').textContent = npc.name_ar;
      document.getElementById('stage-dot').style.background = npc.accent;
      document.getElementById('stage-poly').textContent = `${{npc.triangles.toLocaleString()}} tris · ${{(npc.glb_bytes / 1024).toFixed(0)}} KB`;
      document.getElementById('insp-id').textContent = `NPC #${{String(idx + 1).padStart(2, '0')}}`;
      document.getElementById('insp-faction').textContent = npc.faction_ar;
      document.getElementById('insp-name-ar').textContent = npc.name_ar;
      document.getElementById('insp-name-en').textContent = npc.name_en;
      document.getElementById('insp-role').textContent = npc.role_ar;
      document.getElementById('insp-tier').textContent = npc.tier;
      document.getElementById('insp-hp').textContent = npc.hp.toLocaleString();
      document.getElementById('insp-verts').textContent = npc.vertices.toLocaleString();
      document.getElementById('insp-zone').textContent = npc.zone_ar;
      document.getElementById('insp-dialogue').textContent = npc.dialogue;
      document.getElementById('insp-filename').textContent = npc.glb;
    }}

    function selectNpc(idx) {{
      selectedIndex = idx;
      const npc = NPCS[idx];
      updateInspector(npc, idx);
      loadNpcModel(npc);
      document.querySelectorAll('.npc-card').forEach((card) => {{
        card.classList.toggle('selected', Number(card.dataset.idx) === idx);
      }});
    }}

    function renderGrid() {{
      gridEl.innerHTML = '';
      NPCS.forEach((npc, idx) => {{
        const match =
          currentFilter === 'all' ||
          (currentFilter === 'Other' ? (npc.faction === 'Rogue' || npc.faction === 'Merchant') : npc.faction === currentFilter);
        if (!match) return;

        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'npc-card' + (idx === selectedIndex ? ' selected' : '');
        card.dataset.idx = idx;
        card.innerHTML = `
          <div class="card-thumb">
            <span class="card-index mono">#${{String(idx + 1).padStart(2, '0')}}</span>
            <img src="${{npc.render_src}}" alt="${{npc.name_en}}" loading="lazy" />
          </div>
          <div class="card-body">
            <div class="title">${{npc.name_ar}}</div>
            <div class="sub">
              <span>${{npc.faction_ar}}</span>
              <span class="mono">${{(npc.glb_bytes / 1024).toFixed(0)}}KB</span>
            </div>
          </div>
        `;
        card.addEventListener('click', () => {{
          selectNpc(idx);
          if (window.innerWidth < 980) {{
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
          }}
        }});
        gridEl.appendChild(card);
      }});
    }}

    // Controls
    document.getElementById('btn-rotate').addEventListener('click', (e) => {{
      autoRotate = !autoRotate;
      if (controls) controls.autoRotate = autoRotate;
      e.currentTarget.classList.toggle('active', autoRotate);
    }});

    document.getElementById('btn-wire').addEventListener('click', (e) => {{
      wireframe = !wireframe;
      applyWireframe(currentModel, wireframe);
      e.currentTarget.classList.toggle('active', wireframe);
    }});

    document.getElementById('btn-light').addEventListener('click', (e) => {{
      lightMode = (lightMode + 1) % lightModes.length;
      const m = lightModes[lightMode];
      e.currentTarget.textContent = m.label;
      if (scene) {{
        scene.background.setHex(m.bg);
        scene.fog.color.setHex(m.bg);
        hemiLight.intensity = m.hemi;
        keyLight.intensity = m.key;
        keyLight.color.setHex(m.keyCol);
        fillLight.intensity = m.fill;
        fillLight.color.setHex(m.fillCol);
        rimLight.intensity = m.rim;
        rimLight.color.setHex(m.rimCol);
      }}
    }});

    document.getElementById('btn-reset').addEventListener('click', () => {{
      if (camera && controls) {{
        camera.position.copy(defaultCamPos);
        controls.target.copy(defaultTarget);
        controls.update();
      }}
    }});

    document.getElementById('btn-download').addEventListener('click', () => {{
      const npc = NPCS[selectedIndex];
      const a = document.createElement('a');
      if (EMBEDDED && npc.glb_b64) {{
        const blob = new Blob([base64ToArrayBuffer(npc.glb_b64)], {{ type: 'model/gltf-binary' }});
        a.href = URL.createObjectURL(blob);
        a.download = npc.glb;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => {{
          URL.revokeObjectURL(a.href);
          a.remove();
        }}, 1200);
      }} else {{
        a.href = npc.glb_url;
        a.download = npc.glb;
        document.body.appendChild(a);
        a.click();
        a.remove();
      }}
    }});

    document.querySelectorAll('.filter-btn').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        currentFilter = btn.dataset.faction;
        document.querySelectorAll('.filter-btn').forEach((b) => b.classList.toggle('active', b === btn));
        renderGrid();
      }});
    }});

    renderGrid();
    selectNpc(0);
  </script>
</body>
</html>
"""


def main():
    meta = json.load(open(os.path.join(BASE_DIR, "models_meta.json"), encoding="utf-8"))

    # Copy assets into portable website folder
    web_glb = os.path.join(WEB_DIR, "models", "glb")
    web_ren = os.path.join(WEB_DIR, "renders")
    os.makedirs(web_glb, exist_ok=True)
    os.makedirs(web_ren, exist_ok=True)

    embedded_items = []
    linked_items = []

    for m in meta:
        slug = m["slug"]
        extra = EXTRA_INFO[slug]
        glb_src = os.path.join(BASE_DIR, "models", "glb", m["glb"])
        png_src = os.path.join(BASE_DIR, "renders", m["render"])
        shutil.copy2(glb_src, os.path.join(web_glb, m["glb"]))
        shutil.copy2(png_src, os.path.join(web_ren, m["render"]))

        with open(glb_src, "rb") as f:
            glb_b64 = base64.b64encode(f.read()).decode("ascii")
        with open(png_src, "rb") as f:
            png_b64 = base64.b64encode(f.read()).decode("ascii")

        common = dict(m)
        common.update(extra)
        common["faction_ar"] = FACTION_AR[m["faction"]]

        e_item = dict(common)
        e_item["glb_b64"] = glb_b64
        e_item["render_src"] = f"data:image/png;base64,{png_b64}"
        embedded_items.append(e_item)

        l_item = dict(common)
        l_item["glb_url"] = f"./models/glb/{m['glb']}"
        l_item["render_src"] = f"./renders/{m['render']}"
        linked_items.append(l_item)

    # 1. Portable website index.html
    web_html = build_html(linked_items, embed_assets=False)
    web_index = os.path.join(WEB_DIR, "index.html")
    with open(web_index, "w", encoding="utf-8") as f:
        f.write(web_html)

    # 2. Self-contained artifact HTML
    art_html = build_html(embedded_items, embed_assets=True)
    art_path = os.path.join(ARTIFACT_DIR, "bleach_npcs_showcase.html")
    with open(art_path, "w", encoding="utf-8") as f:
        f.write(art_html)

    print(f"Portable site: {web_index} ({os.path.getsize(web_index)/1024:.1f} KB)")
    print(f"Self-contained artifact: {art_path} ({os.path.getsize(art_path)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
