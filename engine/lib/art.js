/* 通用美术库：Q 版小学生（多民族服饰）、老师、动物、植物、天空山水、学校、国旗等。
 * 每个工厂函数返回 { g, set(...)/update(...) }，在 seek(t) 里驱动。坐标：角色脚底中心为原点。 */
(function () {
  const { el, g, add, lg, rg, uid, tf, op, clamp, lerp, wave, rng, def } = K;
  const A = {};
  const R = (v, n = 2) => +v.toFixed(n);

  // =====================================================================
  //  小学生 / 老师
  // =====================================================================
  const SKINS = ['#f6c9a0', '#efbd93', '#e8b48a', '#f3c49c', '#ebb98e'];
  A.SKINS = SKINS;

  /**
   * opt: { outfit: 'han'|'dai'|'jingpo'|'achang'|'deang'|'teacher'|'plain', skin, scale,
   *        adult, colors:{...}, book }
   */
  A.kid = function (parent, opt = {}) {
    const adult = !!opt.adult;
    const skin = opt.skin || SKINS[0];
    const skinD = shade(skin, -0.12);
    const LEG = adult ? 120 : 78, TS = adult ? 128 : 100, HR = adult ? 50 : 64;
    const hipY = -(LEG + 14), shY = hipY - TS + 10, headY = shY - HR + 6;
    const o = outfitSpec(opt.outfit || 'plain', opt.colors || {});
    const root = g(parent);
    const body = g(root);           // 整体（跳跃/位移）
    const legsG = g(body);
    const upper = g(body);          // 上半身（鞠躬/前倾），绕髋旋转
    const armBackG = g(upper);
    const torsoG = g(upper);
    const headG = g(upper);
    const armFrontG = g(upper);
    const extra = g(upper);

    // ---- 腿 ----
    const legs = [-1, 1].map(side => {
      const lgp = g(legsG);
      const x = side * 17;
      const legCol = o.legColor || skin;
      lgp.innerHTML = `
        <rect x="${x - 11}" y="${hipY}" width="22" height="${LEG}" rx="10" fill="${legCol}"/>
        ${o.shorts ? `<rect x="${x - 13}" y="${hipY}" width="26" height="${LEG * 0.42}" rx="8" fill="${o.shorts}"/>` : ''}
        ${o.sock ? `<rect x="${x - 11}" y="${-34}" width="22" height="20" rx="4" fill="${o.sock}"/>` : ''}
        <ellipse cx="${x + side * 4}" cy="-9" rx="18" ry="10.5" fill="${o.shoe || '#5a3a2a'}"/>
        <ellipse cx="${x + side * 4 - 4}" cy="-13" rx="7" ry="3" fill="#fff" opacity=".35"/>`;
      return { g: lgp, x };
    });

    // ---- 躯干 ----
    const tw = adult ? 34 : 38, bw = adult ? 40 : 46;
    torsoG.innerHTML = o.torso({ hipY, shY, tw, bw, skin, adult, LEG });

    // ---- 手臂 ----
    const AL = adult ? 108 : 80;
    const mkArm = (side, parentG) => {
      const ag = g(parentG);
      const sx = side * (tw - 4), sy = shY + 12;
      const sl = o.sleeve === 'long' ? AL * 0.85 : o.sleeve === 'mid' ? AL * 0.55 : AL * 0.32;
      ag.innerHTML = `
        <rect x="${sx - 10}" y="${sy - 6}" width="20" height="${AL}" rx="10" fill="${skin}"/>
        <rect x="${sx - 12}" y="${sy - 10}" width="24" height="${sl + 6}" rx="11" fill="${o.sleeveColor || o.top}"/>
        ${o.cuff ? `<rect x="${sx - 12}" y="${sy + sl - 6}" width="24" height="7" rx="3" fill="${o.cuff}"/>` : ''}
        <circle cx="${sx}" cy="${sy + AL - 4}" r="12.5" fill="${skin}"/>`;
      return { g: ag, sx, sy, side };
    };
    const arms = [mkArm(-1, armFrontG), mkArm(1, armFrontG)];

    // ---- 头 ----
    const eyeY = headY + 4, eyeDX = adult ? 17 : 22;
    headG.innerHTML = `
      <g class="hb">${o.hairBack ? o.hairBack({ headY, HR, adult }) : ''}</g>
      <circle cx="${-HR + 2}" cy="${headY + 6}" r="${HR * 0.2}" fill="${skin}"/>
      <circle cx="${HR - 2}" cy="${headY + 6}" r="${HR * 0.2}" fill="${skin}"/>
      <ellipse cx="0" cy="${headY}" rx="${HR}" ry="${HR * 0.96}" fill="${skin}"/>
      <ellipse cx="0" cy="${headY + HR * 0.55}" rx="${HR * 0.7}" ry="${HR * 0.3}" fill="${skinD}" opacity=".12"/>
      <ellipse cx="${-eyeDX - 14}" cy="${eyeY + 20}" rx="11" ry="7" fill="#ff8a80" opacity=".45"/>
      <ellipse cx="${eyeDX + 14}" cy="${eyeY + 20}" rx="11" ry="7" fill="#ff8a80" opacity=".45"/>
      <g class="brows" stroke="${o.hair || '#2a1a12'}" stroke-width="3.5" stroke-linecap="round" fill="none">
        <path d="M ${-eyeDX - 8} ${eyeY - 18} q 8 -5 16 0"/><path d="M ${eyeDX - 8} ${eyeY - 18} q 8 -5 16 0"/>
      </g>
      <g class="eyes">
        <g class="eyeL"><ellipse cx="${-eyeDX}" cy="${eyeY}" rx="${adult ? 6 : 8}" ry="${adult ? 7.5 : 10}" fill="#2a1a14"/><circle class="hl" cx="${-eyeDX + 2.5}" cy="${eyeY - 3.5}" r="3" fill="#fff"/></g>
        <g class="eyeR"><ellipse cx="${eyeDX}" cy="${eyeY}" rx="${adult ? 6 : 8}" ry="${adult ? 7.5 : 10}" fill="#2a1a14"/><circle class="hl" cx="${eyeDX + 2.5}" cy="${eyeY - 3.5}" r="3" fill="#fff"/></g>
      </g>
      <path class="smile" d="M -10 ${headY + 26} Q 0 ${headY + 35} 10 ${headY + 26}" stroke="#8a3a2a" stroke-width="3.5" fill="none" stroke-linecap="round"/>
      <g class="mouth" transform="translate(0 ${headY + 29})"><ellipse cx="0" cy="0" rx="9" ry="9" fill="#9a2f2a"/><ellipse cx="0" cy="4" rx="5.5" ry="4" fill="#ff8f8f"/></g>
      <g class="hf">${o.hairFront ? o.hairFront({ headY, HR, adult }) : ''}</g>
      <g class="hw">${o.headwear ? o.headwear({ headY, HR }) : ''}</g>`;
    const eyes = headG.querySelector('.eyes');
    const mouth = headG.querySelector('.mouth');
    const smile = headG.querySelector('.smile');
    const brows = headG.querySelector('.brows');

    if (o.extra) extra.innerHTML = o.extra({ hipY, shY, tw, bw });
    let bookG = null;
    if (opt.book) {
      bookG = g(upper);
      bookG.innerHTML = `<g transform="translate(0 ${shY + 62})">
        <path d="M -46 -30 L 0 -22 L 46 -30 L 46 14 L 0 22 L -46 14 Z" fill="${opt.book}"/>
        <path d="M -42 -26 L -2 -19 L -2 17 L -42 10 Z" fill="#fffaf0"/><path d="M 42 -26 L 2 -19 L 2 17 L 42 10 Z" fill="#fff6e6"/>
        <g stroke="#c9b9a0" stroke-width="2"><path d="M -36 -14 L -8 -10 M -36 -4 L -8 0 M -36 6 L -8 10 M 8 -10 L 36 -14 M 8 0 L 36 -4 M 8 10 L 36 6"/></g></g>`;
    }

    const st = { x: 0, y: 0, s: opt.scale || 1, flip: 1, walk: null, armL: 12, armR: 12, elbowL: 0, head: 0, lean: 0, mouth: 0, blink: 0, look: 0, jump: 0, sq: 1, bob: 0 };
    function set(p) {
      Object.assign(st, p);
      const s = st.s;
      let legA = 0, armSwing = 0, bob = st.bob;
      if (st.walk != null) {
        legA = Math.sin(st.walk * Math.PI * 2) * (o.longSkirt ? 7 : 24);
        armSwing = Math.sin(st.walk * Math.PI * 2) * 18;
        bob += Math.abs(Math.cos(st.walk * Math.PI * 2)) * 5;
      }
      tf(root, `translate(${R(st.x)} ${R(st.y - st.jump)}) scale(${R(s * st.flip, 3)} ${R(s * st.sq, 3)})`);
      tf(body, `translate(0 ${R(-bob)})`);
      tf(legs[0].g, `rotate(${R(legA)} ${legs[0].x} ${hipY})`);
      tf(legs[1].g, `rotate(${R(-legA)} ${legs[1].x} ${hipY})`);
      const bk = 1 - (st.bow || 0) * 0.1;
      tf(upper, `rotate(${R(st.lean)} 0 ${hipY}) translate(0 ${R((st.bow || 0) * 16 + hipY * (1 - bk))}) scale(1 ${R(bk, 3)})`);
      tf(arms[0].g, `rotate(${R(st.armL + armSwing)} ${arms[0].sx} ${arms[0].sy})`);
      tf(arms[1].g, `rotate(${R(-(st.armR - armSwing))} ${arms[1].sx} ${arms[1].sy})`);
      tf(headG, `rotate(${R(st.head)} 0 ${shY})`);
      const bl = 1 - st.blink * 0.9;
      tf(eyes, `translate(${R(st.look * 6)} ${R(eyeY * (1 - bl))}) scale(1 ${R(bl, 3)})`);
      tf(mouth, `translate(0 ${headY + 29}) scale(${R(0.6 + 0.4 * st.mouth, 3)} ${R(Math.max(st.mouth, 0.001), 3)})`);
      op(smile, 1 - st.mouth * 1.5);
      if (bookG) tf(bookG, `translate(0 ${R(-st.bookUp || 0)})`);
    }
    set({});
    /** 手在父坐标系中的位置（side: -1 左手, 1 右手）*/
    function hand(side) {
      const a = (side < 0 ? st.armL : -st.armR) * Math.PI / 180;
      const sx = side * (tw - 4), sy = shY + 12, L2 = AL - 4;
      const hx = sx - Math.sin(a) * L2, hy = sy + Math.cos(a) * L2;
      return [st.x + hx * st.s * st.flip, st.y - st.jump + hy * st.s * st.sq];
    }
    return { g: root, set, st, hand, headY, shY, hipY, HR, handY: shY + 12 + AL };
  };

  /** 自然眨眼：返回 0..1 */
  A.blink = (t, seed = 0) => {
    const period = 3.1 + (seed % 5) * 0.37;
    const ph = ((t + seed * 0.71) % period) / period;
    return ph > 0.96 ? Math.sin((ph - 0.96) / 0.04 * Math.PI) : 0;
  };
  /** 朗读时的嘴型 */
  A.talk = (t, on, seed = 0) => on ? clamp(0.35 + 0.65 * Math.abs(Math.sin(t * 11 + seed) * Math.sin(t * 7.3 + seed * 2))) : 0;

  function shade(hex, k) {
    const n = parseInt(hex.slice(1), 16);
    let r = n >> 16, gg = n >> 8 & 255, b = n & 255;
    const f = v => Math.round(clamp(k < 0 ? v * (1 + k) : v + (255 - v) * k, 0, 255));
    return '#' + ((1 << 24) + (f(r) << 16) + (f(gg) << 8) + f(b)).toString(16).slice(1);
  }
  A.shade = shade;

  // ---------------- 服饰 ----------------
  function outfitSpec(name, c) {
    const hair = c.hair || '#24160f';
    const shortHair = {
      hairBack: ({ headY, HR }) => `<ellipse cx="0" cy="${headY - 6}" rx="${HR + 4}" ry="${HR}" fill="${hair}"/>`,
      hairFront: ({ headY, HR }) => `<path d="M ${-HR - 3} ${headY - 2} Q ${-HR} ${headY - HR - 14} 0 ${headY - HR - 8} Q ${HR} ${headY - HR - 14} ${HR + 3} ${headY - 2}
          Q ${HR * 0.7} ${headY - HR * 0.55} ${HR * 0.25} ${headY - HR * 0.45} L ${HR * 0.12} ${headY - HR * 0.62} L ${-HR * 0.05} ${headY - HR * 0.42}
          L ${-HR * 0.3} ${headY - HR * 0.6} L ${-HR * 0.45} ${headY - HR * 0.38} Q ${-HR * 0.8} ${headY - HR * 0.4} ${-HR - 3} ${headY - 2} Z" fill="${hair}"/>
          <path d="M ${-HR * 0.5} ${headY - HR * 0.8} q 20 -10 40 -6" stroke="#fff" stroke-opacity=".18" stroke-width="5" fill="none" stroke-linecap="round"/>`,
    };
    const girlHair = (bun) => ({
      hairBack: ({ headY, HR }) => `<ellipse cx="0" cy="${headY - 2}" rx="${HR + 6}" ry="${HR + 4}" fill="${hair}"/>
         ${bun ? `<circle cx="${HR * 0.15}" cy="${headY - HR - 16}" r="${HR * 0.42}" fill="${hair}"/>` : `<path d="M ${-HR - 6} ${headY} Q ${-HR - 14} ${headY + HR + 20} ${-HR + 8} ${headY + HR + 34} L ${HR - 8} ${headY + HR + 34} Q ${HR + 14} ${headY + HR + 20} ${HR + 6} ${headY} Z" fill="${hair}"/>`}`,
      hairFront: ({ headY, HR }) => `<path d="M ${-HR - 6} ${headY + 10} Q ${-HR - 4} ${headY - HR - 10} 0 ${headY - HR - 6} Q ${HR + 4} ${headY - HR - 10} ${HR + 6} ${headY + 10}
          Q ${HR * 0.8} ${headY - HR * 0.4} ${HR * 0.2} ${headY - HR * 0.5} Q ${-HR * 0.2} ${headY - HR * 0.3} ${-HR * 0.5} ${headY - HR * 0.5} Q ${-HR * 0.85} ${headY - HR * 0.3} ${-HR - 6} ${headY + 10} Z" fill="${hair}"/>
          <path d="M ${-HR * 0.55} ${headY - HR * 0.78} q 22 -12 44 -6" stroke="#fff" stroke-opacity=".2" stroke-width="5" fill="none" stroke-linecap="round"/>`,
    });
    const tshirt = (col, opts = {}) => ({ hipY, shY, tw, bw }) => `
      <path d="M ${-tw} ${shY + 6} Q ${-tw} ${shY - 4} ${-tw + 14} ${shY - 4} L ${tw - 14} ${shY - 4} Q ${tw} ${shY - 4} ${tw} ${shY + 6} L ${bw} ${hipY + 6} Q ${bw} ${hipY + 14} ${bw - 8} ${hipY + 14} L ${-bw + 8} ${hipY + 14} Q ${-bw} ${hipY + 14} ${-bw} ${hipY + 6} Z" fill="${col}"/>
      ${opts.inner || ''}`;

    switch (name) {
      case 'han': { // 汉族男孩：白衬衫、红领巾、蓝短裤
        const top = c.top || '#fbfbf6';
        return Object.assign({}, shortHair, {
          hair, top, sleeve: 'short', shorts: c.bottom || '#3a6ab0', sock: '#ffffff', shoe: '#e9e2d6',
          torso: (a) => tshirt(top, {
            inner: `<path d="M -14 ${a.shY - 4} L 0 ${a.shY + 14} L 14 ${a.shY - 4}" fill="none" stroke="#dcdcd2" stroke-width="3"/>
              <path d="M -22 ${a.shY - 2} L 0 ${a.shY + 10} L 22 ${a.shY - 2} L 14 ${a.shY - 6} L 0 ${a.shY + 2} L -14 ${a.shY - 6} Z" fill="#e53a2e"/>
              <path d="M -4 ${a.shY + 6} L -16 ${a.shY + 46} L -4 ${a.shY + 42} Z M 4 ${a.shY + 6} L 14 ${a.shY + 44} L 2 ${a.shY + 40} Z" fill="#e53a2e"/>
              <circle cx="0" cy="${a.shY + 8}" r="6" fill="#c92a20"/>
              <circle cx="0" cy="${a.shY + 40}" r="2.6" fill="#ddd"/><circle cx="0" cy="${a.shY + 60}" r="2.6" fill="#ddd"/>`
          })(a),
        });
      }
      case 'dai': { // 傣族女孩：发髻插花、紧身短上衣、长筒裙
        const top = c.top || '#57c4bb';
        const skirt = c.bottom || '#e45b8c';
        return Object.assign({}, girlHair(true), {
          hair, top, sleeve: 'long', shoe: '#c0475f', legColor: '#efbd93', longSkirt: true,
          torso: ({ hipY, shY, tw, bw }) => `
            <path d="M ${-tw} ${shY + 6} Q ${-tw} ${shY - 4} ${-tw + 14} ${shY - 4} L ${tw - 14} ${shY - 4} Q ${tw} ${shY - 4} ${tw} ${shY + 6} L ${tw - 4} ${hipY - 20} L ${-tw + 4} ${hipY - 20} Z" fill="${top}"/>
            <path d="M ${-tw + 8} ${shY + 2} Q 0 ${shY + 24} ${tw - 8} ${shY + 2}" fill="none" stroke="#fff3c4" stroke-width="3"/>
            <path d="M ${-bw + 6} ${hipY - 24} L ${bw - 6} ${hipY - 24} L ${bw - 2} -18 Q 0 -10 ${-bw + 2} -18 Z" fill="${skirt}"/>
            <rect x="${-bw + 4}" y="${hipY - 28}" width="${(bw - 4) * 2}" height="10" rx="4" fill="#e8e4dc"/>
            <rect x="${-bw + 4}" y="${hipY - 26}" width="${(bw - 4) * 2}" height="3" fill="#b9b2a4"/>
            <path d="M ${-bw + 4} -54 L ${bw - 3} -54 L ${bw - 2.5} -36 L ${-bw + 3} -36 Z" fill="#f6c94a"/>
            <path d="M ${-bw + 6} -50 ${Array.from({ length: 9 }, (_, i) => `l 5 -5 l 5 5`).join(' ')}" stroke="#b8326a" stroke-width="2.5" fill="none" transform="translate(0 6)"/>
            <path d="M ${-bw + 5} -70 L ${bw - 4} -70" stroke="#ffd36b" stroke-width="3"/>
            <path d="M ${-bw + 3} -30 L ${bw - 3} -30" stroke="#9e2e5a" stroke-width="4"/>`,
          headwear: ({ headY, HR }) => `
            <g transform="translate(${HR * 0.42} ${headY - HR - 22})">
              ${[0, 72, 144, 216, 288].map(a => `<ellipse cx="0" cy="-9" rx="7" ry="11" fill="#ff7aa8" transform="rotate(${a})"/>`).join('')}
              <circle r="5" fill="#ffd54a"/></g>
            <path d="M ${-HR * 0.3} ${headY - HR - 28} q 18 -10 36 0" stroke="#f2c14e" stroke-width="5" fill="none" stroke-linecap="round"/>`,
        });
      }
      case 'jingpo': { // 景颇族女孩：黑上衣缀银泡、红色织锦裙、红包头
        const top = '#2a2232';
        return Object.assign({}, girlHair(false), {
          hair, top, sleeve: 'long', cuff: '#d8283c', legColor: '#2a2232', shoe: '#3a2a2a',
          torso: ({ hipY, shY, tw, bw }) => {
            let bubbles = '';
            const rr = rng(3);
            for (let i = 0; i < 9; i++) { const a = Math.PI * (0.1 + 0.8 * i / 8); bubbles += `<circle cx="${R(Math.cos(a) * (tw - 6))}" cy="${R(shY + 8 + Math.sin(a) * 26)}" r="5.5" fill="#e9eef4" stroke="#9aa6b2" stroke-width="1.2"/><circle cx="${R(Math.cos(a) * (tw - 6) - 1.5)}" cy="${R(shY + 6.5 + Math.sin(a) * 26)}" r="1.8" fill="#fff"/>`; }
            for (let i = 0; i < 7; i++) { const a = Math.PI * (0.15 + 0.7 * i / 6); bubbles += `<circle cx="${R(Math.cos(a) * (tw - 14))}" cy="${R(shY + 20 + Math.sin(a) * 30)}" r="4.5" fill="#e9eef4" stroke="#9aa6b2" stroke-width="1"/>`; }
            return `
            <path d="M ${-tw} ${shY + 6} Q ${-tw} ${shY - 4} ${-tw + 14} ${shY - 4} L ${tw - 14} ${shY - 4} Q ${tw} ${shY - 4} ${tw} ${shY + 6} L ${tw - 2} ${hipY - 10} L ${-tw + 2} ${hipY - 10} Z" fill="${top}"/>
            ${bubbles}
            <path d="M -16 ${shY + 50} q 16 12 32 0" stroke="#e9eef4" stroke-width="3" fill="none"/>
            <path d="M ${-bw} ${hipY - 14} L ${bw} ${hipY - 14} L ${bw + 8} -46 Q 0 -38 ${-bw - 8} -46 Z" fill="#d22a3e"/>
            <g stroke-width="3" fill="none">
              <path d="M ${-bw + 2} ${hipY + 4} L ${bw - 2} ${hipY + 4}" stroke="#f3c13a"/>
              <path d="M ${-bw + 2} ${hipY + 24} ${Array.from({ length: 9 }, () => 'l 5 -7 l 5 7').join(' ')}" stroke="#2c7a4b"/>
              <path d="M ${-bw + 2} ${hipY + 30} ${Array.from({ length: 9 }, () => 'l 5 7 l 5 -7').join(' ')}" stroke="#f3c13a"/>
              <path d="M ${-bw - 2} -56 L ${bw + 2} -56" stroke="#1d1520" stroke-width="5"/>
            </g>`;
          },
          headwear: ({ headY, HR }) => `
            <path d="M ${-HR - 8} ${headY - HR * 0.35} Q ${-HR - 6} ${headY - HR - 24} 0 ${headY - HR - 26} Q ${HR + 6} ${headY - HR - 24} ${HR + 8} ${headY - HR * 0.35} Q 0 ${headY - HR * 0.6} ${-HR - 8} ${headY - HR * 0.35} Z" fill="#d6283c"/>
            <path d="M ${-HR - 4} ${headY - HR * 0.55} Q 0 ${headY - HR * 0.8} ${HR + 4} ${headY - HR * 0.55}" stroke="#f3c13a" stroke-width="5" fill="none"/>
            <path d="M ${-HR} ${headY - HR * 0.75} Q 0 ${headY - HR - 4} ${HR} ${headY - HR * 0.75}" stroke="#1d1520" stroke-width="4" fill="none" stroke-dasharray="6 5"/>
            ${[-1, 1].map(s => `<g transform="translate(${s * (HR + 6)} ${headY - HR * 0.3})"><path d="M 0 0 L ${s * 4} 26" stroke="#d6283c" stroke-width="4"/><circle cx="${s * 4}" cy="30" r="6" fill="#f3c13a"/></g>`).join('')}`,
        });
      }
      case 'achang': { // 阿昌族男孩：对襟浅蓝上衣、黑裤、白包头、斜挎彩包
        const top = c.top || '#cfe3f3';
        return Object.assign({}, shortHair, {
          hair, top, sleeve: 'long', legColor: '#23232b', shoe: '#3b2a20',
          torso: ({ hipY, shY, tw, bw }) => `
            <path d="M ${-tw} ${shY + 6} Q ${-tw} ${shY - 4} ${-tw + 14} ${shY - 4} L ${tw - 14} ${shY - 4} Q ${tw} ${shY - 4} ${tw} ${shY + 6} L ${bw} ${hipY + 10} L ${-bw} ${hipY + 10} Z" fill="${top}"/>
            <path d="M 0 ${shY - 2} L 0 ${hipY + 10}" stroke="#7a9ab8" stroke-width="2.5"/>
            ${[0, 1, 2, 3].map(i => `<rect x="-7" y="${shY + 12 + i * 20}" width="14" height="5" rx="2.5" fill="#1d2433"/>`).join('')}
            <path d="M ${-tw + 4} ${shY + 2} L ${bw - 10} ${hipY - 6}" stroke="#d63b3b" stroke-width="7"/>
            <path d="M ${-tw + 4} ${shY + 2} L ${bw - 10} ${hipY - 6}" stroke="#f3c13a" stroke-width="2" stroke-dasharray="5 5"/>
            <g transform="translate(${bw - 12} ${hipY - 4})"><rect x="-16" y="-6" width="32" height="34" rx="6" fill="#d63b3b"/>
              <path d="M -16 6 L 16 6" stroke="#f3c13a" stroke-width="4"/><path d="M -12 16 l 6 -5 l 6 5 l 6 -5 l 6 5" stroke="#2f7d53" stroke-width="2.5" fill="none"/>
              ${[-10, -3, 4, 11].map(x => `<path d="M ${x} 28 L ${x} 38" stroke="#f3c13a" stroke-width="3"/>`).join('')}</g>`,
          headwear: ({ headY, HR }) => `
            <path d="M ${-HR - 6} ${headY - HR * 0.3} Q ${-HR - 8} ${headY - HR - 30} 0 ${headY - HR - 34} Q ${HR + 8} ${headY - HR - 30} ${HR + 6} ${headY - HR * 0.3} Q 0 ${headY - HR * 0.55} ${-HR - 6} ${headY - HR * 0.3} Z" fill="#f7f4ec"/>
            ${[0, 1, 2].map(i => `<path d="M ${-HR - 4 + i * 4} ${headY - HR * 0.42 - i * 16} Q 0 ${headY - HR * 0.7 - i * 18} ${HR + 4 - i * 4} ${headY - HR * 0.42 - i * 16}" stroke="#d9d3c6" stroke-width="2.5" fill="none"/>`).join('')}
            <path d="M ${HR + 2} ${headY - HR * 0.4} q 14 10 6 30" stroke="#f7f4ec" stroke-width="9" fill="none" stroke-linecap="round"/>`,
        });
      }
      case 'deang': { // 德昂族女孩：深蓝上衣缀彩色绒球、红黑条纹长裙、藤编腰箍
        const top = '#22305a';
        return Object.assign({}, girlHair(false), {
          hair, top, sleeve: 'long', cuff: '#e0384a', legColor: '#efbd93', shoe: '#2a2a3a', longSkirt: true,
          torso: ({ hipY, shY, tw, bw }) => {
            const cols = ['#ff4d6d', '#ffb703', '#4cc9a0', '#ff70a6', '#f15bb5', '#fee440'];
            let poms = '';
            for (let i = 0; i < 5; i++) for (const s of [-1, 1]) poms += `<circle cx="${s * (8 + i * 1.5)}" cy="${shY + 10 + i * 15}" r="6.5" fill="${cols[(i * 2 + (s > 0)) % 6]}"/><circle cx="${s * (8 + i * 1.5) - 2}" cy="${shY + 8 + i * 15}" r="2" fill="#fff" opacity=".6"/>`;
            let stripes = '';
            for (let y = hipY + 2, k = 0; y < -20; y += 9, k++) stripes += `<rect x="${-bw - 8}" y="${y}" width="${(bw + 8) * 2}" height="${k % 3 === 2 ? 3 : 6}" fill="${k % 3 === 0 ? '#c4223a' : k % 3 === 1 ? '#18162a' : '#f4ead8'}"/>`;
            const cid = uid('skc');
            return `
            <defs><clipPath id="${cid}"><path d="M ${-bw + 2} ${hipY - 6} L ${bw - 2} ${hipY - 6} L ${bw + 6} -16 Q 0 -8 ${-bw - 6} -16 Z"/></clipPath></defs>
            <path d="M ${-tw} ${shY + 6} Q ${-tw} ${shY - 4} ${-tw + 14} ${shY - 4} L ${tw - 14} ${shY - 4} Q ${tw} ${shY - 4} ${tw} ${shY + 6} L ${tw} ${hipY - 4} L ${-tw} ${hipY - 4} Z" fill="${top}"/>
            <path d="M -4 ${shY - 2} L -4 ${hipY - 6} M 4 ${shY - 2} L 4 ${hipY - 6}" stroke="#e0384a" stroke-width="3"/>
            ${poms}
            <g clip-path="url(#${cid})">${stripes}</g>
            ${[0, 1, 2, 3].map(i => `<path d="M ${-bw - 2} ${hipY - 14 + i * 7} Q 0 ${hipY - 4 + i * 7} ${bw + 2} ${hipY - 14 + i * 7}" stroke="${['#c9a066', '#c4223a', '#2a2a3a', '#d8d8de'][i]}" stroke-width="4" fill="none"/>`).join('')}`;
          },
          headwear: ({ headY, HR }) => `
            <path d="M ${-HR - 6} ${headY - HR * 0.3} Q ${-HR - 6} ${headY - HR - 18} 0 ${headY - HR - 18} Q ${HR + 6} ${headY - HR - 18} ${HR + 6} ${headY - HR * 0.3} Q 0 ${headY - HR * 0.6} ${-HR - 6} ${headY - HR * 0.3} Z" fill="#22305a"/>
            ${[-1, 1].map(s => `<g transform="translate(${s * (HR + 4)} ${headY - HR * 0.25})"><path d="M 0 0 L 0 26" stroke="#ffb703" stroke-width="3"/>
              <circle cy="30" r="8" fill="#ff4d6d"/><circle cy="44" r="6" fill="#4cc9a0"/></g>`).join('')}
            ${[-0.5, 0, 0.5].map((x, i) => `<circle cx="${x * HR}" cy="${headY - HR - 12 + Math.abs(x) * 10}" r="6" fill="${['#ffb703', '#ff4d6d', '#4cc9a0'][i]}"/>`).join('')}`,
        });
      }
      case 'teacher': {
        const top = c.top || '#fdfaf2';
        return {
          hair, top, sleeve: 'long', sleeveColor: c.coat || '#8fb8de', legColor: '#f0c7a0', shoe: '#6a4030', longSkirt: true,
          hairBack: ({ headY, HR }) => `<ellipse cx="0" cy="${headY - 2}" rx="${HR + 6}" ry="${HR + 4}" fill="${hair}"/><circle cx="${HR * 0.7}" cy="${headY - HR * 0.75}" r="${HR * 0.38}" fill="${hair}"/>`,
          hairFront: ({ headY, HR }) => `<path d="M ${-HR - 6} ${headY + 6} Q ${-HR - 2} ${headY - HR - 12} ${HR * 0.2} ${headY - HR - 6} Q ${HR + 6} ${headY - HR * 0.8} ${HR + 6} ${headY + 6} Q ${HR * 0.6} ${headY - HR * 0.5} ${-HR * 0.2} ${headY - HR * 0.55} Q ${-HR * 0.7} ${headY - HR * 0.3} ${-HR - 6} ${headY + 6} Z" fill="${hair}"/>`,
          torso: ({ hipY, shY, tw, bw }) => `
            <path d="M ${-tw} ${shY + 6} Q ${-tw} ${shY - 4} ${-tw + 12} ${shY - 4} L ${tw - 12} ${shY - 4} Q ${tw} ${shY - 4} ${tw} ${shY + 6} L ${bw - 4} ${hipY} L ${-bw + 4} ${hipY} Z" fill="${c.coat || '#8fb8de'}"/>
            <path d="M -14 ${shY - 4} L 0 ${shY + 16} L 14 ${shY - 4} L 10 ${hipY} L -10 ${hipY} Z" fill="${top}"/>
            <path d="M ${-bw + 2} ${hipY - 4} L ${bw - 2} ${hipY - 4} L ${bw + 10} -30 Q 0 -22 ${-bw - 10} -30 Z" fill="${c.bottom || '#3a4f7a'}"/>`,
        };
      }
      default:
        return Object.assign({}, shortHair, { hair, top: c.top || '#ffb347', sleeve: 'short', shorts: c.bottom || '#4a6fa5', torso: (a) => tshirt(c.top || '#ffb347')(a) });
    }
  }

  // =====================================================================
  //  动物
  // =====================================================================
  /** 小鸟：opt {color, belly, s} → set({x,y,flap(0..1),beak(0..1),flip,hop,head}) */
  A.bird = function (parent, opt = {}) {
    const col = opt.color || '#ffcf3f', belly = opt.belly || '#fff3c0', wingC = opt.wing || shade(col, -0.2);
    const root = g(parent);
    const inner = g(root);
    inner.innerHTML = `
      <path d="M -26 -4 L -46 -14 L -44 2 L -48 10 Z" fill="${wingC}"/>
      <ellipse cx="0" cy="0" rx="28" ry="23" fill="${col}"/>
      <ellipse cx="4" cy="8" rx="17" ry="13" fill="${belly}"/>
      <g class="head"><circle cx="16" cy="-16" r="16" fill="${col}"/>
        <circle cx="21" cy="-19" r="4.2" fill="#22150e"/><circle cx="22.5" cy="-20.5" r="1.5" fill="#fff"/>
        <ellipse cx="18" cy="-9" rx="4" ry="2.6" fill="#ff8a80" opacity=".6"/>
        <g class="beakT"><path d="M 29 -17 L 42 -13 L 29 -11 Z" fill="#ff9a2e"/></g>
        <g class="beakB"><path d="M 29 -12 L 39 -11 L 29 -8 Z" fill="#e07a12"/></g>
        ${opt.crest ? `<path d="M 10 -30 q 4 -12 10 -4 q 4 -10 8 0" fill="${opt.crest}"/>` : ''}</g>
      <g class="wing"><path d="M -8 -6 Q -30 -30 -36 -2 Q -24 12 -2 6 Z" fill="${wingC}"/></g>
      <path d="M -4 22 l -4 9 M 6 22 l 4 9" stroke="#e07a12" stroke-width="3" stroke-linecap="round"/>`;
    const wing = inner.querySelector('.wing'), head = inner.querySelector('.head');
    const bt = inner.querySelector('.beakT'), bb = inner.querySelector('.beakB');
    const st = { x: 0, y: 0, s: opt.s || 1, flip: 1, flap: 0, beak: 0, hop: 0, head: 0, rot: 0 };
    function set(p) {
      Object.assign(st, p);
      tf(root, `translate(${R(st.x)} ${R(st.y - st.hop)}) rotate(${R(st.rot)}) scale(${R(st.s * st.flip, 3)} ${R(st.s, 3)})`);
      tf(wing, `rotate(${R(-st.flap * 70)} -6 -2)`);
      tf(head, `rotate(${R(st.head)} 10 -8)`);
      tf(bt, `rotate(${R(-st.beak * 18)} 29 -14)`);
      tf(bb, `rotate(${R(st.beak * 22)} 29 -11)`);
    }
    set({});
    return { g: root, set, st };
  };

  /** 蝴蝶 → set({x,y,s,flap(0..1 张开程度), rot}) */
  A.butterfly = function (parent, opt = {}) {
    const c1 = opt.c1 || '#ff8fc8', c2 = opt.c2 || '#ffd36b';
    const root = g(parent);
    const wingSvg = (side) => `<g class="w${side > 0 ? 'R' : 'L'}">
      <path d="M 0 0 C ${side * 20} -40 ${side * 52} -36 ${side * 44} -6 C ${side * 40} 6 ${side * 16} 4 0 2 Z" fill="${c1}"/>
      <path d="M 0 2 C ${side * 30} 6 ${side * 38} 30 ${side * 22} 34 C ${side * 10} 36 ${side * 4} 18 0 4 Z" fill="${c2}"/>
      <circle cx="${side * 28}" cy="-18" r="7" fill="#fff" opacity=".7"/><circle cx="${side * 28}" cy="-18" r="3.5" fill="#7a3fb0"/>
      <circle cx="${side * 18}" cy="20" r="4" fill="#fff" opacity=".6"/></g>`;
    root.innerHTML = `${wingSvg(-1)}${wingSvg(1)}
      <ellipse cx="0" cy="4" rx="4" ry="18" fill="#3a2440"/>
      <path d="M -2 -12 q -8 -16 -14 -18 M 2 -12 q 8 -16 14 -18" stroke="#3a2440" stroke-width="2" fill="none"/>`;
    const wl = root.querySelector('.wL'), wr = root.querySelector('.wR');
    const st = { x: 0, y: 0, s: opt.s || 1, flap: 1, rot: 0 };
    function set(p) {
      Object.assign(st, p);
      tf(root, `translate(${R(st.x)} ${R(st.y)}) rotate(${R(st.rot)}) scale(${R(st.s, 3)})`);
      const k = R(0.15 + 0.85 * st.flap, 3);
      tf(wl, `scale(${k} 1)`); tf(wr, `scale(${k} 1)`);
    }
    set({});
    return { g: root, set, st };
  };

  /** 小猴子 → set({x,y,s,flip,run(phase|null),head,armL,armR,tail,ear,mouth,blink,jump,sq,sit}) */
  A.monkey = function (parent, opt = {}) {
    const fur = opt.fur || '#9a6236', furD = shade(fur, -0.25), face = opt.face || '#f2cfa6';
    const root = g(parent);
    const body = g(root);
    const tail = g(body);
    tail.innerHTML = `<path class="tp" d="" stroke="${furD}" stroke-width="11" fill="none" stroke-linecap="round"/>`;
    const tp = tail.querySelector('.tp');
    const legs = [-1, 1].map(s => { const l = g(body); l.innerHTML = `<rect x="${s * 16 - 8}" y="-50" width="16" height="44" rx="8" fill="${fur}"/><ellipse cx="${s * 16 + s * 4}" cy="-6" rx="12" ry="7" fill="${face}"/>`; return { g: l, s }; });
    const torso = g(body);
    torso.innerHTML = `<ellipse cx="0" cy="-78" rx="34" ry="38" fill="${fur}"/><ellipse cx="0" cy="-70" rx="22" ry="26" fill="${face}" opacity=".9"/>`;
    const arms = [-1, 1].map(s => { const a = g(body); a.innerHTML = `<rect x="${s * 28 - 7}" y="-106" width="14" height="56" rx="7" fill="${fur}"/><circle cx="${s * 28}" cy="-52" r="9" fill="${face}"/>`; return { g: a, s, sx: s * 28, sy: -102 }; });
    const head = g(body);
    head.innerHTML = `
      <g class="ears">${[-1, 1].map(s => `<circle cx="${s * 44}" cy="-150" r="15" fill="${fur}"/><circle cx="${s * 44}" cy="-150" r="9" fill="${face}"/>`).join('')}</g>
      <circle cx="0" cy="-152" r="42" fill="${fur}"/>
      <path d="M 0 -150 m -30 6 q -4 -30 18 -30 q 12 0 12 10 q 0 -10 12 -10 q 22 0 18 30 q -2 30 -30 30 q -28 0 -30 -30 z" fill="${face}"/>
      <path d="M -10 -192 q 6 -14 14 -4 q 4 -12 12 -2" stroke="${furD}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <g class="eyes"><ellipse cx="-13" cy="-150" rx="7.5" ry="9.5" fill="#20130c"/><ellipse cx="13" cy="-150" rx="7.5" ry="9.5" fill="#20130c"/>
        <circle cx="-11" cy="-154" r="3" fill="#fff"/><circle cx="15" cy="-154" r="3" fill="#fff"/></g>
      <ellipse cx="0" cy="-132" rx="4" ry="2.5" fill="#6a3a22"/>
      <path class="msmile" d="M -9 -124 q 9 7 18 0" stroke="#6a3a22" stroke-width="3" fill="none" stroke-linecap="round"/>
      <g class="mo" transform="translate(0 -122)"><ellipse rx="7" ry="7" fill="#7a2a22"/></g>
      <ellipse cx="-24" cy="-134" rx="7" ry="4.5" fill="#ff8a80" opacity=".5"/><ellipse cx="24" cy="-134" rx="7" ry="4.5" fill="#ff8a80" opacity=".5"/>`;
    const eyes = head.querySelector('.eyes'), mo = head.querySelector('.mo'), ms = head.querySelector('.msmile');
    const st = { x: 0, y: 0, s: opt.s || 1, flip: 1, run: null, head: 0, armL: 10, armR: 10, tail: 0, mouth: 0, blink: 0, jump: 0, sq: 1, lean: 0, look: 0 };
    function set(p, t = 0) {
      Object.assign(st, p);
      let la = 0, aa = 0, bob = 0;
      if (st.run != null) { la = Math.sin(st.run * Math.PI * 2) * 38; aa = Math.sin(st.run * Math.PI * 2) * 40; bob = Math.abs(Math.sin(st.run * Math.PI * 2)) * 10; }
      tf(root, `translate(${R(st.x)} ${R(st.y - st.jump - bob)}) scale(${R(st.s * st.flip, 3)} ${R(st.s * st.sq, 3)})`);
      tf(body, `rotate(${R(st.lean)} 0 -40)`);
      legs.forEach((l, i) => tf(l.g, `rotate(${R(i ? -la : la)} ${l.s * 16} -48)`));
      tf(arms[0].g, `rotate(${R(st.armL + aa)} ${arms[0].sx} ${arms[0].sy})`);
      tf(arms[1].g, `rotate(${R(-(st.armR - aa))} ${arms[1].sx} ${arms[1].sy})`);
      tf(head, `rotate(${R(st.head)} 0 -110)`);
      tf(eyes, `translate(${R(st.look * 5)} ${R(-150 * st.blink * 0.9)}) scale(1 ${R(1 - st.blink * 0.9, 3)})`);
      tf(mo, `translate(0 -122) scale(1 ${R(Math.max(st.mouth, 0.001), 3)})`);
      op(ms, 1 - st.mouth * 1.5);
      const k = st.tail;
      tp.setAttribute('d', `M -20 -60 C ${R(-70 - 10 * k)} ${R(-50 + 20 * k)} ${R(-90 + 20 * k)} ${R(-130 - 10 * k)} ${R(-60 + 15 * k)} ${R(-150 + 5 * k)} c 18 -6 26 12 12 20`);
    }
    set({});
    return { g: root, set, st };
  };

  /** 松鼠 → set({x,y,s,flip,tail,head,hop,blink}) */
  A.squirrel = function (parent, opt = {}) {
    const fur = opt.fur || '#c8742e', light = '#f6dcb4';
    const root = g(parent);
    const tail = g(root);
    tail.innerHTML = `<path d="M -10 -20 C -70 -10 -80 -90 -40 -120 C -10 -140 20 -120 10 -100 C -10 -110 -30 -100 -32 -80 C -34 -50 -10 -40 -10 -20 Z" fill="${shade(fur, -0.08)}"/>
      <path d="M -24 -40 C -50 -60 -50 -100 -30 -114" stroke="${light}" stroke-width="5" fill="none" opacity=".5" stroke-linecap="round"/>`;
    const body = g(root);
    body.innerHTML = `<ellipse cx="6" cy="-30" rx="24" ry="30" fill="${fur}"/><ellipse cx="12" cy="-24" rx="13" ry="20" fill="${light}"/>
      <ellipse cx="0" cy="-4" rx="16" ry="7" fill="${fur}"/>
      <g class="head"><circle cx="18" cy="-70" r="20" fill="${fur}"/>
        <path d="M 6 -86 L 4 -104 L 16 -90 Z M 24 -88 L 28 -106 L 34 -88 Z" fill="${fur}"/>
        <ellipse cx="30" cy="-64" rx="9" ry="7" fill="${light}"/>
        <g class="eyes"><circle cx="24" cy="-74" r="4.5" fill="#1d120a"/><circle cx="25.5" cy="-75.5" r="1.6" fill="#fff"/></g>
        <circle cx="38" cy="-66" r="3" fill="#4a2a1a"/></g>
      <ellipse cx="26" cy="-42" rx="7" ry="5" fill="${light}"/>
      <ellipse cx="30" cy="-46" rx="7" ry="8" fill="#8a5a2a"/><path d="M 26 -54 q 4 -4 8 0" stroke="#5a3a1a" stroke-width="2" fill="none"/>`;
    const head = body.querySelector('.head'), eyes = body.querySelector('.eyes');
    const st = { x: 0, y: 0, s: opt.s || 1, flip: 1, tail: 0, head: 0, hop: 0, blink: 0 };
    function set(p) {
      Object.assign(st, p);
      tf(root, `translate(${R(st.x)} ${R(st.y - st.hop)}) scale(${R(st.s * st.flip, 3)} ${R(st.s, 3)})`);
      tf(tail, `rotate(${R(st.tail * 12)} -10 -20)`);
      tf(head, `rotate(${R(st.head)} 14 -52)`);
      tf(eyes, `translate(0 ${R(-74 * st.blink * 0.9)}) scale(1 ${R(1 - st.blink * 0.9, 3)})`);
    }
    set({});
    return { g: root, set, st };
  };

  /** 山狸（豹猫）→ set({x,y,s,flip,walk,tail,head,blink,sit}) */
  A.leopardCat = function (parent, opt = {}) {
    const fur = '#d9a35a', dark = '#5a3a1e', light = '#f8e6c4';
    const root = g(parent);
    const tail = g(root);
    tail.innerHTML = `<path d="M -50 -40 C -90 -40 -100 -80 -86 -100" stroke="${fur}" stroke-width="14" fill="none" stroke-linecap="round"/>
      ${[0, 1, 2].map(i => `<path d="M ${-62 - i * 10} ${-40 - i * 12 - (i > 1 ? 12 : 0)} l -8 -8" stroke="${dark}" stroke-width="5" stroke-linecap="round"/>`).join('')}
      <circle cx="-86" cy="-100" r="7" fill="${dark}"/>`;
    const legs = [[-34, 1], [-18, -1], [22, 1], [38, -1]].map(([x, s]) => { const l = g(root); l.innerHTML = `<rect x="${x - 7}" y="-44" width="14" height="40" rx="7" fill="${fur}"/><ellipse cx="${x + 3}" cy="-5" rx="10" ry="6" fill="${light}"/>`; return { g: l, x, s }; });
    const body = g(root);
    let spots = '';
    const r = rng(11);
    for (let i = 0; i < 14; i++) spots += `<ellipse cx="${R(-44 + r() * 80)}" cy="${R(-64 + r() * 26)}" rx="${R(4 + r() * 3)}" ry="${R(3 + r() * 2)}" fill="${dark}" opacity=".8"/>`;
    body.innerHTML = `<ellipse cx="0" cy="-50" rx="54" ry="26" fill="${fur}"/>${spots}<ellipse cx="6" cy="-36" rx="34" ry="10" fill="${light}" opacity=".7"/>`;
    const head = g(root);
    head.innerHTML = `<path d="M 34 -100 L 40 -128 L 56 -106 Z M 66 -106 L 80 -128 L 84 -98 Z" fill="${fur}"/>
      <path d="M 40 -106 L 42 -120 L 52 -108 Z M 70 -106 L 78 -120 L 80 -102 Z" fill="#f2b8a0"/>
      <ellipse cx="60" cy="-86" rx="32" ry="27" fill="${fur}"/>
      <path d="M 52 -110 L 54 -92 M 60 -112 L 60 -94 M 68 -110 L 66 -92" stroke="${dark}" stroke-width="3" stroke-linecap="round"/>
      <path d="M 44 -82 q 4 4 10 2 M 66 -80 q 6 2 10 -2" stroke="#fff" stroke-width="3" fill="none"/>
      <g class="eyes"><ellipse cx="49" cy="-88" rx="6" ry="7" fill="#7ab648"/><ellipse cx="71" cy="-88" rx="6" ry="7" fill="#7ab648"/>
        <ellipse cx="49" cy="-88" rx="2.2" ry="6" fill="#111"/><ellipse cx="71" cy="-88" rx="2.2" ry="6" fill="#111"/>
        <circle cx="51" cy="-91" r="1.8" fill="#fff"/><circle cx="73" cy="-91" r="1.8" fill="#fff"/></g>
      <ellipse cx="60" cy="-72" rx="13" ry="9" fill="${light}"/><path d="M 56 -77 L 64 -77 L 60 -72 Z" fill="#c9706a"/>
      <path d="M 46 -72 L 26 -76 M 46 -68 L 26 -66 M 74 -72 L 94 -76 M 74 -68 L 94 -66" stroke="#fff" stroke-width="1.5" opacity=".8"/>`;
    const eyes = head.querySelector('.eyes');
    const st = { x: 0, y: 0, s: opt.s || 1, flip: 1, walk: null, tail: 0, head: 0, blink: 0 };
    function set(p) {
      Object.assign(st, p);
      tf(root, `translate(${R(st.x)} ${R(st.y)}) scale(${R(st.s * st.flip, 3)} ${R(st.s, 3)})`);
      legs.forEach((l, i) => tf(l.g, `rotate(${R(st.walk != null ? Math.sin(st.walk * Math.PI * 2 + i * Math.PI / 2) * 20 * l.s : 0)} ${l.x} -42)`));
      tf(tail, `rotate(${R(st.tail * 15)} -50 -40)`);
      tf(head, `rotate(${R(st.head)} 50 -60)`);
      tf(eyes, `translate(0 ${R(-88 * st.blink * 0.9)}) scale(1 ${R(1 - st.blink * 0.9, 3)})`);
    }
    set({});
    return { g: root, set, st };
  };

  // =====================================================================
  //  天空 / 山 / 云 / 雾 / 光
  // =====================================================================
  A.rect = (parent, x, y, w, h, fill, attrs = {}) => el('rect', Object.assign({ x, y, width: w, height: h, fill }, attrs), parent);

  /** 连绵山脊路径 */
  A.ridge = function (parent, o) {
    const r = rng(o.seed || 1);
    const x0 = o.x0 ?? -2000, x1 = o.x1 ?? 4000, base = o.base, amp = o.amp || 120, step = o.step || 80;
    const n = Math.ceil((x1 - x0) / step);
    // 叠加两层低频噪声，得到柔和的山形
    const ph1 = r() * 10, ph2 = r() * 10, f1 = o.f1 || 0.0021, f2 = o.f2 || 0.0057;
    let d = `M ${x0} ${o.bottom ?? base + 2000}`;
    for (let i = 0; i <= n; i++) {
      const x = x0 + i * step;
      const y = base - amp * (0.6 * Math.sin(x * f1 + ph1) + 0.4 * Math.sin(x * f2 + ph2) + 0.25 * (r() - 0.5));
      d += ` L ${R(x, 1)} ${R(y, 1)}`;
    }
    d += ` L ${x1} ${o.bottom ?? base + 2000} Z`;
    return el('path', { d, fill: o.fill, opacity: o.opacity ?? 1 }, parent);
  };

  /** 蓬松云朵 */
  A.cloud = function (parent, x, y, s = 1, opacity = 0.95, tint = '#ffffff') {
    const c = g(parent);
    c.innerHTML = `<g opacity="${opacity}">
      <ellipse cx="0" cy="22" rx="150" ry="34" fill="${tint}" opacity=".85"/>
      <circle cx="-70" cy="6" r="44" fill="${tint}"/><circle cx="-10" cy="-20" r="62" fill="${tint}"/>
      <circle cx="60" cy="-2" r="48" fill="${tint}"/><circle cx="110" cy="16" r="32" fill="${tint}"/>
      <ellipse cx="10" cy="30" rx="140" ry="20" fill="#d9e6f2" opacity=".55"/></g>`;
    const st = { x, y, s };
    c.set = (p) => { Object.assign(st, p); tf(c, `translate(${R(st.x)} ${R(st.y)}) scale(${st.s})`); };
    c.set({});
    return c;
  };

  /** 雾带（径向渐变椭圆，比模糊滤镜快） */
  const mistFill = {};
  A.mist = function (parent, x, y, rx, ry, opacity = 0.6, color = '#ffffff') {
    if (!mistFill[color]) mistFill[color] = rg([[0, color, 1], [0.6, color, 0.5], [1, color, 0]]);
    return el('ellipse', { cx: x, cy: y, rx, ry, fill: mistFill[color], opacity }, parent);
  };

  /** 太阳 + 光芒 → update(t) */
  A.sun = function (parent, x, y, r = 80, color = '#fff2b0') {
    const s = g(parent, { transform: `translate(${x} ${y})` });
    el('circle', { r: r * 5, fill: rg([[0, color, 0.55], [0.3, color, 0.18], [1, color, 0]]) }, s);
    const rays = g(s);
    let rr = '';
    for (let i = 0; i < 14; i++) rr += `<path d="M 0 0 L ${R(Math.cos(i / 14 * 6.283 - 0.08) * r * 6)} ${R(Math.sin(i / 14 * 6.283 - 0.08) * r * 6)} L ${R(Math.cos(i / 14 * 6.283 + 0.08) * r * 6)} ${R(Math.sin(i / 14 * 6.283 + 0.08) * r * 6)} Z" fill="${color}" opacity=".10"/>`;
    rays.innerHTML = rr;
    el('circle', { r: r * 1.25, fill: color, opacity: 0.45 }, s);
    el('circle', { r, fill: rg([[0, '#fffef4'], [0.7, color], [1, '#ffd36b']]) }, s);
    s.update = t => tf(rays, `rotate(${R(t * 3)})`);
    return s;
  };

  /** 漂浮光点 → update(t) */
  A.motes = function (parent, n, box, seed = 5, color = '#fff6c8') {
    const r = rng(seed), gg = g(parent);
    const f = rg([[0, color, 0.9], [1, color, 0]]);
    const ps = Array.from({ length: n }, () => ({ x: box[0] + r() * box[2], y: box[1] + r() * box[3], s: 4 + r() * 10, sp: 0.2 + r() * 0.6, ph: r() * 10, e: el('circle', { r: 1, fill: f }, gg) }));
    gg.update = t => ps.forEach(p => {
      const x = p.x + Math.sin(t * p.sp + p.ph) * 40, y = p.y - ((t * 12 * p.sp + p.ph * 50) % box[3]);
      p.e.setAttribute('cx', R(x)); p.e.setAttribute('cy', R(y < box[1] ? y + box[3] : y));
      p.e.setAttribute('r', R(p.s * (0.6 + 0.4 * Math.sin(t * 2 + p.ph))));
    });
    return gg;
  };

  // =====================================================================
  //  植物
  // =====================================================================
  /** 大青树（榕树）：粗壮树干、气生根、层层树冠 → {g, update(t, sway), anchor:{bell, perches}} */
  A.banyan = function (parent, x, y, s = 1, opt = {}) {
    const root = g(parent, { transform: `translate(${x} ${y}) scale(${s})` });
    const trunkC = opt.trunk || '#7a5a3e', trunkD = shade(trunkC, -0.25), trunkL = shade(trunkC, 0.18);
    const leafs = opt.leaves || ['#2f6b3a', '#3f8a44', '#58a84c', '#86c75a'];
    // 气生根
    const roots = g(root);
    let rs = '';
    const r = rng(opt.seed || 9);
    for (let i = 0; i < 26; i++) { const rx = -420 + r() * 840; if (Math.abs(rx) < 90) continue; const top = -560 + Math.abs(rx) * 0.25 + r() * 40; const len = 120 + r() * 300; rs += `<path d="M ${R(rx)} ${R(top)} q ${R(r() * 10 - 5)} ${R(len / 2)} ${R(r() * 16 - 8)} ${R(len)}" stroke="${trunkD}" stroke-width="${R(2 + r() * 3)}" fill="none" opacity=".75"/>`; }
    roots.innerHTML = rs;
    // 树干
    const trunk = g(root);
    trunk.innerHTML = `
      <path d="M -110 0 C -80 -40 -70 -160 -60 -300 C -140 -360 -260 -400 -360 -420 L -350 -440 C -250 -430 -140 -400 -50 -360 C -40 -440 -60 -520 -100 -580 L -80 -590 C -30 -530 0 -450 10 -380 C 60 -460 140 -520 260 -560 L 270 -540 C 160 -490 80 -420 50 -330 C 140 -380 260 -390 390 -380 L 390 -360 C 260 -360 140 -330 70 -280 C 70 -160 90 -40 130 0 Z" fill="${trunkC}"/>
      <path d="M -60 -300 C -50 -180 -60 -60 -90 0 L -50 0 C -30 -80 -20 -200 -30 -300 Z" fill="${trunkL}" opacity=".5"/>
      <path d="M 30 -280 C 40 -160 50 -60 80 0 L 120 0 C 80 -60 60 -160 60 -300 Z" fill="${trunkD}" opacity=".45"/>
      <path d="M -150 2 C -120 -10 -100 -30 -90 -60 L -40 0 Z M 160 2 C 130 -10 110 -30 100 -60 L 60 0 Z" fill="${trunkC}"/>
      <path d="M -20 -120 q 10 -30 0 -60 M 20 -200 q 8 -20 -2 -50 M -40 -60 q 6 -16 -4 -30" stroke="${trunkD}" stroke-width="3" fill="none" opacity=".6"/>`;
    // 树冠：多个团簇，每团分暗/中/亮三层
    const canopy = g(root);
    const clusters = opt.clusters || [
      [-360, -470, 150], [-220, -560, 180], [-40, -640, 210], [160, -600, 190], [330, -500, 160],
      [-470, -380, 110], [450, -400, 120], [-120, -480, 170], [100, -470, 160], [0, -760, 150], [-260, -700, 130], [260, -720, 130]];
    const groups = clusters.map(([cx, cy, cr], i) => {
      const cg = g(canopy);
      let str = '';
      const rr = rng(100 + i);
      for (let layer = 0; layer < 4; layer++) {
        const n = 7 - layer;
        for (let k = 0; k < n; k++) {
          const a = rr() * 6.283, d = rr() * cr * (0.75 - layer * 0.15);
          const px = cx + Math.cos(a) * d - layer * cr * 0.12, py = cy + Math.sin(a) * d * 0.7 - layer * cr * 0.16;
          str += `<circle cx="${R(px)}" cy="${R(py)}" r="${R(cr * (0.5 - layer * 0.08) * (0.8 + rr() * 0.4))}" fill="${leafs[layer]}"/>`;
        }
      }
      cg.innerHTML = str;
      return { g: cg, cx, cy, ph: i * 1.3 };
    });
    // 叶片高光点
    const sparkle = g(canopy, { opacity: 0.55 });
    let sp = '';
    for (let i = 0; i < 60; i++) { const a = r() * 6.283, d = r() * 420; sp += `<ellipse cx="${R(Math.cos(a) * d * 1.1)}" cy="${R(-560 + Math.sin(a) * d * 0.45)}" rx="${R(6 + r() * 8)}" ry="${R(3 + r() * 4)}" fill="#c6e88a" transform="rotate(${R(r() * 180)} ${R(Math.cos(a) * d * 1.1)} ${R(-560 + Math.sin(a) * d * 0.45)})"/>`; }
    sparkle.innerHTML = sp;
    const front = g(root); // 用于挂铜钟等
    return {
      g: root, front, canopy,
      anchor: { bell: [-250, -405], perches: [[-330, -440], [-180, -420], [190, -470], [320, -400], [60, -380]] },
      update(t, sway = 1) {
        groups.forEach(c => tf(c.g, `translate(${R(Math.sin(t * 1.1 + c.ph) * 4 * sway)} ${R(Math.cos(t * 0.9 + c.ph) * 2 * sway)})`));
        tf(canopy, `rotate(${R(Math.sin(t * 0.6) * 0.6 * sway)} 0 -300)`);
        tf(roots, `skewX(${R(Math.sin(t * 0.8) * 1.2 * sway)})`);
      },
    };
  };

  /** 古铜钟（绕顶部挂点摆动）→ {g, update(angle, glow)} */
  A.bell = function (parent, x, y, s = 1) {
    const root = g(parent, { transform: `translate(${x} ${y}) scale(${s})` });
    const swing = g(root);
    const bronze = lg([[0, '#3f6e5e'], [0.35, '#6a9a7c'], [0.55, '#b8935a'], [0.75, '#7a6a3e'], [1, '#2f4a3e']], 0, 0, 1, 0);
    swing.innerHTML = `
      <path d="M 0 0 L 0 60" stroke="#6a4a2a" stroke-width="6"/>
      <path d="M -10 58 q 10 -14 20 0" stroke="#4a3220" stroke-width="7" fill="none"/>
      <path d="M -40 70 Q -44 64 -36 62 L 36 62 Q 44 64 40 70 L 40 74 L -40 74 Z" fill="#4c6e5c"/>
      <path d="M -38 74 C -44 120 -50 170 -76 196 L 76 196 C 50 170 44 120 38 74 Z" fill="${bronze}"/>
      <path d="M -80 196 Q 0 216 80 196 L 82 206 Q 0 228 -82 206 Z" fill="#5a7a5c"/>
      <path d="M -46 110 L 46 110 M -52 150 L 52 150" stroke="#2f4a3e" stroke-width="4" opacity=".7"/>
      ${[-30, -10, 10, 30].map(xx => [0, 1, 2].map(k => `<circle cx="${xx}" cy="${120 + k * 9}" r="3" fill="#c9a86a" opacity=".8"/>`).join('')).join('')}
      <path d="M -26 82 C -30 120 -34 160 -50 188" stroke="#e8d6a0" stroke-width="5" fill="none" opacity=".35" stroke-linecap="round"/>
      <g class="clap"><circle cx="0" cy="206" r="10" fill="#3a3020"/></g>`;
    const clap = swing.querySelector('.clap');
    const glow = el('circle', { cx: 0, cy: 140, r: 160, fill: rg([[0, '#fff3c0', 0.7], [1, '#fff3c0', 0]]), opacity: 0 }, root);
    root.insertBefore(glow, swing);
    return {
      g: root, swing,
      update(angle = 0, gl = 0) {
        tf(swing, `rotate(${R(angle)})`);
        tf(clap, `rotate(${R(-angle * 0.6)} 0 70)`);
        op(glow, gl);
      },
    };
  };

  /** 凤尾竹丛（弯垂的细竹竿 + 羽状叶）→ {g, update(t, amp)}；fill 统一颜色时可作影子 */
  A.bamboo = function (parent, x, y, s = 1, opt = {}) {
    const root = g(parent, { transform: `translate(${x} ${y}) scale(${s})` });
    const r = rng(opt.seed || 21);
    const stemC = opt.stem || '#6fa14a', leafC = opt.leaf || ['#4f8a3a', '#6fae4a', '#93c95e'];
    const n = opt.n || 14;
    const stems = [];
    for (let i = 0; i < n; i++) {
      const sg = g(root);
      const lean = (r() - 0.5) * 1.6 + (opt.lean || 0);
      const h = 380 + r() * 260;
      const bx = (r() - 0.5) * 60;
      stems.push({ g: sg, bx, lean, h, ph: r() * 6, segs: [] });
    }
    stems.forEach((st, i) => {
      // 竹竿与叶子都放在 sg 里，摆动时整体旋转
      const pts = [];
      for (let k = 0; k <= 10; k++) { const u = k / 10; pts.push([st.bx + st.lean * u * u * st.h * 0.55, -u * st.h + u * u * st.h * 0.18 * Math.abs(st.lean)]); }
      let d = `M ${R(pts[0][0])} 0`; pts.forEach(p => d += ` L ${R(p[0])} ${R(p[1])}`);
      let str = `<path d="${d}" stroke="${Array.isArray(stemC) ? stemC[i % stemC.length] : stemC}" stroke-width="${R(6 - i * 0.2)}" fill="none" stroke-linecap="round"/>`;
      for (let k = 1; k < 10; k++) str += `<circle cx="${R(pts[k][0])}" cy="${R(pts[k][1])}" r="3.2" fill="${opt.node || shade(Array.isArray(stemC) ? stemC[0] : stemC, -0.2)}"/>`;
      // 羽状叶簇
      for (let k = 2; k <= 10; k++) {
        const [px, py] = pts[k];
        const nl = 5 + Math.floor(r() * 4);
        for (let j = 0; j < nl; j++) {
          const ang = (st.lean > 0 ? 20 : 160) + (r() - 0.5) * 140 + 60;
          const len = 46 + r() * 40;
          const lc = Array.isArray(leafC) ? leafC[Math.floor(r() * leafC.length)] : leafC;
          str += `<path d="M 0 0 Q ${R(len * 0.5)} -9 ${R(len)} 0 Q ${R(len * 0.5)} 9 0 0 Z" fill="${lc}" transform="translate(${R(px)} ${R(py)}) rotate(${R(ang)})"/>`;
        }
      }
      st.g.innerHTML = str;
    });
    return {
      g: root,
      update(t, amp = 1) { stems.forEach(st => tf(st.g, `rotate(${R((Math.sin(t * 1.3 + st.ph) * 2.2 + Math.sin(t * 0.5 + st.ph) * 1.5) * amp)} ${R(st.bx)} 0)`)); },
    };
  };

  /** 绒球花（红色绒球状花序）*/
  A.pompom = function (parent, x, y, s = 1, color = '#ff3d6e') {
    const p = g(parent, { transform: `translate(${x} ${y}) scale(${s})` });
    let str = `<path d="M 0 0 Q 4 30 0 60" stroke="#4f8a3a" stroke-width="4" fill="none"/>`;
    const n = 30;
    for (let i = 0; i < n; i++) {
      const a = i / n * 6.283, l = 26 + (i % 3) * 4;
      const ex = Math.cos(a) * l, ey = Math.sin(a) * l;
      str += `<path d="M 0 0 L ${R(ex)} ${R(ey)}" stroke="${color}" stroke-width="2.2" opacity=".9"/><circle cx="${R(ex)}" cy="${R(ey)}" r="2.6" fill="${shade(color, 0.35)}"/>`;
    }
    str += `<circle r="7" fill="${shade(color, -0.15)}"/>`;
    p.innerHTML = str;
    return p;
  };

  /** 太阳花（马齿苋花，五瓣小花）*/
  A.sunflowerSmall = function (parent, x, y, s = 1, color = '#ff5fa2') {
    const p = g(parent, { transform: `translate(${x} ${y}) scale(${s})` });
    let str = '';
    for (let i = 0; i < 5; i++) str += `<ellipse cx="0" cy="-11" rx="9" ry="12" fill="${color}" transform="rotate(${i * 72})"/>`;
    str += `<circle r="6" fill="#ffe14d"/><circle r="2.5" fill="#ff9a2e"/>`;
    p.innerHTML = str;
    return p;
  };

  /** 一片花草地带：绒球花灌木 + 太阳花 + 草丛 */
  A.flowerBed = function (parent, x0, x1, y, seed = 3, opt = {}) {
    const r = rng(seed), gg = g(parent);
    const grassC = opt.grass || ['#5c9e45', '#77b552', '#4a8a3c'];
    // 草丛
    let gs = '';
    for (let x = x0; x < x1; x += 14 + r() * 10) {
      const h = 18 + r() * 26, c = grassC[Math.floor(r() * grassC.length)];
      gs += `<path d="M ${R(x)} ${y} q ${R(-4 + r() * 8)} ${R(-h / 2)} ${R(-6 + r() * 12)} ${R(-h)} q 2 ${R(h / 2)} 6 ${R(h)} Z" fill="${c}"/>`;
    }
    add(gg, gs);
    if (opt.pompom !== false) for (let x = x0 + r() * 80; x < x1; x += 160 + r() * 200) {
      const bush = g(gg);
      bush.innerHTML = `<ellipse cx="${R(x)}" cy="${y - 20}" rx="60" ry="34" fill="#3f7a36"/><ellipse cx="${R(x - 20)}" cy="${y - 34}" rx="34" ry="22" fill="#4f8f3e"/>`;
      for (let k = 0; k < 4; k++) A.pompom(gg, R(x - 40 + r() * 80), R(y - 40 - r() * 30), 0.7 + r() * 0.4, ['#ff3d6e', '#ff5c8a', '#e8264f'][k % 3]);
    }
    const cols = ['#ff5fa2', '#ff8a3d', '#ffd23f', '#ffffff', '#e8458b', '#ff6b6b'];
    for (let x = x0 + r() * 30; x < x1; x += 34 + r() * 40) A.sunflowerSmall(gg, R(x), R(y - 6 - r() * 16), 0.7 + r() * 0.5, cols[Math.floor(r() * cols.length)]);
    return gg;
  };

  // =====================================================================
  //  建筑 / 道具
  // =====================================================================
  /** 边疆小学校舍：白粉墙、灰瓦坡顶、蓝窗 → {g, door:[x,y], windows:[[x,y,w,h]...]} */
  A.school = function (parent, x, y, s = 1, opt = {}) {
    const root = g(parent, { transform: `translate(${x} ${y}) scale(${s})` });
    const w = opt.w || 900, h = opt.h || 260;
    const roofC = opt.roof || '#6a5a52';
    const wins = [];
    let winStr = '';
    const nw = opt.nw || 4;
    for (let i = 0; i < nw; i++) {
      const wx = -w / 2 + 90 + i * ((w - 180) / (nw - 1)) - 55;
      if (i === Math.floor(nw / 2) && opt.door !== false) continue;
      wins.push([wx, -h + 70, 110, 100]);
      winStr += `<rect x="${wx - 6}" y="${-h + 64}" width="122" height="112" rx="6" fill="#e9e1d0"/>
        <rect x="${wx}" y="${-h + 70}" width="110" height="100" fill="${lg([[0, '#9fd3ef'], [1, '#5f9fca']])}"/>
        <path d="M ${wx + 55} ${-h + 70} L ${wx + 55} ${-h + 170} M ${wx} ${-h + 120} L ${wx + 110} ${-h + 120}" stroke="#3c78a8" stroke-width="6"/>
        <path d="M ${wx + 10} ${-h + 80} L ${wx + 40} ${-h + 80} L ${wx + 14} ${-h + 110} Z" fill="#fff" opacity=".35"/>`;
    }
    const dx = 0;
    root.innerHTML = `
      <rect x="${-w / 2 - 10}" y="-18" width="${w + 20}" height="22" fill="#b9ab96"/>
      <rect x="${-w / 2}" y="${-h}" width="${w}" height="${h - 14}" fill="${opt.wall || '#fbf7ee'}"/>
      <rect x="${-w / 2}" y="${-h}" width="${w}" height="26" fill="#000" opacity=".08"/>
      <rect x="${-w / 2}" y="-60" width="${w}" height="46" fill="#d9cbb0"/>
      ${winStr}
      ${opt.door !== false ? `<rect x="${dx - 62}" y="${-h + 60}" width="124" height="${h - 74}" rx="8" fill="#a8683a"/>
      <rect x="${dx - 52}" y="${-h + 70}" width="50" height="${h - 90}" fill="#c27c45"/><rect x="${dx + 2}" y="${-h + 70}" width="50" height="${h - 90}" fill="#b8723e"/>
      <circle cx="${dx - 10}" cy="${-h / 2 + 20}" r="5" fill="#f3c13a"/><circle cx="${dx + 10}" cy="${-h / 2 + 20}" r="5" fill="#f3c13a"/>` : ''}
      <path d="M ${-w / 2 - 70} ${-h + 6} L ${-w / 2 + 40} ${-h - 140} L ${w / 2 - 40} ${-h - 140} L ${w / 2 + 70} ${-h + 6} Z" fill="${roofC}"/>
      ${Array.from({ length: 12 }, (_, i) => { const yy = -h - 128 + i * 11.5; const k = (yy + h + 140) / 146; return `<path d="M ${R(-w / 2 + 40 - k * 110)} ${R(yy)} L ${R(w / 2 - 40 + k * 110)} ${R(yy)}" stroke="#4e423c" stroke-width="2" opacity=".55"/>`; }).join('')}
      <path d="M ${-w / 2 + 30} ${-h - 146} L ${w / 2 - 30} ${-h - 146}" stroke="#4e423c" stroke-width="12" stroke-linecap="round"/>
      <path d="M ${-w / 2 - 70} ${-h + 6} q -20 -4 -26 -26 M ${w / 2 + 70} ${-h + 6} q 20 -4 26 -26" stroke="${roofC}" stroke-width="12" fill="none" stroke-linecap="round"/>
      <rect x="${-w / 2 - 70}" y="${-h + 2}" width="${w + 140}" height="10" fill="#4e423c"/>`;
    return { g: root, w, h, wins, door: [0, 0] };
  };

  /** 五星红旗（飘动）+ 旗杆 → {g, update(t, raise 0..1)} */
  A.flag = function (parent, x, yBase, poleH = 620, fw = 270) {
    const root = g(parent, { transform: `translate(${x} ${yBase})` });
    root.innerHTML = `<ellipse cx="0" cy="4" rx="60" ry="14" fill="#000" opacity=".15"/>
      <rect x="-50" y="-16" width="100" height="20" rx="4" fill="#d8d0c0"/><rect x="-36" y="-30" width="72" height="16" rx="3" fill="#e8e2d6"/>
      <rect x="-5" y="${-poleH}" width="10" height="${poleH - 28}" fill="${lg([[0, '#f4f4f4'], [0.5, '#c9c9c9'], [1, '#8a8a8a']], 0, 0, 1, 0)}"/>
      <circle cx="0" cy="${-poleH - 6}" r="10" fill="#f3c13a"/>`;
    const fg = g(root);
    const fh = fw * 2 / 3, u = fw / 30;
    const cloth = el('path', { fill: '#de2910' }, fg);
    const shadeP = el('path', { fill: '#000', opacity: 0.12 }, fg);
    const starPath = (cx, cy, r, rot) => { let d = ''; for (let i = 0; i < 10; i++) { const a = rot + i * Math.PI / 5 - Math.PI / 2; const rr = i % 2 ? r * 0.382 : r; d += (i ? 'L' : 'M') + R(cx + Math.cos(a) * rr) + ' ' + R(cy + Math.sin(a) * rr); } return d + 'Z'; };
    const starsDef = [[5, 5, 3, 0]].concat([[10, 2], [12, 4], [12, 7], [10, 9]].map(([sx, sy]) => [sx, sy, 1, Math.atan2(5 - sy, 5 - sx) + Math.PI / 2 + Math.PI]));
    const stars = starsDef.map(() => el('path', { fill: '#ffde00' }, fg));
    return {
      g: root,
      update(t, raise = 1) {
        const top = -poleH + 8 + (1 - raise) * (poleH - fh - 60);
        const disp = (xx, tt) => Math.sin(xx / fw * 5 - tt * 5.5) * (xx / fw) * 14;
        let d = '', d2 = '';
        const N = 16;
        for (let i = 0; i <= N; i++) { const xx = i / N * fw; d += (i ? 'L' : 'M') + R(5 + xx) + ' ' + R(top + disp(xx, t)); }
        for (let i = N; i >= 0; i--) { const xx = i / N * fw; d += 'L' + R(5 + xx) + ' ' + R(top + fh + disp(xx, t) * 1.1); }
        cloth.setAttribute('d', d + 'Z');
        for (let i = 0; i <= N; i++) { const xx = i / N * fw; const sh = Math.max(0, Math.cos(xx / fw * 5 - t * 5.5)) * (xx / fw); d2 += (i ? 'L' : 'M') + R(5 + xx) + ' ' + R(top + disp(xx, t)); }
        shadeP.setAttribute('d', '');
        starsDef.forEach(([sx, sy, sr, rot], i) => {
          const xx = sx * u; stars[i].setAttribute('d', starPath(5 + xx, top + sy * u + disp(xx, t), sr * u, rot));
        });
      },
    };
  };

  /** 音符 */
  A.note = function (parent, color = '#ffd45c', kind = 0) {
    const n = g(parent);
    n.innerHTML = kind % 2 === 0
      ? `<ellipse cx="0" cy="0" rx="13" ry="10" fill="${color}" transform="rotate(-20)"/><path d="M 11 -4 L 11 -52 Q 24 -44 30 -30" stroke="${color}" stroke-width="5" fill="none" stroke-linecap="round"/>`
      : `<ellipse cx="0" cy="0" rx="12" ry="9" fill="${color}" transform="rotate(-20)"/><ellipse cx="34" cy="-8" rx="12" ry="9" fill="${color}" transform="rotate(-20 34 -8)"/><path d="M 10 -4 L 10 -50 L 44 -58 L 44 -12" stroke="${color}" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    return n;
  };
  /** 四角星闪光 */
  A.sparkle = function (parent, color = '#fff6c0') {
    const s = g(parent);
    s.innerHTML = `<path d="M 0 -24 Q 3 -3 24 0 Q 3 3 0 24 Q -3 3 -24 0 Q -3 -3 0 -24 Z" fill="${color}"/><circle r="5" fill="#fff"/>`;
    return s;
  };
  A.heart = function (parent, color = '#ff6b8a') {
    const h = g(parent);
    h.innerHTML = `<path d="M 0 10 C -30 -10 -20 -36 0 -22 C 20 -36 30 -10 0 10 Z" fill="${color}"/><ellipse cx="-9" cy="-18" rx="5" ry="3" fill="#fff" opacity=".6"/>`;
    return h;
  };
  /** 文字标签气泡（文字只用课文里的词）*/
  A.tag = function (parent, text, color = '#e8574a') {
    const t = g(parent);
    const w = text.length * 46 + 40;
    t.innerHTML = `<rect x="${-w / 2}" y="-34" width="${w}" height="64" rx="32" fill="${color}" stroke="#fff" stroke-width="5"/>
      <path d="M -10 28 L 0 44 L 10 28 Z" fill="${color}"/>
      <text x="0" y="12" text-anchor="middle" class="tag" fill="#fff">${text}</text>`;
    return t;
  };

  /** 放置并淡入/缩放一个元素 */
  A.place = (e, x, y, s = 1, o = 1, rot = 0) => { tf(e, `translate(${R(x)} ${R(y)}) rotate(${R(rot)}) scale(${R(Math.max(s, 0.0001), 3)})`); op(e, o); };

  window.A = A;
})();
