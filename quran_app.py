from flask import Flask, render_template_string, jsonify, request
import requests
from collections import Counter
import re

app = Flask(__name__)

BASE_URL = "http://api.alquran.cloud/v1"

def get_surah(number, edition="en.asad"):
    r = requests.get(f"{BASE_URL}/surah/{number}/{edition}", timeout=10)
    return r.json().get("data", {})

def get_surah_arabic(number):
    r = requests.get(f"{BASE_URL}/surah/{number}", timeout=10)
    return r.json().get("data", {})

def get_all_surahs_meta():
    r = requests.get(f"{BASE_URL}/surah", timeout=10)
    return r.json().get("data", [])

def search_quran(keyword):
    r = requests.get(f"{BASE_URL}/search/{keyword}/all/en.asad", timeout=10)
    return r.json().get("data", {})

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/meta")
def meta():
    return jsonify(get_all_surahs_meta())

@app.route("/api/surah/<int:number>")
def surah(number):
    eng = get_surah(number)
    ara = get_surah_arabic(number)
    verses, eng_verses, ara_verses = [], eng.get("ayahs", []), ara.get("ayahs", [])
    for i, av in enumerate(eng_verses):
        verses.append({
            "number":  av.get("numberInSurah"),
            "arabic":  ara_verses[i].get("text", "") if i < len(ara_verses) else "",
            "english": av.get("text", ""),
        })
    return jsonify({
        "name": eng.get("englishName"), "arabicName": eng.get("name"),
        "meaning": eng.get("englishNameTranslation"),
        "revelationType": eng.get("revelationType"),
        "numberOfAyahs": eng.get("numberOfAyahs"), "verses": verses,
    })

@app.route("/api/search")
def search():
    keyword = request.args.get("q", "").strip()
    if not keyword:
        return jsonify({"matches": [], "count": 0})
    data = search_quran(keyword)
    matches = data.get("matches", [])
    results = [{"surah": m.get("surah", {}).get("englishName"),
                "verse": m.get("numberInSurah"), "text": m.get("text")}
               for m in matches[:40]]
    return jsonify({"matches": results, "count": data.get("count", 0)})

