/* 课文动画引擎核心：时间轴、缓动、SVG 构建、镜头管理、相机、字幕、片头片尾、纸纹理。
 * 所有画面都是时间 t 的纯函数：window.seek(t) 渲染任意时刻，保证逐帧截图稳定可复现。 */
(function () {
  const params = new URLSearchParams(location.search);
  const ASPECT = params.get('aspect') || 'landscape';
  const PORTRAIT = ASPECT === 'portrait';
  const W = PORTRAIT ? 1080 : 1920, H = PORTRAIT ? 1920 : 1080;
  document.body.classList.add(ASPECT);
  const T = window.TIMING || { duration: 30, items: [] };
  const NS = 'http://www.w3.org/2000/svg';

  // ---------------- 数学 / 缓动 ----------------
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = {
    lin: k => k,
    in: k => k * k * k,
    out: k => 1 - Math.pow(1 - k, 3),
    inOut: k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
    sine: k => 0.5 - 0.5 * Math.cos(Math.PI * k),
    back: k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); },
    elastic: k => k === 0 ? 0 : k === 1 ? 1 : Math.pow(2, -10 * k) * Math.sin((k * 10 - 0.75) * (2 * Math.PI) / 3) + 1,
  };
  /** t 在 [a,b] 之间的进度（0..1），可选缓动 */
  const prog = (t, a, b, e = 'inOut') => ease[e](clamp((t - a) / (b - a)));
  /** 进入-保持-退出 的包络 */
  const pulse = (t, a, b, fi = 0.3, fo = 0.3) => Math.min(prog(t, a, a + fi, 'out'), 1 - prog(t, b - fo, b, 'in'));
  /** 关键帧插值：keys = [[t, v], ...]，v 可以是数字或数组 */
  function keys(t, ks, e = 'inOut') {
    if (t <= ks[0][0]) return ks[0][1];
    for (let i = 1; i < ks.length; i++) {
      if (t <= ks[i][0]) {
        const [t0, v0] = ks[i - 1], [t1, v1] = ks[i];
        const k = ease[ks[i][2] || e]((t - t0) / (t1 - t0));
        return Array.isArray(v0) ? v0.map((x, j) => lerp(x, v1[j], k)) : lerp(v0, v1, k);
      }
    }
    return ks[ks.length - 1][1];
  }
  function rng(seed) { // mulberry32
    let a = seed >>> 0;
    return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  }
  const wave = (t, f = 1, ph = 0) => Math.sin((t * f + ph) * Math.PI * 2);

  // ---------------- 课文时间 ----------------
  const items = T.items || [];
  const sents = items.filter(i => i.kind === 'sent');
  const S = i => sents[i] || { start: 0, end: 0, chars: [], text: '' };
  /** 第 i 句里第 nth 次出现 word 的开始时刻 */
  function at(i, word, nth = 0) {
    const s = S(i); let idx = -1;
    for (let k = 0; k <= nth; k++) { idx = s.text.indexOf(word, idx + 1); if (idx < 0) break; }
    if (idx < 0) { console.warn('找不到词', i, word); return s.start; }
    return s.chars[idx];
  }
  /** word 读完的时刻 */
  function after(i, word, nth = 0) {
    const s = S(i); let idx = -1;
    for (let k = 0; k <= nth; k++) idx = s.text.indexOf(word, idx + 1);
    const j = idx + word.length;
    return j < s.chars.length ? s.chars[j] : s.end;
  }
  const titleItem = items.find(i => i.kind === 'title');
  const authorItem = items.find(i => i.kind === 'author');
  /** 某时刻是否正在朗读（用于嘴巴开合） */
  function speaking(t) {
    for (const it of items) if (t >= it.start && t <= it.end) return true;
    return false;
  }

  // ---------------- DOM / SVG ----------------
  const stage = document.getElementById('stage') || document.body;
  stage.style.width = W + 'px'; stage.style.height = H + 'px';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('width', W); svg.setAttribute('height', H);
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.id = 'svg';
  stage.appendChild(svg);
  const defs = document.createElementNS(NS, 'defs');
  svg.appendChild(defs);

  function el(tag, attrs = {}, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  const g = (parent, attrs = {}) => el('g', attrs, parent);
  /** 插入一段 SVG 字符串，返回新建的 <g> */
  function add(parent, str, attrs = {}) {
    const wrap = g(parent, attrs);
    wrap.insertAdjacentHTML('beforeend', str);
    return wrap;
  }
  function def(str) { defs.insertAdjacentHTML('beforeend', str); }
  let uidN = 0;
  const uid = p => (p || 'u') + (++uidN);
  const tf = (e, s) => { e.setAttribute('transform', s); };
  const op = (e, v) => { e.setAttribute('opacity', clamp(v).toFixed(3)); };

  /** 线性渐变 / 径向渐变，返回 url(#id) */
  function lg(stops, x1 = 0, y1 = 0, x2 = 0, y2 = 1) {
    const id = uid('lg');
    def(`<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}" stop-opacity="${a ?? 1}"/>`).join('')}</linearGradient>`);
    return `url(#${id})`;
  }
  function rg(stops, cx = 0.5, cy = 0.5, r = 0.5, fx, fy) {
    const id = uid('rg');
    def(`<radialGradient id="${id}" cx="${cx}" cy="${cy}" r="${r}" ${fx != null ? `fx="${fx}" fy="${fy}"` : ''}>${stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}" stop-opacity="${a ?? 1}"/>`).join('')}</radialGradient>`);
    return `url(#${id})`;
  }

  // ---------------- 镜头管理 ----------------
  const world = g(svg, { id: 'world' });
  const shots = [];
  /** 新建镜头：{start, end, fadeIn, fadeOut, build(root, cam) => update(t, lt)} */
  function shot(o) {
    const root = g(world, { 'data-shot': o.name || '' });
    root.style.display = 'none';
    const cam = g(root);
    const s = Object.assign({ fadeIn: 0.7, fadeOut: 0.7 }, o, { root, cam });
    s.update = o.build(cam, s) || (() => { });
    shots.push(s);
    return s;
  }
  /** 相机：cx, cy 为世界坐标中心，z 缩放。竖屏时画面重心略靠上（给字幕留位置） */
  function camera(camG, cx, cy, z = 1, rot = 0) {
    const ay = PORTRAIT ? 0.42 : 0.5;
    tf(camG, `translate(${W / 2},${H * ay}) rotate(${rot}) scale(${z}) translate(${-cx},${-cy})`);
  }
  /** 横竖屏不同取值 */
  const P = (land, port) => PORTRAIT ? port : land;

  // ---------------- 覆盖层：纸纹理、暗角、光晕 ----------------
  const overlay = g(svg, { id: 'overlay', 'pointer-events': 'none' });
  function paperTexture() {
    const c = document.createElement('canvas');
    c.width = 512; c.height = 512;
    const x = c.getContext('2d');
    const img = x.createImageData(512, 512);
    const r = rng(42);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 200 + r() * 55;
      img.data[i] = v; img.data[i + 1] = v * 0.98; img.data[i + 2] = v * 0.94; img.data[i + 3] = 255;
    }
    x.putImageData(img, 0, 0);
    // 纤维
    x.globalAlpha = 0.08;
    for (let i = 0; i < 500; i++) {
      x.strokeStyle = r() > 0.5 ? '#8a7a60' : '#ffffff';
      x.beginPath(); const a = r() * 512, b = r() * 512, l = 5 + r() * 25, ang = r() * 6.28;
      x.moveTo(a, b); x.lineTo(a + Math.cos(ang) * l, b + Math.sin(ang) * l); x.stroke();
    }
    return c.toDataURL();
  }
  const pid = uid('paper');
  def(`<pattern id="${pid}" width="512" height="512" patternUnits="userSpaceOnUse"><image href="${paperTexture()}" width="512" height="512"/></pattern>`);
  el('rect', { width: W, height: H, fill: `url(#${pid})`, opacity: 0.10, style: 'mix-blend-mode:multiply' }, overlay);
  el('rect', { width: W, height: H, fill: rg([[0.6, '#000', 0], [1, '#2a1a08', 0.22]], 0.5, 0.5, 0.78) }, overlay);
  const flash = el('rect', { width: W, height: H, fill: '#fff8e8', opacity: 0 }, overlay);
  const fadeBlack = el('rect', { width: W, height: H, fill: '#1a1208', opacity: 0 }, overlay);

  // ---------------- 字幕（卡拉 OK 式逐字点亮） ----------------
  const sub = document.createElement('div');
  sub.id = 'subtitle';
  stage.appendChild(sub);
  const subInner = document.createElement('div');
  subInner.className = 'sub-inner';
  sub.appendChild(subInner);
  let curLineKey = null, curSpans = [];
  function renderSubtitle(t) {
    let found = null;
    for (const s of sents) {
      if (t < s.start - 0.25 || t > s.end + 0.6) continue;
      for (const ln of s.lines) {
        if (t >= ln.start - 0.25 && (t < ln.end || ln === s.lines[s.lines.length - 1])) found = { s, ln };
      }
    }
    if (!found) { sub.style.opacity = 0; return; }
    const { s, ln } = found;
    const key = s.idx + ':' + ln.offset;
    if (key !== curLineKey) {
      curLineKey = key;
      subInner.innerHTML = '';
      curSpans = [];
      [...ln.text].forEach((ch, k) => {
        if (/\s/.test(ch)) return;
        const sp = document.createElement('span');
        sp.textContent = ch;
        sp.dataset.t = s.chars[ln.offset + k];
        subInner.appendChild(sp);
        curSpans.push(sp);
      });
    }
    const isLast = ln === s.lines[s.lines.length - 1];
    const vis = Math.min(clamp((t - (ln.start - 0.25)) / 0.25), isLast ? 1 - clamp((t - s.end - 0.3) / 0.3) : 1);
    sub.style.opacity = vis;
    for (const sp of curSpans) {
      const k = clamp((t - (+sp.dataset.t)) / 0.18);
      sp.style.setProperty('--k', k.toFixed(3));
      sp.className = k > 0 ? 'on' : '';
    }
  }

  // ---------------- 片头 / 片尾 ----------------
  const titleLayer = document.createElement('div');
  titleLayer.id = 'titlecard';
  stage.appendChild(titleLayer);
  function setupTitle() {
    const meta = [T.edition, T.subject, T.volume].filter(Boolean).join(' · ') + (T.lesson_no ? `  第${T.lesson_no}课` : '');
    titleLayer.innerHTML = `<div class="tc-meta">${meta}</div>
      <div class="tc-title">${[...(T.title || '')].map(c => `<span>${c}</span>`).join('')}</div>
      <div class="tc-author">${T.author || ''}</div>`;
  }
  setupTitle();
  const tcMeta = titleLayer.querySelector('.tc-meta');
  const tcChars = [...titleLayer.querySelectorAll('.tc-title span')];
  const tcAuthor = titleLayer.querySelector('.tc-author');
  let titleWindow = [0, 0], outroWindow = [1e9, 1e9];
  function renderTitle(t) {
    const [a, b] = titleWindow;
    const [c, d] = outroWindow;
    let vis = 0, mode = 0;
    if (t >= a && t <= b) { vis = 1 - prog(t, b - 0.8, b, 'in'); mode = 1; }
    if (t >= c && t <= d + 10) { vis = prog(t, c, c + 1.2, 'out'); mode = 2; }
    titleLayer.style.opacity = vis;
    titleLayer.style.display = vis > 0 ? 'flex' : 'none';
    if (!mode) return;
    const t0 = mode === 1 ? a : c;
    tcMeta.style.opacity = prog(t, t0 + 0.2, t0 + 1.0);
    tcChars.forEach((sp, k) => {
      let ts;
      if (mode === 1 && titleItem) ts = titleItem.chars[k] - 0.15;
      else ts = t0 + 0.3 + k * 0.12;
      const p = prog(t, ts, ts + 0.45, 'out');
      sp.style.opacity = p;
      sp.style.transform = `translateY(${(1 - p) * 30}px) scale(${0.7 + 0.3 * ease.back(p)})`;
      sp.style.filter = `blur(${(1 - p) * 8}px)`;
    });
    const ta = mode === 1 && authorItem ? authorItem.start - 0.2 : t0 + 1.4;
    tcAuthor.style.opacity = prog(t, ta, ta + 0.6);
  }

  // ---------------- 主渲染 ----------------
  const hooks = [];
  function seek(t) {
    for (const s of shots) {
      const a = s.start - s.fadeIn / 2, b = s.end + s.fadeOut / 2;
      if (t < a || t > b) { if (s.root.style.display !== 'none') s.root.style.display = 'none'; continue; }
      s.root.style.display = '';
      const o = Math.min(s.fadeIn ? clamp((t - a) / s.fadeIn) : 1, s.fadeOut ? clamp((b - t) / s.fadeOut) : 1);
      s.root.setAttribute('opacity', o.toFixed(3));
      s.update(t, t - s.start);
    }
    // 全片首尾淡入淡出
    op(fadeBlack, Math.max(1 - prog(t, 0, 0.8, 'out'), prog(t, T.duration - 1.2, T.duration, 'in')));
    for (const h of hooks) h(t);
    renderSubtitle(t);
    renderTitle(t);
  }

  window.K = {
    W, H, PORTRAIT, ASPECT, T, NS, clamp, lerp, ease, prog, pulse, keys, rng, wave,
    S, sents, at, after, speaking, titleItem, authorItem,
    svg, defs, el, g, add, def, uid, tf, op, lg, rg, world, overlay, flash,
    shot, shots, camera, P, seek, hooks,
    setTitleWindow: (a, b) => { titleWindow = [a, b]; },
    setOutroWindow: (a, b) => { outroWindow = [a, b]; },
  };
  window.seek = seek;
})();
