/* 知识点视频舞台：读 window.TIMING（build_kp.py 生成），seek(t) 渲染任意时刻（纯函数，可逐帧截图）。 */
(function () {
  const T = window.TIMING;
  const W = 1080, H = 1920;
  const stage = document.getElementById('stage');
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const E = {
    out: k => 1 - Math.pow(1 - k, 3), in: k => k * k * k,
    io: k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
    back: k => { const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); },
  };
  const prog = (t, a, b, e = 'io') => E[e](clamp((t - a) / (b - a)));
  const pulse = (t, a, b, fi = 0.35, fo = 0.35) => Math.min(prog(t, a, a + fi, 'out'), 1 - prog(t, b - fo, b, 'in'));
  const div = (cls, parent, html) => { const d = document.createElement('div'); if (cls) d.className = cls; if (html != null) d.innerHTML = html; (parent || stage).appendChild(d); return d; };
  const css = (e, o) => { for (const k in o) e.style[k] = o[k]; };
  const pop = (t, t0, dur = 0.45) => { const k = clamp((t - t0) / dur); return k <= 0 ? 0 : E.back(k); };
  const NAME = { 柚: '小柚', 墨: '墨点儿' };
  const WHO_COL = { 柚: '#f08c00', 墨: '#4c6ef5' };
  const RCOL = ['#ff7a45', '#20a99a', '#7a5cff'];
  const PUN = /[，。！？；：、…—《》“”（）\s,.!?]/;
  const meta = T.meta;

  // ---------------- 背景层次：知识板 → 角色 → 字幕 ----------------
  const hud = div('abs', stage); hud.id = 'hud';
  hud.innerHTML = `<div class="pill">第${meta.lesson_no}课 · <b>${meta.lesson_title}</b></div><div class="badge">知识点 · 第${meta.ep}集</div>`;
  const boardsLayer = div('abs', stage); css(boardsLayer, { left: 0, top: 0, width: W + 'px', height: H + 'px' });
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.id = 'castsvg'; svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.appendChild(document.createElementNS(NS, 'defs'));
  stage.appendChild(svg);
  const cap = div('abs', stage); cap.id = 'cap';

  // ---------------- 全部台词（按时间） ----------------
  const allSteps = [];
  T.beats.forEach((b, bi) => b.steps.forEach(s => { s.beat = bi; allSteps.push(s); }));
  const lines = allSteps.filter(s => s.chars);

  // ---------------- 角色 ----------------
  const YY = CAST.youyou(svg), MD = CAST.modian(svg);
  const YX = 290, MX = 800, FOOT = 1700;
  const POSE = CAST.POSES;
  const POSE_KEYS = ['armL', 'armR', 'elL', 'elR'];

  function mouthAt(s, t) {
    if (!s || t < s.start || t > s.end) return 0;
    const ch = s.chars, txt = s.say && s.say !== s.text ? null : s.text;
    let i = 0;
    while (i + 1 < ch.length && ch[i + 1] <= t) i++;
    if (t < ch[0]) return 0;
    if (txt && PUN.test(txt[i])) return 0;
    const next = i + 1 < ch.length ? ch[i + 1] : s.end;
    const d = clamp(next - ch[i], 0.1, 0.32);
    const k = clamp((t - ch[i]) / d);
    return 0.2 + 0.8 * Math.sin(Math.PI * k);
  }
  function blinkAt(t, seed) {
    const p = 3.3 + seed * 0.9, ph = ((t + seed * 1.7) % p) / p;
    const w = 0.13 / p;
    return ph < w ? Math.sin(Math.PI * ph / w) : 0;
  }
  /** 某角色在 t 时刻的姿势（步骤里 yy/md 字段设置，台词结束 1.2 秒后回到默认），带 0.35 秒过渡 */
  function stateFor(key, def, t) {
    let cur = def, curT = -10, prev = def;
    for (const s of allSteps) {
      if (s.start > t) break;
      let v = s[key];
      if (!v && key === 'yy' && s.cap === false && s.who === '柚') v = 'point';
      if (!v) continue;
      const end = (s.end || s.start) + 1.2;
      prev = curT > -10 ? cur : def;
      cur = v; curT = s.start;
      if (t > end) { prev = cur; cur = def; curT = end; }
    }
    return { cur, prev, k: prog(t, curT, curT + 0.35, 'out') };
  }
  function speakingStep(t, who) {
    for (const s of lines) if (s.who === who && t >= s.start && t <= s.end) return s;
    return null;
  }
  function anySpeaker(t) {
    for (const s of lines) if (t >= s.start - 0.2 && t <= s.end + 0.2) return s.who;
    return null;
  }

  function renderCast(t) {
    const ent = pop(t, 0.25, 0.6), ent2 = pop(t, 0.55, 0.6);
    const sp = anySpeaker(t);
    // 小柚
    const ys = stateFor('yy', 'idle', t);
    const pa = POSE[ys.prev] || POSE.idle, pb = POSE[ys.cur] || POSE.idle;
    const pose = {};
    POSE_KEYS.forEach(k => { pose[k] = lerp(pa[k], pb[k], ys.k); });
    if (ys.cur === 'wave') pose.elR += Math.sin(t * 9) * 22;
    const ysp = speakingStep(t, '柚');
    const cheer = ys.cur === 'cheer' ? Math.abs(Math.sin((t - 0) * 5)) * 26 * (1 - prog(t, 0, 0)) : 0;
    YY.set(Object.assign(pose, {
      x: YX, y: FOOT, s: 0.92 * ent, thumbR: ys.cur === 'thumbs' && ys.k > 0.5 ? 1 : 0,
      mouth: mouthAt(ysp, t), blink: blinkAt(t, 0), bob: 3 * Math.sin(t * 2.2), jump: cheer,
      happy: (ys.cur === 'thumbs' || ys.cur === 'cheer') ? ys.k : 0,
      brow: ys.cur === 'think' || ys.cur === 'shrug' ? -0.8 * ys.k : 0,
      head: ys.cur === 'think' ? 6 : ys.cur === 'shrug' ? -5 : Math.sin(t * 1.1) * 2,
      look: sp === '墨' ? 0.6 : 0.15, lean: ysp ? Math.sin(t * 3) * 1.5 : 0, tail: Math.sin(t * 2.4) * 6,
    }));
    // 墨点儿
    const ms = stateFor('md', 'happy', t);
    const mood = ms.k > 0.5 ? ms.cur : ms.prev;
    const msp = speakingStep(t, '墨');
    const readHand = msp && msp.cap === false ? 70 : 0;
    MD.set({
      x: MX, y: FOOT, s: 0.86 * ent2, mood, t,
      float: 16 + 10 * Math.sin(t * 1.4) + (msp ? Math.abs(Math.sin(t * 6)) * 6 : 0),
      sq: mood === 'oops' ? 0.86 : 1 + 0.03 * Math.sin(t * 2.8), tilt: mood === 'oops' ? -6 : mood === 'think' ? -8 : Math.sin(t * 1.2) * 3,
      mouth: mouthAt(msp, t), blink: blinkAt(t, 1), look: sp === '柚' ? -0.6 : 0,
      armL: mood === 'proud' ? 50 : 10 + Math.sin(t * 2) * 6, armR: Math.max(readHand, mood === 'proud' ? 50 : msp ? 30 + Math.sin(t * 7) * 15 : 10),
      bubbles: mood === 'oops' ? 1 : 0, tipWave: Math.sin(t * 2.1) * 7,
    });
  }

  // ---------------- 字幕 ----------------
  let capKey = null, capSpans = [];
  const capBox = div('box', cap), capName = div('nm', capBox), capText = div('', capBox);
  function renderCap(t) {
    let s = null;
    for (const x of lines) if (x.cap !== false && t >= x.start - 0.15 && t <= x.end + 0.35) s = x;
    if (!s) { cap.style.opacity = 0; return; }
    if (capKey !== s) {
      capKey = s;
      capName.textContent = NAME[s.who];
      capName.style.background = WHO_COL[s.who];
      capText.innerHTML = '';
      capSpans = [...s.text].map((c, i) => { const sp = document.createElement('span'); sp.textContent = c; capText.appendChild(sp); return sp; });
    }
    cap.style.opacity = Math.min(prog(t, s.start - 0.15, s.start + 0.05, 'out'), 1 - prog(t, s.end + 0.15, s.end + 0.35, 'in'));
    capSpans.forEach((sp, i) => { sp.className = t >= s.chars[i] - 0.02 ? 'on' : ''; });
  }

  // ---------------- 关卡横幅 ----------------
  const banner = div('abs banner', stage);
  function renderBanner(t) {
    let b = null;
    for (const x of T.beats) if (x.title && t >= x.start && t <= x.end + 0.2) b = x;
    if (!b) { banner.style.opacity = 0; return; }
    banner.textContent = b.title;
    const k = pop(t, b.start, 0.55);
    banner.style.opacity = Math.min(clamp(k * 2), 1 - prog(t, b.end - 0.1, b.end + 0.2));
    banner.style.transform = `translateX(-50%) scale(${0.4 + 0.6 * k}) rotate(${(1 - k) * -6}deg)`;
  }

  // ---------------- 知识板 ----------------
  function boardShell(b) {
    const el = div('abs board', boardsLayer);
    const inner = div('inner', el);
    return { el, inner };
  }
  const cueT = (b, name, dflt = 1e9) => (b.cues && name in b.cues) ? b.cues[name] : dflt;

  const BUILD = {};

  BUILD.intro = (b, inner) => {
    const lv = b.levels || [];
    inner.innerHTML = `<div class="ttl"><div class="meta">${meta.volume}</div>
      <div class="name">${[...meta.lesson_title].map(c => `<span>${c}</span>`).join('')}</div>
      <div class="ep">第${meta.ep}集 · ${meta.ep_title}</div>
      <div class="lv">${lv.map((x, i) => `<div><i>${i + 1}</i>${x}</div>`).join('')}</div></div>`;
    const chars = [...inner.querySelectorAll('.name span')], ep = inner.querySelector('.ep'), lvs = [...inner.querySelectorAll('.lv div')];
    const t3 = b.steps.length > 3 ? b.steps[2].start : (b.steps[1] ? b.steps[1].start : b.start + 2);
    return t => {
      chars.forEach((c, i) => { const k = pop(t, b.start + 0.3 + i * 0.09); c.style.transform = `translateY(${(1 - k) * 40}px) scale(${k})`; c.style.opacity = clamp(k * 3); });
      const ke = pop(t, b.start + 1.2); ep.style.transform = `scale(${ke})`;
      lvs.forEach((d, i) => { const k = pop(t, t3 + 0.5 + i * 0.35); d.style.transform = `scale(${k})`; d.style.opacity = clamp(k * 2); });
    };
  };

  BUILD.words = (b, inner) => {
    const pages = b.pages || [[0, b.items.length]];
    const reads = b.steps.filter(s => s.page != null);
    const pStart = pages.map((p, i) => i === 0 ? b.start : (reads.find(s => s.page === p[0]).start - 1.2));
    const grids = pages.map(([a, z]) => {
      const g = div('wgrid', inner);
      css(g, { position: 'absolute', left: '40px', right: '40px', top: '40px' });
      const cards = [];
      for (let k = a; k < z; k++) {
        const [w, py] = b.items[k];
        const c = div('wcard', g, `<div class="py">${py}</div><div class="hz">${[...w].map(ch => `<div class="tz"><span>${ch}</span></div>`).join('')}</div>`);
        cards.push({ c, k, spans: [...c.querySelectorAll('.tz span')] });
      }
      return { g, cards };
    });
    // 墨点儿写错卡
    const oi = b.steps.findIndex(s => s.oops);
    let oops = null;
    if (oi >= 0) {
      const os = b.steps[oi], fs = b.steps[oi + 1];
      const o = os.oops;
      const bad = [...o.wrong].findIndex((c, i) => c !== o.right[i]);
      const el = div('abs oops', inner, `<div class="who">墨点儿写的：</div>
        <div class="wrong">${[...o.wrong].map((c, i) => `<span>${c}${i === bad ? '<div class="x"></div>' : ''}</span>`).join('')}</div>
        <div class="right">${o.right} ✓</div>`);
      oops = { el, os, fs, spans: [...el.querySelectorAll('.wrong span')], x: el.querySelector('.x'), right: el.querySelector('.right') };
    }
    return t => {
      grids.forEach((G, pi) => {
        const a = pStart[pi], z = pi + 1 < pages.length ? pStart[pi + 1] : 1e9;
        const vis = t >= a - 0.01 && t < z + 0.4;
        G.g.style.display = vis ? '' : 'none';
        if (!vis) return;
        G.g.style.opacity = Math.min(prog(t, a, a + 0.4), 1 - prog(t, z, z + 0.4));
        G.g.style.transform = `translateX(${(1 - prog(t, a, a + 0.5, 'out')) * 120 - prog(t, z, z + 0.4, 'in') * 120}px)`;
        G.cards.forEach(({ c, k, spans }, j) => {
          const ct = cueT(b, 'c' + k);
          const kin = pop(t, a + 0.15 + j * 0.05, 0.4);
          c.style.transform = `scale(${kin})`;
          const kh = pop(t, ct + 0.35, 0.4);
          spans.forEach(sp => { sp.style.transform = `scale(${kh})`; sp.style.opacity = clamp(kh * 3); });
          const next = cueT(b, 'c' + (k + 1), ct + 1.6);
          c.classList.toggle('cur', t >= ct - 0.1 && t < Math.min(next - 0.1, ct + 2));
        });
      });
      if (oops) {
        const a = oops.os.start, z = oops.fs.end + 0.5;
        const v = t >= a - 0.1 && t <= z + 0.4;
        oops.el.style.display = v ? 'flex' : 'none';
        if (v) {
          const k = pop(t, a - 0.1, 0.45);
          oops.el.style.opacity = Math.min(clamp(k * 2), 1 - prog(t, z, z + 0.35));
          oops.el.style.transform = `scale(${k}) rotate(${(1 - k) * 8}deg)`;
          oops.spans.forEach((sp, i) => { const w = prog(t, a + 0.3 + i * 0.5, a + 0.75 + i * 0.5, 'out'); sp.style.clipPath = `inset(0 ${(1 - w) * 100}% 0 0)`; });
          const kx = prog(t, oops.fs.start + 0.2, oops.fs.start + 0.5, 'out');
          oops.x.style.opacity = kx; oops.x.style.transform = `scale(${0.5 + 0.5 * kx})`;
          const kr = pop(t, oops.fs.start + 1.0, 0.45);
          oops.right.style.opacity = clamp(kr * 2); oops.right.style.transform = `scale(${kr})`;
        }
        grids.forEach(G => { if (v) G.g.style.opacity = Math.min(+G.g.style.opacity, 0.25 + 0.75 * (1 - pulse(t, a - 0.1, z + 0.4))); });
      }
    };
  };

  BUILD.chars = (b, inner) => {
    const n = b.items.length;
    const top = div('', inner); css(top, { position: 'absolute', left: 0, right: 0, top: '40px', height: '400px', display: 'flex', justifyContent: 'center' });
    const tz = div('bigtz', top, '<span></span>'); const big = tz.querySelector('span');
    const words = div('', inner); css(words, { position: 'absolute', left: 0, right: 0, top: '470px', textAlign: 'center' });
    const strip = div('strip', inner); css(strip, { position: 'absolute', left: '50px', right: '50px', bottom: '40px' });
    const cells = b.items.map(it => { const s = document.createElement('span'); s.textContent = it[0]; strip.appendChild(s); return s; });
    let lastK = -2;
    return t => {
      let k = -1;
      for (let i = 0; i < n; i++) if (t >= cueT(b, 'c' + i) - 0.12) k = i;
      if (k !== lastK) {
        lastK = k;
        if (k >= 0) {
          big.textContent = b.items[k][0];
          words.innerHTML = b.items[k][1].split('、').map(w => `<span class="chip">${w}</span>`).join('');
        } else { big.textContent = ''; words.innerHTML = ''; }
      }
      if (k >= 0) {
        const ct = cueT(b, 'c' + k);
        const kb = pop(t, ct - 0.12, 0.4);
        big.style.transform = `scale(${kb})`;
        [...words.children].forEach((c, j) => { const kw = pop(t, ct + 0.45 + j * 0.45, 0.4); c.style.transform = `scale(${kw})`; c.style.opacity = clamp(kw * 2); });
      }
      tz.style.transform = `scale(${pop(t, b.start + 0.2, 0.5)})`;
      cells.forEach((c, i) => { c.className = i < k ? 'done' : i === k ? 'cur' : ''; });
    };
  };

  BUILD.pairs = (b, inner) => {
    const box = div('', inner); css(box, { position: 'absolute', left: '30px', right: '30px', top: '30px' });
    const rows = b.items.map((it, i) => {
      const r = div('prow', box, `
        <div class="pside l"><span class="pw">${it.a[1]}</span><div class="pch" style="background:#ff8a3d">${it.a[0]}<div class="rad" style="background:#ff8a3d">${it.ra}</div></div></div>
        <div class="vs">vs</div>
        <div class="pside r"><div class="pch" style="background:#20a99a">${it.b[0]}<div class="rad" style="background:#20a99a">${it.rb}</div></div><span class="pw">${it.b[1]}</span></div>`);
      return { r, rads: [...r.querySelectorAll('.rad')], i };
    });
    return t => {
      rows.forEach(({ r, rads, i }) => {
        const ct = cueT(b, 'c' + i), rt = cueT(b, 'r' + i), nt = cueT(b, 'c' + (i + 1), b.end);
        const k = pop(t, ct - 0.25, 0.45);
        r.style.opacity = clamp(k * 2); r.style.transform = `translateX(${(1 - k) * 80}px)`;
        r.classList.toggle('cur', t >= ct - 0.25 && t < nt - 0.25);
        const kr = pop(t, rt - 0.1, 0.4);
        rads.forEach(d => { d.style.opacity = clamp(kr * 2); d.style.transform = `translateX(-50%) scale(${kr * (1 + 0.15 * Math.sin(Math.max(0, t - rt) * 8) * Math.exp(-Math.max(0, t - rt) * 2))})`; });
      });
    };
  };

  BUILD.polyphone = (b, inner) => {
    const views = b.items.map((it, ii) => {
      const v = div('', inner); css(v, { position: 'absolute', inset: 0 });
      const c = div('pchar', v, it.char); css(c, { position: 'absolute', left: '366px', top: '70px' });
      const n = it.readings.length;
      const pos = n === 3 ? [[40, 70], [682, 70], [361, 360]] : [[40, 120], [682, 120]];
      const bubs = it.readings.map((r, k) => {
        const d = div('rbub', v, `<div class="p">${r.py}</div><div class="w">${r.word}</div>`);
        css(d, { left: pos[k][0] + 'px', top: pos[k][1] + 'px', background: RCOL[k] });
        return d;
      });
      const plain = [...it.plain];
      const markAt = {}; it.marks.forEach(([i, py], mi) => { markAt[i] = { py, mi, col: RCOL[Math.max(0, it.readings.findIndex(r => r.py === py))] }; });
      const sent = div('sent', v, plain.map((ch, i) => markAt[i] ? `<ruby style="color:${markAt[i].col}">${ch}<rt data-m="${markAt[i].mi}">${markAt[i].py}</rt></ruby>` : ch).join(''));
      if (n === 2) sent.style.bottom = '160px';
      const rts = [...sent.querySelectorAll('rt')];
      const steps = b.steps.filter(s => s.item === ii);
      const sstep = steps.find(s => s.text === it.plain);
      return { v, c, bubs, sent, rts, start: steps[0].start, end: steps[steps.length - 1].end, sstep, ii };
    });
    return t => {
      views.forEach((V, i) => {
        const a = i === 0 ? b.start : V.start - 0.4, z = i + 1 < views.length ? views[i + 1].start - 0.4 : 1e9;
        const vis = t >= a && t < z + 0.35;
        V.v.style.display = vis ? '' : 'none';
        if (!vis) return;
        V.v.style.opacity = Math.min(prog(t, a, a + 0.35), 1 - prog(t, z, z + 0.35));
        // 每个 item 的提示词在同一 beat 里重名（c0…），按 item 用各自台词的时刻
        const own = {};
        b.steps.filter(s => s.item === V.ii && s._cues).forEach(s => Object.assign(own, s._cues));
        const kc = pop(t, a + 0.1, 0.5);
        V.c.style.transform = `scale(${kc}) rotate(${Math.sin(t * 2) * 3}deg)`;
        V.bubs.forEach((d, k) => { const kk = pop(t, (own['c' + k] ?? 1e9) - 0.1, 0.45); d.style.transform = `scale(${kk})`; d.style.opacity = clamp(kk * 2); });
        const ks = V.sstep ? prog(t, V.sstep.start - 0.5, V.sstep.start, 'out') : 0;
        V.sent.style.opacity = ks; V.sent.style.transform = `translateY(${(1 - ks) * 60}px)`;
        V.rts.forEach(rt => { const mt = own['m' + rt.dataset.m] ?? 1e9; const kk = pop(t, mt - 0.05, 0.35); rt.style.opacity = clamp(kk * 2); rt.parentNode.style.background = t >= mt - 0.05 && t < mt + 1.2 ? '#fff3bf' : ''; });
      });
    };
  };

  BUILD.quiz = (b, inner) => {
    const cards = b.items.map((it, i) => {
      const c = div('qcard', inner, `<div class="qno">第${i + 1}题</div><div class="qq">${it.q}</div><div class="qshow">${it.show}</div>
        <div class="ring"><svg width="200" height="200"><circle cx="100" cy="100" r="86" stroke="#ffe3cc" stroke-width="16" fill="none"/>
        <circle class="arc" cx="100" cy="100" r="86" stroke="#ff922b" stroke-width="16" fill="none" stroke-linecap="round" transform="rotate(-90 100 100)" stroke-dasharray="540.4"/></svg><span></span></div>
        <div class="qans">${it.a} ✓</div>`);
      const wait = b.steps.find(s => s.countdown === i);
      return { c, i, wait, arc: c.querySelector('.arc'), num: c.querySelector('.ring span'), ring: c.querySelector('.ring'), ans: c.querySelector('.qans') };
    });
    return t => {
      cards.forEach(Q => {
        const a = Q.i === 0 ? b.start + 0.3 : cueT(b, 'q' + Q.i) - 0.4, z = Q.i + 1 < cards.length ? cueT(b, 'q' + (Q.i + 1)) - 0.4 : 1e9;
        const vis = t >= a && t < z + 0.3;
        Q.c.style.display = vis ? 'flex' : 'none';
        if (!vis) return;
        const k = pop(t, a, 0.45);
        Q.c.style.opacity = Math.min(clamp(k * 2), 1 - prog(t, z, z + 0.3));
        Q.c.style.transform = `scale(${0.6 + 0.4 * k})`;
        const w = Q.wait;
        const kr = w ? clamp((t - w.start) / (w.end - w.start)) : 0;
        Q.ring.style.opacity = w && t >= w.start - 0.2 && t < w.end + 0.2 ? 1 : 0;
        Q.arc.setAttribute('stroke-dashoffset', (540.4 * kr).toFixed(1));
        Q.num.textContent = w ? Math.max(1, Math.ceil(w.end - t)) : '';
        const ka = pop(t, cueT(b, 'a' + Q.i) - 0.05, 0.5);
        Q.ans.style.opacity = clamp(ka * 2); Q.ans.style.transform = `scale(${ka})`;
        Q.ans.style.display = ka > 0 ? '' : 'none';
        Q.ring.style.display = ka > 0 ? 'none' : '';
      });
    };
  };

  BUILD.outro = (b, inner) => {
    inner.innerHTML = `<div class="ttl"><div class="name" style="margin-top:120px">${[...'闯关成功！'].map(c => `<span>${c}</span>`).join('')}</div>
      <svg width="600" height="200" viewBox="0 0 600 200" style="margin-top:40px">${[0, 1, 2].map(i => `<path class="star" transform="translate(${150 + i * 150} ${i === 1 ? 90 : 110})" d="${starPath(i === 1 ? 80 : 62)}" fill="#ffd23f" stroke="#f59f00" stroke-width="6" stroke-linejoin="round"/>`).join('')}</svg>
      <div class="ep" style="margin-top:60px">${b.next || '下一课见！'}</div></div>`;
    const chars = [...inner.querySelectorAll('.name span')], stars = [...inner.querySelectorAll('.star')], ep = inner.querySelector('.ep');
    const base = stars.map(s => s.getAttribute('transform'));
    return t => {
      chars.forEach((c, i) => { const k = pop(t, b.start + 0.2 + i * 0.08); c.style.transform = `scale(${k})`; c.style.opacity = clamp(k * 3); });
      stars.forEach((s, i) => { const k = pop(t, b.start + 0.8 + i * 0.25, 0.5); s.setAttribute('transform', `${base[i]} scale(${k.toFixed(3)}) rotate(${((1 - k) * 90).toFixed(1)})`); });
      const ke = pop(t, b.start + 1.8); ep.style.transform = `scale(${ke})`;
    };
  };
  /** 台词里某个词开始朗读的时刻（找不到返回 null） */
  function wordTime(s, w, from = 0) {
    const i = s.text.indexOf(w, from);
    return i < 0 ? null : s.chars[i];
  }
  const ICON_NEAR = `<svg width="110" height="60" viewBox="0 0 110 60"><circle cx="38" cy="30" r="22" fill="none" stroke="#2f9e44" stroke-width="9"/><circle cx="72" cy="30" r="22" fill="none" stroke="#2f9e44" stroke-width="9"/></svg>`;
  const ICON_ANTI = `<svg width="110" height="60" viewBox="0 0 110 60"><path d="M10 20 H90 M78 8 L92 20 L78 32 M100 42 H20 M32 30 L18 42 L32 54" stroke="#e03131" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

  BUILD.synant = (b, inner) => {
    const groups = [['近', '近义词 · 手拉手', '#2f9e44', ICON_NEAR], ['反', '反义词 · 背对背', '#e03131', ICON_ANTI]];
    const reads = b.steps.filter(s => s.page != null);
    const pages = groups.map(([kind, title, col, icon]) => {
      const idx = b.items.map((it, k) => it[2] === kind ? k : -1).filter(k => k >= 0);
      const p = div('', inner); css(p, { position: 'absolute', left: '30px', right: '30px', top: '30px' });
      div('shead', p, `<span style="background:${col}">${title}</span>`);
      const rows = idx.map(k => ({ k, r: div('srow', p, `<span class="w l">${b.items[k][0]}</span>${icon}<span class="w">${b.items[k][1]}</span>`) }));
      const first = reads.find(s => s.page === idx[0]);
      return { p, rows, idx };
    });
    const p2 = b.steps.find(s => s.md === 'proud' && s.who === '墨' && s.page == null);
    const split = p2 ? p2.start - 0.3 : 1e9;
    return t => {
      pages.forEach((P, i) => {
        const a = i === 0 ? b.start : split, z = i === 0 ? split : 1e9;
        const vis = t >= a && t < z + 0.4;
        P.p.style.display = vis ? '' : 'none';
        if (!vis) return;
        P.p.style.opacity = Math.min(prog(t, a, a + 0.4), 1 - prog(t, z, z + 0.4));
        P.rows.forEach(({ k, r }, j) => {
          const ct = cueT(b, 'c' + k), nt = cueT(b, 'c' + (k + 1), ct + 2);
          const kk = pop(t, ct - 0.2, 0.45);
          r.style.opacity = clamp(kk * 2); r.style.transform = `scale(${0.5 + 0.5 * kk})`;
          r.classList.toggle('cur', t >= ct - 0.2 && t < Math.min(nt - 0.2, ct + 2.2));
          const svgI = r.querySelector('svg');
          const kd = prog(t, ct + 0.3, ct + 0.8, 'out');
          svgI.style.transform = i === 0 ? `scaleX(${0.6 + 0.4 * kd})` : `scaleX(${1 + 0.2 * Math.sin(kd * Math.PI)})`;
        });
      });
    };
  };

  BUILD.bank = (b, inner) => {
    const COLS = ['#3b82f6', '#f08c00', '#20a99a', '#7048e8'];
    const box = div('', inner); css(box, { position: 'absolute', left: '34px', right: '34px', top: '34px' });
    const cards = b.items.map((it, k) => {
      const c = div('bcard', box, `<div class="bt" style="background:${COLS[k]}">${it.title}</div><div class="bw">${it.words.map(w => `<span>${w}</span>`).join('')}</div>`);
      const step = b.steps.find(s => s.cue_times && ('g' + k) in s.cue_times);
      let from = 0;
      const wt = it.words.map(w => { const x = step ? wordTime(step, w, from) : null; if (step && x != null) from = step.text.indexOf(w, from) + w.length; return x ?? 1e9; });
      return { c, k, step, wt, spans: [...c.querySelectorAll('.bw span')] };
    });
    return t => {
      cards.forEach(C => {
        const g = cueT(b, 'g' + C.k);
        const kk = pop(t, g - 0.3, 0.45);
        C.c.style.opacity = clamp(kk * 2); C.c.style.transform = `translateX(${(1 - kk) * 100}px)`;
        C.c.classList.toggle('cur', !!C.step && t >= C.step.start - 0.3 && t < C.step.end + 0.3);
        C.spans.forEach((sp, i) => { const kw = pop(t, C.wt[i] - 0.05, 0.35); sp.style.transform = `scale(${0.3 + 0.7 * kw})`; sp.style.opacity = clamp(kw * 2); sp.style.background = t >= C.wt[i] - 0.05 && t < C.wt[i] + 0.8 ? '#ffd23f' : ''; });
      });
    };
  };

  BUILD.match = (b, inner) => {
    const box = div('', inner); css(box, { position: 'absolute', left: '30px', right: '30px', top: '50px' });
    const rows = b.items.map((it, k) => {
      const r = div('mrow', box, `（<span class="blank"><span>${it[0]}</span></span>）的${it[1]}`);
      return { r, k, fill: r.querySelector('.blank span') };
    });
    return t => {
      rows.forEach(({ r, k, fill }) => {
        const ct = cueT(b, 'c' + k), nt = cueT(b, 'c' + (k + 1), ct + 2);
        const kin = pop(t, b.start + 0.4 + k * 0.08, 0.4);
        r.style.opacity = clamp(kin * 2);
        const kf = pop(t, ct - 0.05, 0.4);
        fill.style.display = 'inline-block'; fill.style.transform = `scale(${kf})`; fill.style.opacity = clamp(kf * 2);
        r.classList.toggle('cur', t >= ct - 0.1 && t < Math.min(nt - 0.1, ct + 2.2));
      });
    };
  };

  BUILD.define = (b, inner) => {
    const card = div('', inner); css(card, { position: 'absolute', inset: 0 });
    const word = div('dword', card), mean = div('dmean', card), sent = div('dsent', card);
    const dots = div('dots', inner, b.items.map(() => '<i></i>').join(''));
    const di = [...dots.children];
    let last = -2;
    return t => {
      let k = -1;
      for (let i = 0; i < b.items.length; i++) if (t >= cueT(b, 'c' + i) - 0.35) k = i;
      if (k !== last) {
        last = k;
        const it = b.items[Math.max(k, 0)];
        word.textContent = it[0]; mean.textContent = it[1];
        sent.innerHTML = it[2] && it[2] !== '—' ? '例：' + it[2] : '';
        sent.style.display = sent.innerHTML ? '' : 'none';
      }
      const ct = cueT(b, 'c' + Math.max(k, 0));
      const kw = k < 0 ? 0 : pop(t, ct - 0.35, 0.45);
      word.style.transform = `scale(${kw})`; word.style.opacity = clamp(kw * 2);
      const s = b.steps.find(x => x.cue_times && ('c' + k) in x.cue_times);
      const mt = s ? wordTime(s, b.items[k][1].slice(0, 2)) ?? ct + 0.6 : ct + 0.6;
      const km = k < 0 ? 0 : prog(t, mt - 0.1, mt + 0.3, 'out');
      mean.style.opacity = km; mean.style.transform = `translateY(${(1 - km) * 30}px)`;
      const ks = k < 0 ? 0 : prog(t, mt + 0.8, mt + 1.2, 'out');
      sent.style.opacity = ks;
      di.forEach((d, i) => d.className = i <= k ? 'on' : '');
    };
  };

  BUILD.parallel = (b, inner) => {
    const views = b.items.map((it, ii) => {
      const v = div('', inner); css(v, { position: 'absolute', left: '44px', right: '44px', top: '44px' });
      div('plabel', v, it.label);
      const parts = it.text.split('有的');
      const tx = div('ptext', v, parts.map((p, i) => (i ? `<b>有的</b>` : '') + p).join(''));
      const steps = b.steps.filter(s => s.item === ii);
      return { v, ii, bs: [...tx.querySelectorAll('b')], start: steps[0].start };
    });
    return t => {
      views.forEach((V, i) => {
        const a = i === 0 ? b.start : V.start - 0.2, z = i + 1 < views.length ? views[i + 1].start - 0.2 : 1e9;
        const vis = t >= a && t < z + 0.35;
        V.v.style.display = vis ? '' : 'none';
        if (!vis) return;
        V.v.style.opacity = Math.min(prog(t, a, a + 0.4), 1 - prog(t, z, z + 0.35));
        V.bs.forEach((x, j) => {
          const ht = i === 0 ? cueT(b, 'h' + j) : a + 0.6 + j * 0.5;
          x.className = t >= ht - 0.05 ? 'on' : '';
          const kk = pop(t, ht - 0.05, 0.35);
          x.style.display = 'inline-block'; x.style.transform = `scale(${t >= ht - 0.05 ? 0.85 + 0.15 * kk : 1})`;
        });
      });
    };
  };

  BUILD.mindmap = (b, inner) => {
    const box = div('', inner); css(box, { position: 'absolute', left: '34px', right: '34px', top: '30px' });
    let th = b.theme || '';
    ['风景优美', '物产丰富', '喜爱之情'].forEach((w, i) => { th = th.replace(w, `<b data-k="${i}">${w}</b>`); });
    const theme = div('theme', box, th);
    const N = b.items;
    const tree = div('tree', box, `
      <div><span class="nd root" data-n="0">${N[0]}</span></div>
      <div><span class="ln">├─</span><span class="nd" data-n="1">${N[1]}</span></div>
      <div><span class="ln">├─</span><span class="nd" data-n="2">分述</span></div>
      <div><span class="ln">│ ├─</span><span class="nd" data-n="2">${N[2]}</span></div>
      <div><span class="ln">│ ├─</span><span class="nd" data-n="3">${N[3]}</span></div>
      <div><span class="ln">│ └─</span><span class="nd" data-n="4">${N[4]}</span></div>
      <div><span class="ln">└─</span><span class="nd" data-n="5">${N[5]}</span></div>
      <div><span class="ln">⇒</span><span class="nd fin" data-n="6">${N[6]}</span></div>`);
    [...tree.querySelectorAll('.ln')].forEach(l => { if (l.textContent.startsWith('│')) l.style.width = '130px'; });
    const rows = [...tree.children].map(r => ({ r, n: +r.querySelector('.nd').dataset.n }));
    const hs = [...theme.querySelectorAll('b')];
    const s2 = b.steps[1];
    return t => {
      hs.forEach(h => { h.className = t >= cueT(b, 'k' + h.dataset.k) - 0.05 ? 'on' : ''; });
      const kth = prog(t, b.start + 0.2, b.start + 0.7, 'out');
      theme.style.opacity = kth;
      rows.forEach(({ r, n }) => {
        const nt = n === 0 ? (s2 ? s2.start - 0.4 : 1e9) : cueT(b, 'n' + n) - 0.1;
        const kk = pop(t, nt, 0.4);
        r.style.opacity = clamp(kk * 2); r.style.transform = `translateX(${(1 - kk) * 60}px)`;
      });
    };
  };

  function starPath(r) {
    let d = '';
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; d += (i ? 'L' : 'M') + (Math.cos(a) * rr).toFixed(1) + ' ' + (Math.sin(a) * rr).toFixed(1); }
    return d + 'Z';
  }

  // 多音字：每条台词各自的提示词时刻（同名 c0 在不同 item 里会重复，build_kp 写进 beat.cues 时会被覆盖）
  T.beats.forEach(b => b.steps.forEach(s => { if (s.cue_times) s._cues = s.cue_times; }));

  const boards = T.beats.map(b => {
    const sh = boardShell(b);
    const up = (BUILD[b.type] || (() => () => { }))(b, sh.inner);
    return { b, el: sh.el, up };
  });
  function renderBoards(t) {
    boards.forEach(({ b, el, up }, i) => {
      const a = b.start, z = b.end;
      const vis = t >= a - 0.05 && t <= z + 0.4;
      el.style.display = vis ? '' : 'none';
      if (!vis) return;
      const kin = prog(t, a, a + 0.5, 'out'), kout = prog(t, z, z + 0.4, 'in');
      el.style.opacity = Math.min(kin, 1 - kout);
      el.style.transform = `translateY(${(1 - kin) * 80}px) scale(${1 - kout * 0.06})`;
      up(t);
    });
  }

  function seek(t) {
    renderBoards(t);
    renderBanner(t);
    renderCast(t);
    renderCap(t);
    const fade = Math.min(prog(t, 0, 0.5), 1 - prog(t, T.duration - 0.8, T.duration));
    stage.style.opacity = fade.toFixed(3);
  }
  window.seek = seek;
  document.fonts.ready.then(() => { seek(0); window.SCENE_READY = true; window.READY = true; });
})();