@app.route("/api/wordfreq/<int:number>")
def wordfreq(number):
    data = get_surah(number)
    all_text = " ".join(a.get("text", "") for a in data.get("ayahs", []))
    stops = {"the","and","of","a","to","in","is","it","that","with","for","on",
             "his","he","their","they","who","this","was","but","not","be","from",
             "or","an","as","at","are","we","you","i","my","your","our","its","by",
             "do","so","if","no","has","had","him","her","have","what","will","one",
             "all","them","which","when","then","than","those","shall"}
    words = re.findall(r"[a-zA-Z']+", all_text.lower())
    filtered = [w for w in words if w not in stops and len(w) > 2]
    top = Counter(filtered).most_common(15)
    return jsonify([{"word": w, "count": c} for w, c in top])

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quran Insights</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:ital@0;1&family=Outfit:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --bg:#0b0f14; --panel:#111820; --panel2:#161e28; --border:#1e2a38;
    --gold:#c9a84c; --gold2:#a07830; --teal:#2aa9a0;
    --text:#dce8f0; --muted:#5a7080; --green:#3cb878;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--bg); color: var(--text);
         font-family: 'Outfit', sans-serif; font-weight: 300; min-height: 100vh; }

  /* ── hero ── */
  .hero {
    position: relative;
    height: 320px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
  }
  .hero-bg {
    position: absolute; inset: 0;
    background:
      radial-gradient(ellipse at 20% 50%, rgba(201,168,76,0.12) 0%, transparent 60%),
      radial-gradient(ellipse at 80% 50%, rgba(42,169,160,0.10) 0%, transparent 60%),
      linear-gradient(180deg, #0d1520 0%, #0b0f14 100%);
  }
  /* geometric star pattern overlay */
  .hero-pattern {
    position: absolute; inset: 0;
    background-image:
      repeating-linear-gradient(60deg, rgba(201,168,76,0.04) 0px, rgba(201,168,76,0.04) 1px, transparent 1px, transparent 40px),
      repeating-linear-gradient(-60deg, rgba(201,168,76,0.04) 0px, rgba(201,168,76,0.04) 1px, transparent 1px, transparent 40px),
      repeating-linear-gradient(0deg, rgba(201,168,76,0.03) 0px, rgba(201,168,76,0.03) 1px, transparent 1px, transparent 40px);
  }
  .hero-glow {
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 50% 100%, rgba(201,168,76,0.08) 0%, transparent 70%);
  }
  .hero-content { position: relative; z-index: 2; padding: 0 2rem; }
  .hero-arabic {
    font-family: 'Amiri', serif;
    font-size: 42px;
    color: var(--gold);
    letter-spacing: 4px;
    margin-bottom: 12px;
    text-shadow: 0 0 40px rgba(201,168,76,0.3);
  }
  .hero-title {
    font-size: 28px; font-weight: 600;
    letter-spacing: 1px; margin-bottom: 8px;
  }
  .hero-title span { color: var(--gold); }
  .hero-subtitle {
    font-size: 14px; color: var(--muted);
    max-width: 520px; line-height: 1.7;
  }
  .hero-border {
    position: absolute; bottom: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--gold), transparent);
  }
  /* decorative crescent */
  .hero-crescent {
    position: absolute; right: 8%; top: 50%; transform: translateY(-50%);
    font-size: 100px; opacity: 0.06; line-height: 1;
  }
  .hero-crescent-l {
    position: absolute; left: 8%; top: 50%; transform: translateY(-50%);
    font-size: 80px; opacity: 0.05; line-height: 1;
  }

  /* ── about strip ── */
  .about-strip {
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    padding: 0;
    overflow: hidden;
    max-height: 0;
    transition: max-height 0.4s ease, padding 0.3s ease;
  }
  .about-strip.open { max-height: 600px; padding: 2rem; }
  .about-grid {
    max-width: 1100px; margin: 0 auto;
    display: grid; grid-template-columns: repeat(3,1fr);
    gap: 1.5rem;
  }
  .about-card {
    background: var(--panel2); border: 1px solid var(--border);
    border-radius: 10px; padding: 1.2rem 1.4rem;
  }
  .about-icon { font-size: 24px; margin-bottom: 10px; }
  .about-title { font-size: 13px; font-weight: 600; color: var(--gold);
                  text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 8px; }
  .about-text  { font-size: 13px; color: #7a9aaa; line-height: 1.75; }
  .about-text strong { color: var(--text); font-weight: 500; }
  .how-list { list-style: none; display: flex; flex-direction: column; gap: 8px; }
  .how-list li {
    display: flex; align-items: flex-start; gap: 10px;
    font-size: 13px; color: #7a9aaa; line-height: 1.6;
  }
  .how-num {
    background: var(--gold); color: #111; font-weight: 600;
    font-size: 10px; width: 18px; height: 18px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; margin-top: 2px;
  }
  .toggle-about {
    display: block; margin: 0 auto;
    background: transparent; border: 1px solid var(--border);
    color: var(--muted); padding: 6px 20px; border-radius: 20px;
    font-family: 'Outfit', sans-serif; font-size: 12px;
    cursor: pointer; transition: all 0.15s;
    position: relative; z-index: 3;
    margin-top: -18px;
  }
  .toggle-about:hover { border-color: var(--gold); color: var(--gold); }

  /* ── header bar ── */
  header {
    background: var(--panel); border-bottom: 1px solid var(--border);
    padding: 0 2rem; height: 52px;
    display: flex; align-items: center; justify-content: space-between;
  }
  .header-left { font-size: 12px; color: var(--muted); }
  .header-right { font-size: 12px; color: var(--muted); }

  /* ── app layout ── */
  .app { display: grid; grid-template-columns: 280px 1fr; min-height: calc(100vh - 440px); }

  /* sidebar */
  aside {
    background: var(--panel); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; overflow: hidden;
  }
  .sidebar-title {
    padding: 1rem 1.2rem 0.5rem;
    font-size: 10px; text-transform: uppercase;
    letter-spacing: 1.5px; color: var(--muted); font-weight: 500;
  }
  .search-wrap { padding: 0.4rem 1rem 0.8rem; }
  .search-wrap input {
    width: 100%; background: var(--panel2); border: 1px solid var(--border);
    border-radius: 6px; padding: 8px 12px; color: var(--text);
    font-family: 'Outfit', sans-serif; font-size: 13px; outline: none;
  }
  .search-wrap input:focus { border-color: var(--gold); }
  .surah-list { overflow-y: auto; flex: 1; }
  .surah-item {
    padding: 9px 1.2rem; cursor: pointer;
    display: flex; align-items: center; gap: 10px;
    border-left: 3px solid transparent; transition: all 0.12s;
  }
  .surah-item:hover { background: var(--panel2); }
  .surah-item.active { background: var(--panel2); border-left-color: var(--gold); }
  .surah-num { font-size: 11px; color: var(--muted); width: 22px; text-align: right; flex-shrink: 0; }
  .surah-info { flex: 1; min-width: 0; }
  .surah-en { font-size: 13px; font-weight: 500; white-space: nowrap;
               overflow: hidden; text-overflow: ellipsis; }
  .surah-ar { font-size: 13px; font-family: 'Amiri', serif; color: var(--gold); }
  .surah-meta { font-size: 10px; color: var(--muted); margin-top: 2px; }
  .rev-badge {
    font-size: 9px; padding: 1px 6px; border-radius: 3px;
    font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;
  }
  .mecca  { background: #2a1e08; color: #c9a84c; border: 1px solid #5a3e10; }
  .medina { background: #0a1e2a; color: #2aa9a0; border: 1px solid #0e3a50; }

  /* content */
  .content { padding: 1.8rem 2rem; overflow-y: auto; }
  .tabs { display: flex; gap: 4px; margin-bottom: 1.5rem; }
  .tab {
    padding: 7px 18px; border-radius: 6px; cursor: pointer;
    font-size: 13px; font-weight: 500; border: 1px solid var(--border);
    background: transparent; color: var(--muted); transition: all 0.12s;
  }
  .tab.active { background: var(--gold); color: #111; border-color: var(--gold); }
  .tab:hover:not(.active) { color: var(--text); border-color: #2e3e50; }

  .gsearch { display: flex; gap: 10px; margin-bottom: 1.5rem; }
  .gsearch input {
    flex: 1; background: var(--panel); border: 1px solid var(--border);
    border-radius: 6px; padding: 10px 14px; color: var(--text);
    font-family: 'Outfit', sans-serif; font-size: 14px; outline: none;
  }
  .gsearch input:focus { border-color: var(--gold); }
  .gsearch button {
    background: var(--gold); color: #111; border: none;
    padding: 10px 22px; border-radius: 6px; cursor: pointer;
    font-family: 'Outfit', sans-serif; font-weight: 600; font-size: 14px;
  }
  .gsearch button:hover { background: var(--gold2); color: #fff; }

  .stats { display: grid; grid-template-columns: repeat(3,1fr); gap: 12px; margin-bottom: 1.5rem; }
  .stat {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 1rem 1.2rem;
  }
  .stat-label { font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
                 color: var(--muted); margin-bottom: 6px; }
  .stat-val   { font-size: 28px; font-weight: 600; color: var(--gold); }
  .stat-sub   { font-size: 12px; color: var(--muted); margin-top: 4px; }

  .verse-list { display: flex; flex-direction: column; gap: 12px; }
  .verse-card {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 1.2rem 1.4rem;
  }
  .verse-num { font-size: 11px; color: var(--gold); font-weight: 600;
                margin-bottom: 8px; letter-spacing: 0.5px; }
  .verse-arabic {
    font-family: 'Amiri', serif; font-size: 22px;
    direction: rtl; text-align: right; color: var(--text);
    line-height: 1.9; margin-bottom: 10px;
    border-bottom: 1px solid var(--border); padding-bottom: 10px;
  }
  .verse-english { font-size: 14px; color: #9ab0c0; line-height: 1.8; }

  .result-card {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 8px; padding: 1rem 1.2rem; margin-bottom: 10px;
  }
  .result-ref  { font-size: 11px; color: var(--gold); font-weight: 600; margin-bottom: 6px; }
  .result-text { font-size: 14px; color: #9ab0c0; line-height: 1.7; }
  .result-count { font-size: 13px; color: var(--muted); margin-bottom: 1rem; }

  .freq-list { display: flex; flex-direction: column; gap: 8px; }
  .freq-row  { display: flex; align-items: center; gap: 12px; }
  .freq-word { font-size: 13px; font-weight: 500; width: 120px; }
  .freq-bar-wrap { flex: 1; background: var(--panel2); border-radius: 4px; height: 20px; overflow: hidden; }
  .freq-bar {
    height: 100%; background: var(--teal); border-radius: 4px;
    transition: width 0.5s ease; display: flex; align-items: center;
    padding-left: 8px; font-size: 11px; color: #fff; font-weight: 500;
  }

  .spinner { text-align: center; padding: 3rem; color: var(--muted); font-size: 14px; }
  .empty   { text-align: center; padding: 4rem; color: var(--muted); }
  .empty-icon { font-size: 48px; margin-bottom: 1rem; }

  .surah-list::-webkit-scrollbar { width: 4px; }
  .surah-list::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

  /* search tip chips */
  .tip-chips { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 1.2rem; }
  .chip {
    background: var(--panel2); border: 1px solid var(--border);
    border-radius: 20px; padding: 5px 14px; font-size: 12px;
    color: var(--muted); cursor: pointer; transition: all 0.12s;
  }
  .chip:hover { border-color: var(--gold); color: var(--gold); }
</style>
</head>
<body>

<!-- ── HERO ── -->
<div class="hero">
  <div class="hero-bg"></div>
  <div class="hero-pattern"></div>
  <div class="hero-glow"></div>
  <div class="hero-crescent">☪</div>
  <div class="hero-crescent-l">✦</div>
  <div class="hero-content">
    <div class="hero-arabic">القرآن الكريم</div>
    <div class="hero-title">Quran <span>Insights</span> Dashboard</div>
    <div class="hero-subtitle">
      Explore, search, and analyze the Holy Quran — 114 surahs, 6,236 verses,
      in Arabic with English translation side by side.
    </div>
    <button class="toggle-about" onclick="toggleAbout(this)" style="margin-top:1.2rem">
      ▾ &nbsp;How to use this app
    </button>
  </div>
  <div class="hero-border"></div>
</div>

<!-- ── ABOUT STRIP ── -->
<div class="about-strip" id="aboutStrip">
  <div class="about-grid">

    <div class="about-card">
      <div class="about-icon">📖</div>
      <div class="about-title">What is this?</div>
      <div class="about-text">
        This dashboard connects to the free <strong>Al Quran Cloud API</strong> to pull
        live Quran data — no downloads, no database. You can read any of the
        <strong>114 surahs</strong> in Arabic alongside the English translation by
        Muhammad Asad, one of the most respected modern scholars.
        The data resets nothing — every load is fresh from the source.
      </div>
    </div>

    <div class="about-card">
      <div class="about-icon">🔍</div>
      <div class="about-title">How to search</div>
      <ul class="how-list">
        <li><span class="how-num">1</span><span>Use the <strong>sidebar filter</strong> to find a surah by name or number.</span></li>
        <li><span class="how-num">2</span><span>Click a surah to load its verses in the <strong>Verses tab</strong> — Arabic on top, English below each.</span></li>
        <li><span class="how-num">3</span><span>Switch to <strong>Word Frequency</strong> to see the most used words in that surah as a bar chart.</span></li>
        <li><span class="how-num">4</span><span>Use <strong>Global Search</strong> to find any word or theme across all 114 surahs at once.</span></li>
      </ul>
    </div>

    <div class="about-card">
      <div class="about-icon">💡</div>
      <div class="about-title">Search ideas to try</div>
      <div class="about-text">
        Try searching <strong>mercy</strong> to find every verse referencing compassion.
        Search <strong>light</strong> to explore how illumination is used as metaphor.
        Try <strong>patience</strong>, <strong>paradise</strong>, <strong>knowledge</strong>,
        or <strong>creation</strong> to trace themes across the entire text.
        The Word Frequency tab works best on longer surahs like
        <strong>Al-Baqarah (2)</strong> or <strong>Al-Imran (3)</strong>.
      </div>
    </div>

  </div>
</div>

<!-- ── SUB HEADER ── -->
<header>
  <div class="header-left">114 Surahs &nbsp;·&nbsp; 6,236 Verses &nbsp;·&nbsp; Translation: Muhammad Asad</div>
  <div class="header-right" id="clock"></div>
</header>

<!-- ── APP ── -->
<div class="app">
  <aside>
    <div class="sidebar-title">Select a Surah</div>
    <div class="search-wrap">
      <input type="text" id="filterInput" placeholder="Filter by name or number…" oninput="filterSurahs()">
    </div>
    <div class="surah-list" id="surahList">
      <div class="spinner">Loading…</div>
    </div>
  </aside>

  <div class="content">
    <div class="tabs">
      <button class="tab active" onclick="switchTab('verses',this)">Verses</button>
      <button class="tab" onclick="switchTab('wordfreq',this)">Word Frequency</button>
      <button class="tab" onclick="switchTab('search',this)">Global Search</button>
    </div>

    <div id="tab-verses">
      <div class="empty"><div class="empty-icon">📖</div><p>Select a surah from the sidebar to begin.</p></div>
    </div>

    <div id="tab-wordfreq" style="display:none">
      <div class="empty"><div class="empty-icon">📊</div><p>Select a surah to see its top words.</p></div>
    </div>

    <div id="tab-search" style="display:none">
      <div class="gsearch">
        <input type="text" id="searchInput" placeholder='Search all 114 surahs… e.g. "mercy", "light", "paradise"'
               onkeydown="if(event.key==='Enter') doSearch()">
        <button onclick="doSearch()">Search</button>
      </div>
      <div class="tip-chips">
        <span style="font-size:12px;color:var(--muted);align-self:center">Try:</span>
        <span class="chip" onclick="quickSearch('mercy')">mercy</span>
        <span class="chip" onclick="quickSearch('light')">light</span>
        <span class="chip" onclick="quickSearch('patience')">patience</span>
        <span class="chip" onclick="quickSearch('paradise')">paradise</span>
        <span class="chip" onclick="quickSearch('knowledge')">knowledge</span>
        <span class="chip" onclick="quickSearch('creation')">creation</span>
        <span class="chip" onclick="quickSearch('prayer')">prayer</span>
      </div>
      <div id="searchResults">
        <div class="empty"><div class="empty-icon">🔍</div><p>Enter a word or click a suggestion above.</p></div>
      </div>
    </div>
  </div>
</div>

<script>
let allSurahs = [], currentSurah = null, activeTab = 'verses';

function tick() {
  document.getElementById('clock').textContent =
    new Date().toLocaleTimeString('en-US',{hour:'2-digit',minute:'2-digit',second:'2-digit'});
}
tick(); setInterval(tick, 1000);

function toggleAbout(btn) {
  const strip = document.getElementById('aboutStrip');
  strip.classList.toggle('open');
  btn.textContent = strip.classList.contains('open') ? '▴  Close' : '▾  How to use this app';
}

async function loadMeta() {
  const res = await fetch('/api/meta');
  allSurahs = await res.json();
  renderSurahList(allSurahs);
}

function renderSurahList(list) {
  document.getElementById('surahList').innerHTML = list.map(s => `
    <div class="surah-item" onclick="loadSurah(${s.number})" id="si-${s.number}">
      <div class="surah-num">${s.number}</div>
      <div class="surah-info">
        <div style="display:flex;align-items:center;justify-content:space-between">
          <span class="surah-en">${s.englishName}</span>
          <span class="surah-ar">${s.name}</span>
        </div>
        <div style="display:flex;align-items:center;gap:6px;margin-top:3px">
          <span class="surah-meta">${s.numberOfAyahs} verses</span>
          <span class="rev-badge ${s.revelationType==='Meccan'?'mecca':'medina'}">${s.revelationType}</span>
        </div>
      </div>
    </div>`).join('');
}

function filterSurahs() {
  const q = document.getElementById('filterInput').value.toLowerCase();
  renderSurahList(allSurahs.filter(s =>
    s.englishName.toLowerCase().includes(q) ||
    s.englishNameTranslation.toLowerCase().includes(q) ||
    String(s.number).includes(q)));
}

async function loadSurah(num) {
  currentSurah = num;
  document.querySelectorAll('.surah-item').forEach(el => el.classList.remove('active'));
  const si = document.getElementById('si-' + num);
  if (si) si.classList.add('active');
  if (activeTab === 'verses')   await renderVerses(num);
  if (activeTab === 'wordfreq') await renderWordFreq(num);
}

async function renderVerses(num) {
  document.getElementById('tab-verses').innerHTML = '<div class="spinner">Loading verses…</div>';
  const res = await fetch('/api/surah/' + num);
  const d   = await res.json();
  document.getElementById('tab-verses').innerHTML =
    `<div class="stats">
       <div class="stat"><div class="stat-label">Surah Name</div>
         <div class="stat-val" style="font-size:18px">${d.name}</div>
         <div class="stat-sub">${d.meaning}</div></div>
       <div class="stat"><div class="stat-label">Total Verses</div>
         <div class="stat-val">${d.numberOfAyahs}</div><div class="stat-sub">Ayahs</div></div>
       <div class="stat"><div class="stat-label">Revelation</div>
         <div class="stat-val" style="font-size:18px;color:${d.revelationType==='Meccan'?'var(--gold)':'var(--teal)'}">${d.revelationType}</div>
         <div class="stat-sub">${d.arabicName}</div></div>
     </div>
     <div class="verse-list">${d.verses.map(v=>`
       <div class="verse-card">
         <div class="verse-num">Verse ${v.number}</div>
         <div class="verse-arabic">${v.arabic}</div>
         <div class="verse-english">${v.english}</div>
       </div>`).join('')}
     </div>`;
}

async function renderWordFreq(num) {
  document.getElementById('tab-wordfreq').innerHTML = '<div class="spinner">Analyzing…</div>';
  const res  = await fetch('/api/wordfreq/' + num);
  const data = await res.json();
  if (!data.length) { document.getElementById('tab-wordfreq').innerHTML='<div class="empty"><p>No data.</p></div>'; return; }
  const max = data[0].count;
  document.getElementById('tab-wordfreq').innerHTML =
    `<h3 style="margin-bottom:1rem;font-weight:500;color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:1px">Top 15 Words — Surah ${num}</h3>
     <div class="freq-list">${data.map(d=>`
       <div class="freq-row">
         <div class="freq-word">${d.word}</div>
         <div class="freq-bar-wrap">
           <div class="freq-bar" style="width:${Math.round(d.count/max*100)}%">${d.count}</div>
         </div>
       </div>`).join('')}
     </div>`;
}

async function doSearch() {
  const q = document.getElementById('searchInput').value.trim();
  if (!q) return;
  document.getElementById('searchResults').innerHTML = '<div class="spinner">Searching all 114 surahs…</div>';
  const res  = await fetch('/api/search?q=' + encodeURIComponent(q));
  const data = await res.json();
  if (!data.matches.length) {
    document.getElementById('searchResults').innerHTML =
      `<div class="empty"><div class="empty-icon">🔍</div><p>No results for "<strong>${q}</strong>".</p></div>`;
    return;
  }
  document.getElementById('searchResults').innerHTML =
    `<div class="result-count">${data.count} matches found for "<strong>${q}</strong>" — showing top ${data.matches.length}</div>` +
    data.matches.map(m=>`
      <div class="result-card">
        <div class="result-ref">${m.surah} · Verse ${m.verse}</div>
        <div class="result-text">${m.text}</div>
      </div>`).join('');
}

function quickSearch(word) {
  document.getElementById('searchInput').value = word;
  switchTab('search', document.querySelectorAll('.tab')[2]);
  doSearch();
}

function switchTab(name, btn) {
  activeTab = name;
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  btn.classList.add('active');
  ['verses','wordfreq','search'].forEach(t => {
    document.getElementById('tab-'+t).style.display = t===name?'block':'none';
  });
  if (currentSurah) {
    if (name==='verses')   renderVerses(currentSurah);
    if (name==='wordfreq') renderWordFreq(currentSurah);
  }
}

loadMeta();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(debug=True)