/* 知识点视频固定主持人（原创）：小柚（三年级女孩）+ 墨点儿（小墨滴精灵）。
 * 独立于 core.js，可在任何 SVG 里用：CAST.youyou(parent) / CAST.modian(parent)，返回 { g, set(state) }。
 * 坐标：脚底中心为原点，向上为负。所有状态都由调用方按时间 t 计算后传入（纯函数驱动）。 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const R = (v, n = 2) => +(+v).toFixed(n);
  const el = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const g = (parent, attrs) => el('g', attrs || {}, parent);
  const tf = (e, s) => e.setAttribute('transform', s);
  const show = (e, v) => { e.style.display = v ? '' : 'none'; };
  let uidN = 0;
  const uid = p => 'cast_' + p + (++uidN);
  function defs(parent) {
    let svg = parent; while (svg && svg.tagName !== 'svg') svg = svg.parentNode;
    let d = svg.querySelector('defs'); if (!d) d = el('defs', {}, svg);
    return d;
  }

  // 姿势预设：arm 从下垂 0° 向外抬起为正；el 前臂向身体内侧折为正、向外侧折为负。
  const POSES = {
    idle:    { armL: 8, armR: 8, elL: 12, elR: 12 },
    point:   { armL: 8, armR: 148, elL: 12, elR: 4, thumbR: 0 },
    pointL:  { armL: 148, armR: 8, elL: 4, elR: 12 },
    thumbs:  { armL: 8, armR: 28, elL: 12, elR: -150, thumbR: 1 },
    think:   { armL: 8, armR: 18, elL: 12, elR: 150 },
    shrug:   { armL: 50, armR: 50, elL: -75, elR: -75 },
    cheer:   { armL: 150, armR: 150, elL: 10, elR: 10 },
    wave:    { armL: 8, armR: 135, elL: 12, elR: 30 },
    present: { armL: 62, armR: 62, elL: 40, elR: 40 },
  };

  // =====================================================================
  //  小柚
  // =====================================================================
  function youyou(parent, opt = {}) {
    const C = {
      skin: '#ffd9bd', skinD: '#f2b896', hair: '#3a2416', hairHi: '#5c3a24',
      shirt: '#ffd23f', shirtD: '#f2b705', dress: '#3d6fd8', dressD: '#2b55b0',
      sock: '#ffffff', shoe: '#d63c3c', clip: '#b9d63a', clipD: '#8fae1e', leaf: '#3c9a3e',
      blush: '#ff8f8f', eye: '#2b1d16', mouth: '#a8322e', tongue: '#ff8a8a',
    };
    const d = defs(parent);
    const hairG = uid('hair');
    d.insertAdjacentHTML('beforeend', `
      <linearGradient id="${hairG}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${C.hairHi}"/><stop offset=".5" stop-color="${C.hair}"/></linearGradient>`);

    const root = g(parent);
    const shadow = el('ellipse', { cx: 0, cy: 4, rx: 78, ry: 12, fill: '#000', opacity: 0.18 }, root);
    const body = g(root);
    const legs = g(body);
    legs.innerHTML = [-1, 1].map(s => `
      <rect x="${s * 18 - 10}" y="-108" width="20" height="92" rx="9" fill="${C.skin}"/>
      <rect x="${s * 18 - 11}" y="-44" width="22" height="30" rx="6" fill="${C.sock}"/>
      <path d="M ${s * 18 - s * 14} 0 Q ${s * 18 - s * 16} -24 ${s * 18 + s * 2} -24 Q ${s * 18 + s * 26} -22 ${s * 18 + s * 28} -6 Q ${s * 18 + s * 28} 0 ${s * 18 + s * 20} 0 Z" fill="${C.shoe}"/>
      <ellipse cx="${s * 18 + s * 6}" cy="-16" rx="6" ry="2.5" fill="#fff" opacity=".45"/>`).join('');
    const upper = g(body);              // 上半身绕腰旋转（身体前倾/扭动）
    const armBack = g(upper);
    const torso = g(upper);
    torso.innerHTML = `
      <path d="M -50 -196 L 50 -196 L 82 -100 Q 0 -86 -82 -100 Z" fill="${C.dress}"/>
      <path d="M -79 -108 Q 0 -94 79 -108 L 82 -100 Q 0 -86 -82 -100 Z" fill="${C.dressD}"/>
      <path d="M -30 -150 L -24 -118 M 0 -150 L 0 -112 M 30 -150 L 24 -118" stroke="${C.dressD}" stroke-width="3" opacity=".5"/>
      <rect x="-48" y="-272" width="96" height="90" rx="30" fill="${C.shirt}"/>
      <path d="M -48 -205 Q 0 -196 48 -205 L 48 -190 L -48 -190 Z" fill="${C.shirtD}" opacity=".5"/>
      <rect x="-30" y="-236" width="60" height="46" rx="8" fill="${C.dress}"/>
      <path d="M -30 -232 L -40 -268 L -28 -270 L -18 -234 Z M 30 -232 L 40 -268 L 28 -270 L 18 -234 Z" fill="${C.dress}"/>
      <circle cx="-20" cy="-226" r="4.5" fill="#fff"/><circle cx="20" cy="-226" r="4.5" fill="#fff"/>
      <rect x="-14" y="-218" width="28" height="18" rx="4" fill="${C.dressD}"/>
      <path d="M -26 -272 Q -14 -254 0 -266 Q 14 -254 26 -272 Z" fill="#fff"/>
      <rect x="-12" y="-286" width="24" height="18" rx="6" fill="${C.skinD}"/>`;
    const headPivot = g(upper);
    const head = g(headPivot);
    const HY = -366;
    head.innerHTML = `
      <path d="M -100 ${HY} Q -102 ${HY - 104} 0 ${HY - 106} Q 102 ${HY - 104} 100 ${HY} L 102 ${HY + 66} Q 86 ${HY + 80} 70 ${HY + 66} L -70 ${HY + 66} Q -86 ${HY + 80} -102 ${HY + 66} Z" fill="url(#${hairG})"/>
      <g class="tail">
        <path d="M 92 ${HY - 40} Q 140 ${HY - 70} 150 ${HY - 20} Q 152 ${HY + 20} 128 ${HY + 30} Q 140 ${HY - 10} 100 ${HY - 14} Z" fill="${C.hair}"/>
        <rect x="88" y="${HY - 50}" width="18" height="30" rx="7" fill="${C.leaf}" transform="rotate(-30 97 ${HY - 35})"/>
      </g>
      <ellipse cx="0" cy="${HY + 8}" rx="86" ry="84" fill="${C.skin}"/>
      <ellipse cx="-56" cy="${HY + 44}" rx="16" ry="10" fill="${C.blush}" opacity=".55"/>
      <ellipse cx="56" cy="${HY + 44}" rx="16" ry="10" fill="${C.blush}" opacity=".55"/>
      <path d="M -6 ${HY + 30} Q 0 ${HY + 35} 6 ${HY + 30}" stroke="${C.skinD}" stroke-width="3" fill="none" stroke-linecap="round"/>
      <g class="brows" stroke="${C.hair}" stroke-width="5" stroke-linecap="round" fill="none">
        <path class="bL" d="M -50 ${HY - 26} Q -36 ${HY - 34} -20 ${HY - 28}"/>
        <path class="bR" d="M 20 ${HY - 28} Q 36 ${HY - 34} 50 ${HY - 26}"/>
      </g>
      <g class="eyes">
        <g class="eL"><ellipse cx="-35" cy="${HY + 6}" rx="13" ry="17" fill="${C.eye}"/><circle cx="-30" cy="${HY}" r="5.5" fill="#fff"/><circle cx="-39" cy="${HY + 13}" r="2.5" fill="#fff" opacity=".8"/></g>
        <g class="eR"><ellipse cx="35" cy="${HY + 6}" rx="13" ry="17" fill="${C.eye}"/><circle cx="40" cy="${HY}" r="5.5" fill="#fff"/><circle cx="31" cy="${HY + 13}" r="2.5" fill="#fff" opacity=".8"/></g>
      </g>
      <g class="happyEyes" stroke="${C.eye}" stroke-width="6" stroke-linecap="round" fill="none">
        <path d="M -48 ${HY + 10} Q -35 ${HY - 6} -22 ${HY + 10}"/><path d="M 22 ${HY + 10} Q 35 ${HY - 6} 48 ${HY + 10}"/>
      </g>
      <path class="smile" d="M -16 ${HY + 50} Q 0 ${HY + 64} 16 ${HY + 50}" stroke="${C.mouth}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <g class="mouth"><path d="M -15 0 Q 0 -4 15 0 Q 14 20 0 22 Q -14 20 -15 0 Z" fill="${C.mouth}"/><ellipse cx="0" cy="14" rx="8" ry="5" fill="${C.tongue}"/></g>
      <path d="M -94 ${HY - 6} Q -96 ${HY - 92} 0 ${HY - 96} Q 96 ${HY - 92} 94 ${HY - 6}
               Q 80 ${HY - 46} 56 ${HY - 50} Q 40 ${HY - 30} 22 ${HY - 52} Q 0 ${HY - 34} -18 ${HY - 54} Q -40 ${HY - 32} -58 ${HY - 50} Q -82 ${HY - 44} -94 ${HY - 6} Z" fill="url(#${hairG})"/>
      <path d="M -40 ${HY - 80} Q -10 ${HY - 92} 20 ${HY - 84}" stroke="#7a5236" stroke-width="5" fill="none" stroke-linecap="round" opacity=".6"/>
      <g transform="translate(-62 ${HY - 58}) rotate(-18)">
        <path d="M 4 -18 Q 20 -34 30 -22 Q 18 -14 4 -18 Z" fill="${C.leaf}"/>
        <circle r="20" fill="${C.clip}"/><circle r="20" fill="none" stroke="${C.clipD}" stroke-width="3"/>
        <circle r="12" fill="#f4f7c8"/>
        <path d="M 0 -12 L 0 12 M -12 0 L 12 0 M -8.5 -8.5 L 8.5 8.5 M -8.5 8.5 L 8.5 -8.5" stroke="${C.clip}" stroke-width="2"/>
        <circle cx="-7" cy="-9" r="4" fill="#fff" opacity=".7"/>
      </g>`;
    const eyes = head.querySelector('.eyes');
    const happyEyes = head.querySelector('.happyEyes');
    const mouth = head.querySelector('.mouth');
    const smile = head.querySelector('.smile');
    const bL = head.querySelector('.bL'), bR = head.querySelector('.bR');
    const tail = head.querySelector('.tail');

    const armFront = g(upper);
    const SH = [[-50, -258], [50, -258]];
    function mkArm(side) {
      const [sx, sy] = SH[side < 0 ? 0 : 1];
      const a = g(armFront);
      const fore = g(a);
      a.innerHTML = '';
      // 上臂（短袖）
      a.insertAdjacentHTML('beforeend', `
        <rect x="${sx - 11}" y="${sy - 4}" width="22" height="56" rx="11" fill="${C.skin}"/>
        <path d="M ${sx - 17} ${sy - 10} Q ${sx} ${sy - 22} ${sx + 17} ${sy - 10} L ${sx + 15} ${sy + 28} Q ${sx} ${sy + 34} ${sx - 15} ${sy + 28} Z" fill="${C.shirt}"/>`);
      a.appendChild(fore);
      fore.innerHTML = `
        <rect x="${sx - 10}" y="${sy + 44}" width="20" height="50" rx="10" fill="${C.skin}"/>
        <circle cx="${sx}" cy="${sy + 96}" r="14" fill="${C.skin}"/>
        <rect class="thumb" x="${sx - 6}" y="${sy + 98}" width="12" height="26" rx="6" fill="${C.skin}" stroke="${C.skinD}" stroke-width="2"/>`;
      return { a, fore, sx, sy, thumb: fore.querySelector('.thumb'), side };
    }
    const arms = [mkArm(-1), mkArm(1)];

    const st = Object.assign({ x: 0, y: 0, s: 1, flip: 1, bob: 0, jump: 0, sq: 1, lean: 0, head: 0,
      mouth: 0, blink: 0, look: 0, brow: 0, happy: 0, tail: 0 }, POSES.idle, opt.state || {});
    function set(p = {}) {
      Object.assign(st, p);
      tf(root, `translate(${R(st.x)} ${R(st.y)}) scale(${R(st.s * st.flip, 3)} ${R(st.s, 3)})`);
      tf(shadow, `scale(${R(1 - Math.min(st.jump, 80) / 200, 3)} 1)`);
      tf(body, `translate(0 ${R(-st.jump - st.bob)}) scale(${R(2 - st.sq, 3)} ${R(st.sq, 3)})`);
      tf(upper, `rotate(${R(st.lean)} 0 -150)`);
      tf(headPivot, `rotate(${R(st.head)} 0 -280)`);
      tf(tail, `rotate(${R(st.tail)} 97 ${HY - 35})`);
      arms.forEach((A, i) => {
        const side = i ? 1 : -1;
        const ang = i ? -st.armR : st.armL, elb = i ? st.elR : -st.elL;
        tf(A.a, `rotate(${R(ang)} ${A.sx} ${A.sy})`);
        tf(A.fore, `rotate(${R(elb)} ${A.sx} ${A.sy + 48})`);
        show(A.thumb, i ? !!st.thumbR : false);
      });
      const bl = 1 - st.blink * 0.92;
      tf(eyes, `translate(${R(st.look * 8)} ${R((HY + 6) * (1 - bl))}) scale(1 ${R(bl, 3)})`);
      eyes.setAttribute('opacity', R(1 - st.happy, 3));
      happyEyes.setAttribute('opacity', R(st.happy, 3));
      const m = Math.max(0, Math.min(1, st.mouth));
      tf(mouth, `translate(0 ${HY + 46}) scale(${R(0.7 + 0.3 * m, 3)} ${R(Math.max(m, 0.001), 3)})`);
      smile.setAttribute('opacity', R(Math.max(0, 1 - m * 2), 3));
      // brow: 正=挑眉（惊讶/得意），负=皱眉（为难）
      tf(bL, `translate(0 ${R(-st.brow * 8)}) rotate(${R(st.brow < 0 ? st.brow * 12 : 0)} -35 ${HY - 30})`);
      tf(bR, `translate(0 ${R(-st.brow * 8)}) rotate(${R(st.brow < 0 ? -st.brow * 12 : 0)} 35 ${HY - 30})`);
    }
    set();
    return { g: root, set, st, height: 470 };
  }

  // =====================================================================
  //  墨点儿
  // =====================================================================
  function modian(parent, opt = {}) {
    const C = { ink: '#1b2550', inkD: '#0c1230', inkL: '#4b66c4', tip: '#05070f', blush: '#ff9fbf' };
    const d = defs(parent);
    const bodyG = uid('ink'), tipG = uid('tip');
    d.insertAdjacentHTML('beforeend', `
      <radialGradient id="${bodyG}" cx=".38" cy=".55" r=".75"><stop offset="0" stop-color="${C.inkL}"/><stop offset=".55" stop-color="${C.ink}"/><stop offset="1" stop-color="${C.inkD}"/></radialGradient>
      <linearGradient id="${tipG}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="${C.ink}"/><stop offset="1" stop-color="${C.tip}"/></linearGradient>`);
    const root = g(parent);
    const shadow = el('ellipse', { cx: 0, cy: 6, rx: 70, ry: 11, fill: '#000', opacity: 0.2 }, root);
    const body = g(root);
    const armL = g(body), armR = g(body);
    armL.innerHTML = `<ellipse cx="-104" cy="-74" rx="15" ry="27" fill="${C.ink}"/>`;
    armR.innerHTML = `<ellipse cx="104" cy="-74" rx="15" ry="27" fill="${C.ink}"/>`;
    const blob = g(body);
    blob.innerHTML = `
      <ellipse cx="-36" cy="-2" rx="24" ry="11" fill="${C.inkD}"/><ellipse cx="36" cy="-2" rx="24" ry="11" fill="${C.inkD}"/>
      <path d="M 6 -236 C 40 -196 112 -160 112 -96 C 112 -34 64 -2 0 -2 C -64 -2 -112 -34 -112 -96 C -112 -160 -30 -196 6 -236 Z" fill="url(#${bodyG})"/>
      <g class="tip">
        <path d="M -8 -214 Q -24 -262 -6 -300 Q 4 -258 14 -222 Z" fill="url(#${tipG})"/>
        <path d="M 2 -224 Q 8 -276 34 -298 Q 22 -252 22 -212 Z" fill="url(#${tipG})"/>
        <path d="M -2 -220 Q -4 -270 14 -308 Q 16 -262 12 -216 Z" fill="${C.tip}"/>
        <path d="M 4 -250 Q 8 -276 16 -294" stroke="#6f86d8" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/>
      </g>
      <ellipse cx="-56" cy="-150" rx="22" ry="34" fill="#fff" opacity=".22" transform="rotate(28 -56 -150)"/>
      <circle cx="-40" cy="-186" r="7" fill="#fff" opacity=".55"/>`;
    const face = g(body);
    const FY = -112;
    face.innerHTML = `
      <ellipse cx="-62" cy="${FY + 42}" rx="15" ry="9" fill="${C.blush}" opacity=".55"/>
      <ellipse cx="62" cy="${FY + 42}" rx="15" ry="9" fill="${C.blush}" opacity=".55"/>
      <g class="eyes">
        <g><ellipse cx="-36" cy="${FY}" rx="28" ry="33" fill="#fff"/><g class="pL"><circle cx="-32" cy="${FY + 4}" r="15" fill="#0b1026"/><circle cx="-26" cy="${FY - 3}" r="6" fill="#fff"/></g></g>
        <g><ellipse cx="36" cy="${FY}" rx="28" ry="33" fill="#fff"/><g class="pR"><circle cx="40" cy="${FY + 4}" r="15" fill="#0b1026"/><circle cx="46" cy="${FY - 3}" r="6" fill="#fff"/></g></g>
      </g>
      <g class="xEyes" stroke="#fff" stroke-width="7" stroke-linecap="round" fill="none">
        <path d="M -52 ${FY - 14} L -24 ${FY} L -52 ${FY + 14}"/><path d="M 52 ${FY - 14} L 24 ${FY} L 52 ${FY + 14}"/>
      </g>
      <g class="happyEyes" stroke="#fff" stroke-width="7" stroke-linecap="round" fill="none">
        <path d="M -54 ${FY + 6} Q -36 ${FY - 16} -18 ${FY + 6}"/><path d="M 18 ${FY + 6} Q 36 ${FY - 16} 54 ${FY + 6}"/>
      </g>
      <path class="smile" d="M -16 ${FY + 50} Q 0 ${FY + 64} 16 ${FY + 50}" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path class="wavy" d="M -22 ${FY + 56} q 5.5 -8 11 0 t 11 0 t 11 0 t 11 0" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>
      <g class="mouth"><path d="M -16 0 Q 0 -4 16 0 Q 15 22 0 24 Q -15 22 -16 0 Z" fill="#0a0e20" stroke="#fff" stroke-width="3"/><ellipse cx="0" cy="15" rx="8" ry="5" fill="#ff7aa2"/></g>`;
    const sweat = g(body);
    sweat.innerHTML = `<path d="M 92 -200 Q 106 -176 98 -166 Q 86 -160 82 -172 Q 82 -184 92 -200 Z" fill="#9fd6ff" stroke="#fff" stroke-width="2"/>`;
    const bubbles = g(root);
    const bub = [0, 1, 2, 3].map(() => el('circle', { r: 10, fill: C.ink, stroke: C.inkL, 'stroke-width': 2 }, bubbles));
    const q = $q => face.querySelector($q);
    const eyes = q('.eyes'), xEyes = q('.xEyes'), happyEyes = q('.happyEyes'), smile = q('.smile'), wavy = q('.wavy'), mouth = q('.mouth');
    const pL = q('.pL'), pR = q('.pR');
    const tip = blob.querySelector('.tip');

    const st = Object.assign({ x: 0, y: 0, s: 1, flip: 1, float: 0, sq: 1, tilt: 0, mouth: 0, blink: 0, look: 0,
      mood: 'happy', armL: 0, armR: 0, bubbles: 0, t: 0, tipWave: 0 }, opt.state || {});
    function set(p = {}) {
      Object.assign(st, p);
      tf(root, `translate(${R(st.x)} ${R(st.y)}) scale(${R(st.s * st.flip, 3)} ${R(st.s, 3)})`);
      const fl = st.float;
      tf(shadow, `scale(${R(1 - Math.min(fl, 60) / 150, 3)} 1)`);
      shadow.setAttribute('opacity', R(0.2 - Math.min(fl, 60) / 600, 3));
      tf(body, `translate(0 ${R(-fl)}) rotate(${R(st.tilt)} 0 -2) scale(${R(2 - st.sq, 3)} ${R(st.sq, 3)})`);
      tf(tip, `rotate(${R(st.tipWave)} 4 -220)`);
      tf(armL, `rotate(${R(st.armL)} -98 -96)`);
      tf(armR, `rotate(${R(-st.armR)} 98 -96)`);
      const mood = st.mood;
      const bl = 1 - st.blink * 0.92;
      tf(eyes, `translate(0 ${R(FY * (1 - bl))}) scale(1 ${R(bl, 3)})`);
      tf(pL, `translate(${R(st.look * 8)} 0) scale(${mood === 'surprised' ? 0.6 : 1})`);
      tf(pR, `translate(${R(st.look * 8)} 0) scale(${mood === 'surprised' ? 0.6 : 1})`);
      if (mood === 'surprised') { pL.setAttribute('transform-origin', `-32 ${FY + 4}`); pR.setAttribute('transform-origin', `40 ${FY + 4}`); }
      show(eyes, mood === 'happy' || mood === 'surprised' || mood === 'think');
      show(xEyes, mood === 'oops');
      show(happyEyes, mood === 'proud');
      show(sweat, mood === 'oops' || mood === 'think');
      const m = Math.max(0, Math.min(1, st.mouth));
      const talkMood = mood !== 'oops' || m > 0.05;
      tf(mouth, `translate(0 ${FY + 48}) scale(${R(0.7 + 0.3 * m, 3)} ${R(Math.max(mood === 'surprised' ? Math.max(m, 0.7) : m, 0.001), 3)})`);
      smile.setAttribute('opacity', R(mood === 'oops' ? 0 : Math.max(0, 1 - m * 2), 3));
      wavy.setAttribute('opacity', R(mood === 'oops' ? Math.max(0, 1 - m * 2) : 0, 3));
      show(mouth, talkMood || mood === 'surprised');
      // 冒墨泡（oops 时上升）
      bub.forEach((b, i) => {
        const ph = ((st.t * 0.7 + i * 0.25) % 1);
        const on = st.bubbles > 0;
        b.setAttribute('cx', R(70 + i * 16 + Math.sin(ph * 6 + i) * 8));
        b.setAttribute('cy', R(-240 - fl - ph * 120));
        b.setAttribute('r', R((6 + i * 2) * (0.5 + ph)));
        b.setAttribute('opacity', R(on ? st.bubbles * (1 - ph) : 0, 3));
      });
    }
    set();
    return { g: root, set, st, height: 310 };
  }

  window.CAST = { youyou, modian, POSES };
})();
