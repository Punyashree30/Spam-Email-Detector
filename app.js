/* ═══════════════════════════════════════════════
   Smart Spam Detector — app.js
   ═══════════════════════════════════════════════ */

const API = 'http://localhost:5000';

// ── State ──────────────────────────────────────
let demoData = null;
let pieChart  = null;
let barChart  = null;

// ── Avatar colours ─────────────────────────────
const PALETTE = ['#EA4335','#34a853','#1a73e8','#fbbc04','#9c27b0','#00897b','#e67e22','#e91e63'];
function avatarColor(str) {
  let h = 0;
  for (const c of (str || '')) h = c.charCodeAt(0) + ((h << 5) - h);
  return PALETTE[Math.abs(h) % PALETTE.length];
}
function initial(str) {
  return (str || '?').replace(/[._\-@]/g, ' ').trim().charAt(0).toUpperCase();
}

// ═══════════════════════════════════════════════
// NAVIGATION
// ═══════════════════════════════════════════════
function showView(name) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.topnav-item').forEach(b => b.classList.remove('active'));
  document.getElementById('view-' + name).classList.add('active');
  const btn = document.getElementById('nav-' + name);
  if (btn) btn.classList.add('active');
  if (name === 'stats' && demoData) renderStats();
}

// ═══════════════════════════════════════════════
// DEMO INBOX
// ═══════════════════════════════════════════════
async function loadDemoEmails() {
  const btn    = document.getElementById('scan-btn');
  const loader = document.getElementById('inbox-loader');
  const list   = document.getElementById('email-list');
  const bar    = document.getElementById('summary-bar');

  btn.disabled = true;
  btn.textContent = 'Scanning…';
  loader.style.display = 'flex';
  list.innerHTML = '';
  bar.style.display = 'none';

  try {
    const res  = await fetch(API + '/demo-emails');
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Request failed');

    demoData = data;

    // Nav badge
    const badge = document.getElementById('spam-badge');
    badge.textContent = data.spam_count;
    badge.style.display = data.spam_count > 0 ? 'inline' : 'none';

    // Summary pills
    document.getElementById('sum-spam').textContent  = data.spam_count;
    document.getElementById('sum-safe').textContent  = data.safe_count;
    document.getElementById('sum-total').textContent = data.total;
    bar.style.display = 'flex';

    // Rows
    list.innerHTML = '';
    data.emails.forEach((email, i) => list.appendChild(makeRow(email, i)));

  } catch (err) {
    list.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">⚠️</div>
        <p class="empty-title">Could not connect</p>
        <p class="empty-sub">${esc(err.message)}<br>Make sure Flask is running on port 5000.</p>
      </div>`;
  } finally {
    loader.style.display = 'none';
    btn.disabled = false;
    btn.innerHTML = `<svg viewBox="0 0 24 24" width="16" height="16"><path d="M17.65 6.35A7.958 7.958 0 0012 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0112 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z" fill="currentColor"/></svg> Scan Inbox`;
  }
}

function makeRow(email, index) {
  const div = document.createElement('div');
  div.className = 'email-row' + (email.is_spam ? ' is-spam' : '');
  div.style.animationDelay = (index * 35) + 'ms';
  div.onclick = () => openModal(email);

  const color  = avatarColor(email.sender);
  const init   = initial(email.sender);
  const tag    = email.is_spam ? 'spam' : 'safe';
  const label  = email.is_spam ? '🔴 Spam' : '🟢 Safe';
  const prob   = email.is_spam ? email.spam_probability : email.safe_probability;

  div.innerHTML = `
    <div class="row-avatar" style="background:${color}">${init}</div>
    <div class="row-content">
      <div class="row-sender">${esc(email.sender)}</div>
      <div class="row-subject">${esc(email.subject)} <span class="row-preview">— ${esc(email.preview)}</span></div>
    </div>
    <span class="verdict-tag ${tag}">${label}</span>
    <span class="row-prob">${prob}%</span>
  `;
  return div;
}

// ═══════════════════════════════════════════════
// PASTE & DETECT
// ═══════════════════════════════════════════════
async function analyzeText() {
  const text = (document.getElementById('paste-input').value || '').trim();
  if (!text) { alert('Please paste some email text first.'); return; }

  const loader = document.getElementById('paste-loader');
  const result = document.getElementById('paste-result');
  const ph     = document.getElementById('paste-placeholder');

  loader.style.display = 'flex';
  result.innerHTML = '';
  ph.style.display = 'none';

  try {
    const res  = await fetch(API + '/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Failed');
    result.innerHTML = buildResultCard(data);
    animateBars();
  } catch (err) {
    result.innerHTML = `<p style="color:var(--red);padding:12px 0">⚠ ${esc(err.message)}</p>`;
  } finally {
    loader.style.display = 'none';
  }
}

function clearPaste() {
  document.getElementById('paste-input').value = '';
  document.getElementById('paste-result').innerHTML = '';
  document.getElementById('paste-placeholder').style.display = 'flex';
}

// ═══════════════════════════════════════════════
// UPLOAD EML
// ═══════════════════════════════════════════════
function handleDragOver(e) {
  e.preventDefault();
  document.getElementById('drop-zone').classList.add('dragover');
}
function handleDragLeave() {
  document.getElementById('drop-zone').classList.remove('dragover');
}
function handleDrop(e) {
  e.preventDefault();
  document.getElementById('drop-zone').classList.remove('dragover');
  const file = e.dataTransfer.files[0];
  if (file) processEml(file);
}
function handleFileSelect(e) {
  const file = e.target.files[0];
  if (file) processEml(file);
}

async function processEml(file) {
  if (!file.name.toLowerCase().endsWith('.eml')) {
    alert('Please select a .eml file.'); return;
  }

  const loader = document.getElementById('eml-loader');
  const result = document.getElementById('eml-result');
  const ph     = document.getElementById('eml-placeholder');

  loader.style.display = 'flex';
  result.innerHTML = '';
  ph.style.display = 'none';

  const form = new FormData();
  form.append('file', file);

  try {
    const res  = await fetch(API + '/upload-eml', { method: 'POST', body: form });
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Parse failed');

    result.innerHTML = `
      <div style="margin-bottom:16px;padding:14px;background:var(--gray-50);border-radius:8px;border:1px solid var(--gray-200)">
        <div style="font-size:11px;font-weight:700;letter-spacing:.4px;text-transform:uppercase;color:var(--gray-500);margin-bottom:8px">Parsed Email</div>
        <div style="font-weight:700;font-size:14px;margin-bottom:3px">${esc(data.subject)}</div>
        <div style="font-size:12px;color:var(--gray-500);margin-bottom:8px">${esc(data.sender)}</div>
        <div style="font-size:13px;color:var(--gray-700)">${esc(data.body_preview)}</div>
      </div>
      ${buildResultCard(data)}`;
    animateBars();
  } catch (err) {
    result.innerHTML = `<p style="color:var(--red);padding:12px 0">⚠ ${esc(err.message)}</p>`;
  } finally {
    loader.style.display = 'none';
  }
}

// ═══════════════════════════════════════════════
// RESULT CARD BUILDER
// ═══════════════════════════════════════════════
function buildResultCard(data) {
  const isSpam  = data.is_spam;
  const emoji   = isSpam ? '🚨' : '✅';
  const label   = isSpam ? 'SPAM DETECTED' : 'SAFE EMAIL';
  const cls     = isSpam ? 'spam' : 'safe';
  const spamW   = data.spam_probability;
  const safeW   = data.safe_probability;

  return `
    <div class="result-card">
      <div class="result-banner ${cls}-banner">
        <div class="result-emoji">${emoji}</div>
        <div>
          <div class="result-verdict ${cls}-text">${label}</div>
          <div class="result-conf">Confidence: ${data.confidence}%</div>
        </div>
      </div>
      <div class="prob-row">
        <div class="prob-header"><span>🔴 Spam Probability</span><span>${spamW}%</span></div>
        <div class="prob-track"><div class="prob-fill f-spam" data-w="${spamW}" style="width:0%"></div></div>
      </div>
      <div class="prob-row">
        <div class="prob-header"><span>🟢 Safe Probability</span><span>${safeW}%</span></div>
        <div class="prob-track"><div class="prob-fill f-safe" data-w="${safeW}" style="width:0%"></div></div>
      </div>
    </div>`;
}

function animateBars() {
  setTimeout(() => {
    document.querySelectorAll('.prob-fill[data-w]').forEach(el => {
      el.style.width = el.dataset.w + '%';
    });
  }, 50);
}

// ═══════════════════════════════════════════════
// MODAL
// ═══════════════════════════════════════════════
function openModal(email) {
  const color = avatarColor(email.sender);
  const init  = initial(email.sender);

  document.getElementById('modal-avatar').style.background = color;
  document.getElementById('modal-avatar').textContent = init;
  document.getElementById('modal-sender').textContent  = email.sender;
  document.getElementById('modal-date').textContent    = email.date || '';
  document.getElementById('modal-subject').textContent = email.subject;
  document.getElementById('modal-verdict').innerHTML   = buildResultCard(email);
  document.getElementById('modal-body').textContent    = email.body || email.body_preview || '';
  document.getElementById('modal-overlay').classList.add('open');
  setTimeout(animateBars, 50);
}
function closeModal() {
  document.getElementById('modal-overlay').classList.remove('open');
}
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

// ═══════════════════════════════════════════════
// STATISTICS
// ═══════════════════════════════════════════════
function renderStats() {
  if (!demoData) return;

  document.getElementById('no-data-msg').style.display    = 'none';
  document.getElementById('stats-content').style.display  = 'block';

  document.getElementById('stat-total').textContent = demoData.total;
  document.getElementById('stat-spam').textContent  = demoData.spam_count;
  document.getElementById('stat-safe').textContent  = demoData.safe_count;
  document.getElementById('stat-rate').textContent  = Math.round(demoData.spam_count / demoData.total * 100) + '%';

  // Pie chart
  if (pieChart) pieChart.destroy();
  pieChart = new Chart(document.getElementById('pie-chart').getContext('2d'), {
    type: 'doughnut',
    data: {
      labels: ['Spam', 'Safe'],
      datasets: [{
        data: [demoData.spam_count, demoData.safe_count],
        backgroundColor: ['#EA4335', '#34a853'],
        borderWidth: 0, hoverOffset: 6,
      }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom', labels: { font: { size: 13, family: 'Roboto' }, padding: 16 } },
      },
      cutout: '62%',
    },
  });

  // Bar chart — bucket by spam probability
  const buckets = { '0–20': 0, '21–40': 0, '41–60': 0, '61–80': 0, '81–100': 0 };
  demoData.emails.forEach(e => {
    const p = e.spam_probability;
    if      (p <= 20) buckets['0–20']++;
    else if (p <= 40) buckets['21–40']++;
    else if (p <= 60) buckets['41–60']++;
    else if (p <= 80) buckets['61–80']++;
    else              buckets['81–100']++;
  });

  if (barChart) barChart.destroy();
  barChart = new Chart(document.getElementById('bar-chart').getContext('2d'), {
    type: 'bar',
    data: {
      labels: Object.keys(buckets).map(k => k + '%'),
      datasets: [{
        label: 'Emails',
        data: Object.values(buckets),
        backgroundColor: ['#34a853','#81c995','#fbbc04','#f28b82','#EA4335'],
        borderRadius: 6, borderWidth: 0,
      }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { ticks: { stepSize: 1 }, grid: { color: '#f1f3f4' } },
        x: { grid: { display: false } },
      },
    },
  });
}

// ═══════════════════════════════════════════════
// UTILS
// ═══════════════════════════════════════════════
function esc(str) {
  return String(str || '')
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}