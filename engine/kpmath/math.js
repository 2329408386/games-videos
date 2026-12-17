/* 数学知识点动画：一个 beat = 若干对象 + 按台词逐字时刻触发的步骤。
 * window.load(beat) 载入，window.seek(t) 渲染 beat 内任意时刻（纯函数，逐帧截图可复现）。
 * beat = {dur, header, lines:[{who,start,end}], objs:[{id,type,...}], steps:[{t,do,obj,...}]}（时刻由 build_kpmath 算好）
 *
 * 对象 type：
 *   pie   圆/披萨  x y r n cuts(度数,从正上方顺时针) fill:plain|pizza
 *   rect  正方形/长条 x y w h rows cols | parts:[[x0,y0,x1,y1],…](0..1 单位坐标，用于不平均分)
 *   frac  分数 x y size num den labels:{num,line,den}  build:true 时三部分初始隐藏，用 draw 步骤逐个写出
 *   text  文字 x y size text color bg
 *   mark  对错号 x y size kind:ok|no
 *   board 木牌 x y w title lines:[…]
 *   arrow 箭头 x1 y1 x2 y2
 *   math  多行算式 lines fs lh align build（行内标记 [r]红[/] [b]蓝[/] [g]绿[/] [o]橙[/] [u]红下划线[/]；l0.. 逐行出现，t0.. 换文字）
 *         六上起行内分数：{3/4} 画成上下叠的分数（可整体上色 [r]{3/10}[/]），行距 lh 设 ≥ fs×2
 *   solid 立体图形 kind:cube|cuboid|cylinder|sphere size color（hf_top/hf_front/hf_side 高亮面；圆柱 hr=高/直径，默认 1.1）
 *   eye   观察者眼睛+视线 dir(度,0右90下) len label（k 视线伸出）
 *   vmul  竖式乘法 a b res carries{列:数} bshift（r0.. 写积的位、c1.. 进位、h0.. 高亮多位数某位、line 横线）
 *         五上起 vmul/lmul 的 a b res、vdiv 的 a q 可带小数点（"2.35"，末位对齐、点不占列）：rd 积的小数点、qd 商的小数点；vdiv padA 被除数末尾补的 0 个数（橙色，za 出现）
 *   ruler 直尺 cm u obj{len,color,label,off} hmAt（objk ptr hm zoom edge mmi off）
 *   geo   线 kind:segment|ray|line x1 y1 x2 y2 label（k 画出、ext 无限延伸）
 *   angle 角 rot deg len right autoRight labels（e1 e2 vk arc lab fill，deg/len/rot 可动画）
 *   tri   三角尺 size rot
 *   boxes 数字格 text cw groups[[起,止,标签,色]]（g0.. 分组、d0.. 高亮格）
 *   items 一组物体 n cols kind:apple|star|ball|candy|tree gap size group color(ball/tree 的颜色)（gk 分组框、s0.. 涂色、dim 其余变淡）
 *   boat  船 load w loadColor mkAt（sink 下沉、mk 吃水线、lk 货物出现、load 换货物文字）
 *   protractor 量角器 R rot（ray rk 射线、dot dk 定点、hl hk 读数圈、cen 中心、base 0刻度线；内圈橙色 0 在右，外圈蓝色 0 在左）
 *   bars  条形统计图 w h cats series[{name,color,vals}] max step unit xname title build（ax 轴、g0.. 直条长出、v 数据、leg 图例、hl0.. 高亮）
 *   table 表格 rows cw rh fs head color build（l0.. 行出现、h0.. 行高亮、c{i}_{j} 格高亮、t{i}_{j} 换字）
 *   poly  多边形 pts pts2 labels right sides hline hlab fill（k 描边、mt 变形、e0.. 边高亮、hk 高、sl 边名、lab 字母）
 *   lmul  乘两位数竖式 a b rows[{t,shift,note}] res（p0.. 部分积、n0.. 注释、line line2、r 积、ha{k}/hb{k} 高亮数位）
 *   vadd  小数加减竖式（小数点对齐）a b res op padA padB carries strike（r{k} 结果各列、rd 结果小数点、c{k} 进位/退位点、za zb 补的0、st 划去末尾0、dp 小数点对齐线、ha{k}/hb{k}）
 *   cubes 小正方体搭的立体 cells[[列,前后,层]] u color（hf_front/hf_top/hf_side 高亮从前/上/侧面看到的面）
 *   grid  方格纸 cols rows u cells[[列,行,色]] axis{x|y} dots[[x,y,字母]]（ck 涂色格、ax 对称轴、dk 点）；原点左上角，可叠 poly（坐标=格数×u）
 *   vdiv  除法竖式 a b q rem qoff rows[{t,col,line,down,color}]（q{k} 商、r{i} 行、L{i} 横线、d{i} 落下箭头、ha{k} hb 高亮、qr 余数尾巴）
 *   compass 方向盘 r labels（默认 北东南西=上右下左）（l0..l3 字出现、h0..h3 高亮、needle 指针角度、nk 指针出现）
 *   clock 钟面 r h m label inner（h m 可动画；inner:true 内圈红色 13–0）
 *         二下起：sec 秒针（属性 sec 0..60 可动画、sk 出现）；hl:[起分,止分] + hk 0..1 涂出一段刻度（1 大格/1 小格）
 *   一年级/五下/六下新增（2026-12-13）：
 *   split 分合图 top parts[] w h up（k 分叉线、p{i} 部分出现、t{i} 换字、tk 上面的数）
 *   counter 计数器 cols vals labels u（v{i} 珠子数、hc{i} 高亮杆）
 *   cylnet 圆柱侧面展开 r h slant（k 展开成长方形/平行四边形、caps 两个底面、lab 标长=底面周长 宽=高）
 *   tank 水槽/量杯 w h lv unit marks obj{kind:stone|cube,size} hlFrom（lv 水位、ok 物体放入、hl 高亮升高的水）
 *   balance 天平 w left right（tilt -1..1 倾斜，left/right 盘上文字可换）
 *   plot 坐标图 w h xmax ymax xstep ystep xname yname pts line:lin|curve inv:k(反比例精确曲线) dash（g0 坐标轴、p{i} 描点、k 连线）
 *   solid kind:cone 圆锥（hk 显示高）；items kind:stick 小棒 / bundle 一捆十根 / coin 硬币 / note 纸币（label 面值文字）
 *   abacus 算盘 cols vals labels u showVal（v{i} 第 i 档的数、nm 标出框梁档上珠下珠、hc{i} 高亮档、sv 档上方数字）
 *   circcut 圆切拼成近似长方形 r n（cut 分割线、k 0..1 变形、lab 标长≈πr 宽=r；top/side 改标注文字）
 *   numline 数轴 from to step u label pts[{v,label,color}] jumps[{a,b,label,color}]（k 画出、p{i} 点、j{i} 弧线箭头、h0 圈出 0、hn/hp 负/正半轴涂色）
 *   任何对象：spin 旋转角度（绕 x,y；angle/tri/protractor 自己的 rot 不同）、sx 水平缩放（-1 镜像，对折动画）；items kind 另有 pinwheel 风车
 *   bars 另有 horiz:true 横向、from:60 折断线、series[].hatch 斜线条纹、titleBelow 标题写在图下方；items kind 另有 chick 鸡 / bunny 兔（lift 0..1 抬脚：鸡抬一只、兔抬两只）
 * 对象上直接写的数字属性（如 angle 的 e1、geo 的 k/ext）就是初值；pulse 对任何对象都有效。
 * 属性用 {do:"set",obj,prop,v,dur} 动画（数字补间，字符串立即换）。
 * 步骤 do：show hide split shade unshade pulse sep move draw set text
 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const E = {
    lin: k => k,
    out: k => 1 - Math.pow(1 - k, 3),
    inOut: k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
    back: k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); },
  };
  const C = { shade: '#ff8a3d', ink: '#4a3222', paper: '#ffffff', yy: '#ffb703', md: '#4dabf7', red: '#e03131', green: '#2f9e44' };
  const FONT = 'font-family="Noto Sans CJK SC, sans-serif" font-weight="900"';
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  let B = null, TR = {};

  function rng(seed) {
    let a = seed >>> 0;
    return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  }

  // ---------------- 轨道：每个对象每个属性一串变化 ----------------
  function push(id, prop, t, v, dur = 0, from, e) {
    ((TR[id] = TR[id] || {})[prop] = TR[id][prop] || []).push({ t, v, dur, from, e });
  }
  function val(o, prop, t) {
    let v = o.init[prop];
    const list = (TR[o.id] || {})[prop];
    if (!list) return v;
    for (const c of list) {
      if (c.t > t) break;
      const from = c.from !== undefined ? c.from : v;
      if (typeof c.v === 'number' && typeof from === 'number' && c.dur > 0)
        v = lerp(from, c.v, E[c.e || 'inOut'](clamp((t - c.t) / c.dur)));
      else v = c.v;
    }
    return v;
  }
  function props(o, t) {
    const P = {};
    const keys = new Set([...Object.keys(o.init), ...Object.keys(TR[o.id] || {})]);
    for (const k of keys) P[k] = val(o, k, t);
    return P;
  }

  function expand(s) {
    const t = s.t, id = s.obj, parts = s.parts || [];
    switch (s.do) {
      case 'show': push(id, 'op', t, 1, s.dur || 0.45, 0); push(id, 'pop', t, 1, (s.dur || 0.45) + 0.15, 0, 'back'); break;
      case 'hide': push(id, 'op', t, 0, s.dur || 0.35); break;
      case 'split':
        push(id, 'n', t, s.n ?? null); push(id, 'cuts', t, s.cuts ?? null);
        push(id, 'rows', t, s.rows ?? null); push(id, 'cols', t, s.cols ?? null); push(id, 'parts', t, s.parts ?? null);
        push(id, 'cutk', t, 1, s.dur || 0.8, 0, 'out'); break;
      case 'shade': for (const i of parts) { push(id, 's' + i, t, 1, s.dur || 0.5); if (s.color) push(id, 'c' + i, t, s.color); } break;
      case 'unshade': for (const i of (s.parts || [...Array(16).keys()])) push(id, 's' + i, t, 0, s.dur || 0.4); break;
      case 'pulse':
        for (const i of (s.parts && s.parts.length ? s.parts.map(i => 'p' + i) : ['p'])) {
          push(id, i, t, 1, 0.25, undefined, 'out'); push(id, i, t + (s.hold || 0.9), 0, 0.45);
        } break;
      case 'sep': push(id, 'sep', t, s.v, s.dur || 0.6); break;
      case 'move': for (const k of ['x', 'y', 's']) if (s[k] !== undefined) push(id, k, t, s[k], s.dur || 0.8); break;
      case 'draw': push(id, s.part, t, 1, s.dur || 0.5, 0, 'out'); break;
      case 'undraw': push(id, s.part, t, 0, s.dur || 0.3); break;
      case 'text': push(id, 'text', t, s.text); push(id, 'pop', t, 1, 0.45, 0.6, 'back'); break;
      case 'set': push(id, s.prop, t, s.v, s.dur || 0); break;
      default: console.error('未知步骤', s.do);
    }
  }

  // ---------------- 图形 ----------------
  const pt = (r, a) => [r * Math.sin(a * Math.PI / 180), -r * Math.cos(a * Math.PI / 180)];
  function sector(r, a0, a1) {
    const [x0, y0] = pt(r, a0), [x1, y1] = pt(r, a1);
    return `M0,0 L${x0.toFixed(2)},${y0.toFixed(2)} A${r},${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(2)},${y1.toFixed(2)} Z`;
  }
  function arc(r, a0, a1) {
    const [x0, y0] = pt(r, a0), [x1, y1] = pt(r, a1);
    return `M${x0.toFixed(2)},${y0.toFixed(2)} A${r},${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(2)},${y1.toFixed(2)}`;
  }

  function pizzaPattern(o) {
    const r = o.r, R = rng(o.seed || 7);
    let s = `<pattern id="pz_${o.id}" patternUnits="userSpaceOnUse" x="${-r}" y="${-r}" width="${2 * r}" height="${2 * r}"><g transform="translate(${r},${r})">`;
    s += `<circle r="${r}" fill="#d9893a"/><circle r="${r * 0.97}" fill="#e9a04c"/><circle r="${r * 0.86}" fill="#c9442b"/><circle r="${r * 0.83}" fill="#ffcc4d"/>`;
    for (let i = 0; i < 26; i++) { const a = R() * 360, d = Math.sqrt(R()) * r * 0.75, [x, y] = pt(d, a); s += `<ellipse cx="${x}" cy="${y}" rx="${r * (0.05 + R() * 0.06)}" ry="${r * (0.03 + R() * 0.04)}" fill="#ffe28a" opacity="0.9"/>`; }
    for (let i = 0; i < 11; i++) { const a = i * 360 / 11 + R() * 18, d = (i % 2 ? 0.58 : 0.32) * r + R() * r * 0.1, [x, y] = pt(d, a); s += `<circle cx="${x}" cy="${y}" r="${r * 0.1}" fill="#b8322a"/><circle cx="${x - r * 0.02}" cy="${y - r * 0.02}" r="${r * 0.065}" fill="#d9483b"/>`; }
    for (let i = 0; i < 9; i++) { const a = R() * 360, d = (0.2 + R() * 0.55) * r, [x, y] = pt(d, a); s += `<ellipse cx="${x}" cy="${y}" rx="${r * 0.045}" ry="${r * 0.022}" fill="#3f8f3a" transform="rotate(${R() * 180} ${x} ${y})"/>`; }
    return s + `</g></pattern>`;
  }

  function pieBounds(P) {
    if (P.cuts) return P.cuts.slice();
    const n = P.n || 1;
    return [...Array(n).keys()].map(i => i * 360 / n);
  }
  function drawPie(o, P) {
    const r = o.r, pizza = o.fill === 'pizza', b = pieBounds(P), m = b.length, ck = P.cutk ?? 1;
    let s = '', maxS = 0;
    for (let i = 0; i < m; i++) maxS = Math.max(maxS, P['s' + i] || 0);
    for (let i = 0; i < m; i++) {
      const a0 = b[i], a1 = i + 1 < m ? b[i + 1] : b[0] + 360, mid = (a0 + a1) / 2;
      const off = (P.sep || 0) + 26 * (P['p' + i] || 0) + (m > 1 ? 0 : 0);
      const [dx, dy] = pt(off, mid);
      const shape = m === 1 ? `<circle r="${r}" ` : `<path d="${sector(r, a0, a1)}" `;
      const sh = P['s' + i] || 0, col = P['c' + i] || C.shade;
      s += `<g transform="translate(${dx.toFixed(2)},${dy.toFixed(2)})">`;
      s += shape + `fill="${pizza ? `url(#pz_${o.id})` : C.paper}"/>`;
      if (sh > 0) s += shape + (pizza ? `fill="${col}" fill-opacity="${0.42 * sh}" stroke="#ff6a00" stroke-width="12" stroke-opacity="${sh}" stroke-linejoin="round"/>`
                                       : `fill="${col}" fill-opacity="${sh}"/>`);
      if (pizza && maxS > 0 && sh < 1) s += shape + `fill="#fff8ec" fill-opacity="${(0.55 * maxS * (1 - sh)).toFixed(3)}"/>`;
      if (!pizza) s += m === 1 ? `<circle r="${r}" fill="none" stroke="${C.ink}" stroke-width="7"/>` : `<path d="${arc(r, a0, a1)}" fill="none" stroke="${C.ink}" stroke-width="7"/>`;
      if (m > 1 && ck > 0) for (const a of [a0, a1]) {
        const [x, y] = pt(r * ck, a);
        s += `<line x1="0" y1="0" x2="${x.toFixed(2)}" y2="${y.toFixed(2)}" stroke="${pizza ? '#fff8ec' : C.ink}" stroke-width="${pizza ? 9 : 6}" stroke-linecap="round"/>`;
      }
      s += `</g>`;
    }
    if (P.p > 0) s += `<circle r="${r + 18}" fill="none" stroke="${C.red}" stroke-width="10" opacity="${P.p}"/>`;
    return s;
  }

  function rectParts(P) {
    if (P.parts) return P.parts;
    const rows = P.rows || 1, cols = P.cols || 1, out = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) out.push([i / cols, j / rows, (i + 1) / cols, (j + 1) / rows]);
    return out;
  }
  function drawRect(o, P) {
    const w = o.w, h = o.h, ps = rectParts(P), ck = P.cutk ?? 1;
    let s = `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="${C.paper}"/>`;
    ps.forEach((q, i) => {
      const x0 = -w / 2 + q[0] * w, y0 = -h / 2 + q[1] * h, pw = (q[2] - q[0]) * w, ph = (q[3] - q[1]) * h;
      const cx = x0 + pw / 2, cy = y0 + ph / 2, p = P['p' + i] || 0, sep = P.sep || 0;
      const dx = sep * Math.sign(Math.round(cx)), dy = sep * Math.sign(Math.round(cy));
      const sh = P['s' + i] || 0, col = P['c' + i] || C.shade, per = 2 * (pw + ph);
      s += `<g transform="translate(${cx + dx},${cy + dy}) scale(${1 + 0.07 * p})">`;
      if (sh > 0) s += `<rect x="${-pw / 2}" y="${-ph / 2}" width="${pw}" height="${ph}" fill="${col}" fill-opacity="${sh}"/>`;
      s += `<rect x="${-pw / 2}" y="${-ph / 2}" width="${pw}" height="${ph}" fill="none" stroke="${C.ink}" stroke-width="6" stroke-dasharray="${per}" stroke-dashoffset="${per * (1 - ck)}"/>`;
      if (p > 0) s += `<rect x="${-pw / 2 - 8}" y="${-ph / 2 - 8}" width="${pw + 16}" height="${ph + 16}" fill="none" stroke="${C.red}" stroke-width="8" opacity="${p}"/>`;
      s += `</g>`;
    });
    s += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="none" stroke="${C.ink}" stroke-width="8" opacity="${(P.sep || 0) > 2 ? 0 : 1}"/>`;
    return s;
  }

  function drawFrac(o, P) {
    const z = o.size || 150, lw = z * 0.95 * Math.max(String(o.num).length, String(o.den).length, 1) ** 0.5;
    const col = o.color || C.ink, hl = c => c > 0 ? C.red : col;
    let s = '';
    const L = P.line ?? 1, D = P.den ?? 1, N = P.num ?? 1;
    if (L > 0) s += `<line x1="${-lw / 2 * L}" y1="0" x2="${lw / 2 * L}" y2="0" stroke="${(P.hl_line || 0) > 0.5 ? C.red : col}" stroke-width="${z * 0.085}" stroke-linecap="round"/>`;
    if (D > 0) s += `<text x="0" y="${z * 0.62}" font-size="${z}" ${FONT} text-anchor="middle" dominant-baseline="central" fill="${(P.hl_den || 0) > 0.5 ? C.red : col}" opacity="${D}" transform="translate(0,${(1 - D) * 30})">${esc(o.den)}</text>`;
    if (N > 0) s += `<text x="0" y="${-z * 0.62}" font-size="${z}" ${FONT} text-anchor="middle" dominant-baseline="central" fill="${(P.hl_num || 0) > 0.5 ? C.red : col}" opacity="${N}" transform="translate(0,${-(1 - N) * 30})">${esc(o.num)}</text>`;
    const labs = o.labels || {};
    const side = o.labelSide === 'left' ? -1 : 1;
    for (const [k, y] of [['num', -z * 0.62], ['line', 0], ['den', z * 0.62]]) {
      const v = P['lab_' + k] || 0;
      if (!labs[k] || v <= 0) continue;
      const x0 = side * (lw / 2 + 24), x1 = side * (lw / 2 + 110), fs = 56, tw = labs[k].length * fs + 40;
      const bx = side > 0 ? x1 : x1 - tw;
      s += `<g opacity="${v}" transform="translate(${side * (1 - v) * 40},0)">`;
      s += `<line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="${C.red}" stroke-width="6"/><path d="M${x0},${y} l${side * 22},-14 v28 z" fill="${C.red}"/>`;
      s += `<rect x="${bx}" y="${y - 44}" width="${tw}" height="88" rx="44" fill="${C.red}"/>`;
      s += `<text x="${bx + tw / 2}" y="${y + 2}" font-size="${fs}" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${esc(labs[k])}</text></g>`;
    }
    return s;
  }

  function drawText(o, P) {
    const z = o.size || 64, txt = P.text ?? o.text;
    let s = '';
    if (o.bg) {
      const w = [...String(txt)].reduce((a, c) => a + (c.charCodeAt(0) > 255 ? z : z * 0.6), 0) + z * 1.1;
      s += `<rect x="${-w / 2}" y="${-z * 0.85}" width="${w}" height="${z * 1.7}" rx="${z * 0.85}" fill="${o.bg}"/>`;
    }
    return s + `<text x="0" y="0" font-size="${z}" ${FONT} text-anchor="middle" dominant-baseline="central" fill="${o.color || C.ink}"${o.stroke ? ` stroke="${o.stroke}" stroke-width="${z * 0.12}" paint-order="stroke"` : ''}>${esc(txt)}</text>`;
  }

  function drawMark(o, P) {
    const z = o.size || 200;
    if (o.kind === 'no') return `<g stroke="${C.red}" stroke-width="${z * 0.16}" stroke-linecap="round"><line x1="${-z / 2}" y1="${-z / 2}" x2="${z / 2}" y2="${z / 2}"/><line x1="${z / 2}" y1="${-z / 2}" x2="${-z / 2}" y2="${z / 2}"/></g>`;
    return `<path d="M${-z * 0.5},${0} L${-z * 0.12},${z * 0.38} L${z * 0.55},${-z * 0.42}" fill="none" stroke="${C.green}" stroke-width="${z * 0.16}" stroke-linecap="round" stroke-linejoin="round"/>`;
  }

  function drawBoard(o, P) {
    const w = o.w || 900, lh = o.lh || 96, fs = o.fs || 60, n = o.lines.length, h = n * lh + 120 + (o.title ? 70 : 0);
    let s = `<g filter="url(#sh)"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="46" fill="#b9772f"/>`;
    s += `<rect x="${-w / 2 + 18}" y="${-h / 2 + 18}" width="${w - 36}" height="${h - 36}" rx="32" fill="#fff6e3" stroke="#f0d9ae" stroke-width="4"/></g>`;
    let y = -h / 2 + 60;
    if (o.title) {
      const tw = o.title.length * 46 + 60;
      s += `<rect x="${-tw / 2}" y="${y - 6}" width="${tw}" height="68" rx="34" fill="#e8590c"/><text x="0" y="${y + 28}" font-size="44" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${esc(o.title)}</text>`;
      y += 90;
    }
    o.lines.forEach((ln, i) => {
      const k = P['l' + i] ?? 1;
      s += `<text x="0" y="${y + lh / 2 + i * lh}" font-size="${fs}" ${FONT} fill="#4a2a0c" text-anchor="middle" dominant-baseline="central" opacity="${k}">${esc(ln)}</text>`;
    });
    return s;
  }

  function drawArrow(o, P) {
    const k = P.k ?? 1, x2 = lerp(o.x1, o.x2, k), y2 = lerp(o.y1, o.y2, k), a = Math.atan2(o.y2 - o.y1, o.x2 - o.x1);
    const hx = Math.cos(a), hy = Math.sin(a), col = o.color || C.red;
    return `<line x1="${o.x1}" y1="${o.y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="10" stroke-linecap="round"/>` +
      `<path d="M${x2 + hx * 14},${y2 + hy * 14} L${x2 - hx * 30 - hy * 22},${y2 - hy * 30 + hx * 22} L${x2 - hx * 30 + hy * 22},${y2 - hy * 30 - hx * 22} Z" fill="${col}"/>`;
  }

  // ---------------- 扩展组件（三上数学） ----------------
  // 行内标记：[r]红[/] [b]蓝[/] [g]绿[/] [u]红下划线[/] [o]橙[/]
  function rich(str, base) {
    const COLS = { r: C.red, b: '#1c7ed6', g: C.green, o: '#e8590c' };
    let out = '', i = 0;
    const re = /\[(r|b|g|u|o)\]([\s\S]*?)\[\/\]/g;
    let m;
    while ((m = re.exec(str))) {
      out += esc(str.slice(i, m.index));
      const k = m[1];
      out += k === 'u' ? `<tspan fill="${C.red}" text-decoration="underline">${esc(m[2])}</tspan>` : `<tspan fill="${COLS[k]}">${esc(m[2])}</tspan>`;
      i = m.index + m[0].length;
    }
    return out + esc(str.slice(i));
  }

  // math：多行算式/文字（脱式计算、口诀）。lines:[…]（可用行内标记），fs 字号，lh 行距，align: middle|left
  // build:true 时各行初始隐藏，用 {do:"set",prop:"l2",v:1,dur:0.4} 逐行出现；{do:"set",prop:"t1",v:"新文字"} 换掉某行
  function drawMath(o, P) {
    const fs = o.fs || 72, lh = o.lh || fs * 1.45, n = o.lines.length, anchor = o.align === 'left' ? 'start' : 'middle';
    let s = '';
    o.lines.forEach((ln, i) => {
      const k = P['l' + i] ?? 1, txt = P['t' + i] ?? ln;
      if (k <= 0) return;
      const y = (i - (n - 1) / 2) * lh;
      if (FRAC_RE.test(txt)) { s += `<g opacity="${k}" transform="translate(${(1 - k) * 30},0)">${fracLine(txt, fs, y, o.align === 'left', o.color || C.ink)}</g>`; return; }
      s += `<text x="0" y="${y}" font-size="${fs}" ${FONT} fill="${o.color || C.ink}" text-anchor="${anchor}" dominant-baseline="central" opacity="${k}" transform="translate(${(1 - k) * 30},0)">${rich(txt)}</text>`;
    });
    return s;
  }

  // 行内分数：math 的行里写 {3/4}（可带色 [r]{3/10}[/]）画成上下叠的分数；整行按实际字宽排版（行距 lh 建议 ≥ fs×2）
  const FRAC_RE = /\{[^{}\/]+\/[^{}]+\}/;
  let MEAS = null;
  function textW(t, fs) {
    if (!t) return 0;
    if (!MEAS) {
      const sv = document.createElementNS(NS, 'svg'); sv.setAttribute('style', 'position:absolute;left:-9999px;top:0;visibility:hidden');
      MEAS = document.createElementNS(NS, 'text'); MEAS.setAttribute('font-family', 'Noto Sans CJK SC, sans-serif'); MEAS.setAttribute('font-weight', '900');
      MEAS.setAttribute('style', 'white-space:pre'); sv.appendChild(MEAS); document.body.appendChild(sv);
    }
    MEAS.setAttribute('font-size', fs); MEAS.textContent = t;
    return MEAS.getComputedTextLength();
  }
  function fracLine(txt, fs, y, left, col) {
    const COLS = { r: C.red, b: '#1c7ed6', g: C.green, o: '#e8590c' };
    // [r]{1/3} πr²h[/]：颜色标签包住分数后面的文字 → 拆成 [r]{1/3}[/][r] πr²h[/]
    txt = txt.replace(/\[(r|b|g|o)\](\{[^{}\/]+\/[^{}]+\})(?!\[\/\])/g, '[$1]$2[/][$1]').replace(/\[(r|b|g|o)\]\[\/\]/g, '');
    const re = /(?:\[(r|b|g|o)\])?\{([^{}\/]+)\/([^{}]+)\}(?:\[\/\])?/g, toks = [];
    let i = 0, m;
    while ((m = re.exec(txt))) { if (m.index > i) toks.push({ s: txt.slice(i, m.index) }); toks.push({ a: m[2], b: m[3], c: COLS[m[1]] || col }); i = re.lastIndex; }
    if (i < txt.length) toks.push({ s: txt.slice(i) });
    const fz = fs * 0.78, strip = t => t.replace(/\[(?:\/|[rbguo])\]/g, '');
    toks.forEach(t => { t.w = t.s !== undefined ? textW(strip(t.s), fs) : Math.max(textW(t.a, fz), textW(t.b, fz)) + fs * 0.34; });
    let x = left ? 0 : -toks.reduce((a, t) => a + t.w, 0) / 2, s = '';
    for (const t of toks) {
      if (t.s !== undefined) s += `<text x="${x.toFixed(1)}" y="${y}" font-size="${fs}" ${FONT} fill="${col}" text-anchor="start" dominant-baseline="central" style="white-space:pre">${rich(t.s)}</text>`;
      else {
        const cx = x + t.w / 2, hw = t.w / 2 - fs * 0.1;
        s += `<text x="${cx.toFixed(1)}" y="${(y - fs * 0.5).toFixed(1)}" font-size="${fz}" ${FONT} fill="${t.c}" text-anchor="middle" dominant-baseline="central">${esc(t.a)}</text>` +
          `<line x1="${(cx - hw).toFixed(1)}" y1="${y}" x2="${(cx + hw).toFixed(1)}" y2="${y}" stroke="${t.c}" stroke-width="${Math.max(3, fs * 0.06).toFixed(1)}" stroke-linecap="round"/>` +
          `<text x="${cx.toFixed(1)}" y="${(y + fs * 0.52).toFixed(1)}" font-size="${fz}" ${FONT} fill="${t.c}" text-anchor="middle" dominant-baseline="central">${esc(t.b)}</text>`;
      }
      x += t.w;
    }
    return s;
  }

  // solid：立体图形 kind: cube|cylinder|sphere|cuboid，size，color；hf_top/hf_front/hf_side(0..1) 高亮某个面
  function drawSolid(o, P) {
    const z = o.size || 200, col = o.color || '#ff922b', d = z * 0.38, hl = '#ffe066';
    const face = (pts, fill, h) => `<polygon points="${pts.map(p => p.join(',')).join(' ')}" fill="${fill}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>` +
      (h > 0 ? `<polygon points="${pts.map(p => p.join(',')).join(' ')}" fill="${hl}" opacity="${0.85 * h}" stroke="${C.red}" stroke-width="${8 * h}" stroke-linejoin="round"/>` : '');
    if (o.kind === 'cube' || o.kind === 'cuboid') {
      const w = z * (o.kind === 'cuboid' ? 1.5 : 1), h = z;
      const x0 = -w / 2 - d / 2, y0 = -h / 2 + d / 2;
      return face([[x0, y0], [x0 + w, y0], [x0 + w + d, y0 - d], [x0 + d, y0 - d]], shadeCol(col, 1.25), P.hf_top || 0) +
        face([[x0 + w, y0], [x0 + w + d, y0 - d], [x0 + w + d, y0 + h - d], [x0 + w, y0 + h]], shadeCol(col, 0.8), P.hf_side || 0) +
        face([[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]], col, P.hf_front || 0);
    }
    if (o.kind === 'cylinder') {
      const r = z * 0.5, h = z * (o.hr || 1.1), e = r * 0.32;  // hr 高/直径
      let s = `<path d="M${-r},${-h / 2} L${-r},${h / 2} A${r},${e} 0 0 0 ${r},${h / 2} L${r},${-h / 2}" fill="${col}" stroke="${C.ink}" stroke-width="5"/>`;
      if ((P.hf_front || 0) > 0) s += `<path d="M${-r},${-h / 2} L${-r},${h / 2} A${r},${e} 0 0 0 ${r},${h / 2} L${r},${-h / 2} A${r},${e} 0 0 1 ${-r},${-h / 2}" fill="${hl}" opacity="${0.85 * P.hf_front}" stroke="${C.red}" stroke-width="${8 * P.hf_front}"/>`;
      s += `<ellipse cx="0" cy="${-h / 2}" rx="${r}" ry="${e}" fill="${shadeCol(col, 1.25)}" stroke="${C.ink}" stroke-width="5"/>`;
      if ((P.hf_top || 0) > 0) s += `<ellipse cx="0" cy="${-h / 2}" rx="${r}" ry="${e}" fill="${hl}" opacity="${0.85 * P.hf_top}" stroke="${C.red}" stroke-width="${8 * P.hf_top}"/>`;
      return s;
    }
    if (o.kind === 'cone') {  // 圆锥：底面直径 = size，hr 高/直径（默认 1.1）；属性 hk 0..1 显示高（虚线）
      const r = z * 0.5, h = z * (o.hr || 1.1), e = r * 0.32, top = -h / 2, b = h / 2;
      let c = `<path d="M${-r},${b} L0,${top} L${r},${b} A${r},${e} 0 0 1 ${-r},${b} Z" fill="${col}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`;
      c += `<path d="M${-r},${b} A${r},${e} 0 0 1 ${r},${b}" fill="none" stroke="${C.ink}" stroke-width="3" stroke-dasharray="10 8"/>`;
      if ((P.hf_front || 0) > 0) c += `<path d="M${-r},${b} L0,${top} L${r},${b} A${r},${e} 0 0 1 ${-r},${b} Z" fill="${hl}" opacity="${0.85 * P.hf_front}" stroke="${C.red}" stroke-width="${8 * P.hf_front}"/>`;
      if ((P.hf_top || 0) > 0) c += `<ellipse cx="0" cy="${b}" rx="${r}" ry="${e}" fill="${hl}" opacity="${0.85 * P.hf_top}" stroke="${C.red}" stroke-width="${8 * P.hf_top}"/>`;
      if ((P.hk || 0) > 0) c += `<g opacity="${P.hk}"><line x1="0" y1="${top}" x2="0" y2="${b}" stroke="${C.red}" stroke-width="5" stroke-dasharray="12 8"/><path d="M0,${b - 22} h22 v22" fill="none" stroke="${C.red}" stroke-width="4"/><circle cx="0" cy="${b}" r="6" fill="${C.red}"/></g>`;
      return c;
    }
    // sphere
    const r = z * 0.55, id = 'sg_' + o.id;
    return `<defs><radialGradient id="${id}" cx="0.35" cy="0.32" r="0.75"><stop offset="0" stop-color="#ffffff" stop-opacity="0.85"/><stop offset="0.25" stop-color="${col}"/><stop offset="1" stop-color="${shadeCol(col, 0.55)}"/></radialGradient></defs>` +
      `<circle r="${r}" fill="url(#${id})" stroke="${C.ink}" stroke-width="5"/>` + ((P.hf_front || 0) > 0 ? `<circle r="${r + 10}" fill="none" stroke="${C.red}" stroke-width="10" opacity="${P.hf_front}"/>` : '');
  }
  function shadeCol(hex, f) {
    const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map(v => Math.max(0, Math.min(255, Math.round(f > 1 ? v + (255 - v) * (f - 1) * 1.6 : v * f))));
    return '#' + c.map(v => v.toString(16).padStart(2, '0')).join('');
  }

  // eye：观察者的眼睛 + 视线箭头，dir 视线方向（度，0=向右，90=向下）
  function drawEye(o, P) {
    const z = o.size || 60, a = (o.dir || 0) * Math.PI / 180, L = o.len || 160, k = P.k ?? 1;
    const ex = Math.cos(a) * (z * 0.9 + L * k), ey = Math.sin(a) * (z * 0.9 + L * k);
    return `<line x1="${Math.cos(a) * z * 0.9}" y1="${Math.sin(a) * z * 0.9}" x2="${ex}" y2="${ey}" stroke="#1c7ed6" stroke-width="7" stroke-dasharray="16 12"/>` +
      `<path d="M${ex + Math.cos(a) * 18},${ey + Math.sin(a) * 18} l${-Math.cos(a) * 34 - Math.sin(a) * 18},${-Math.sin(a) * 34 + Math.cos(a) * 18} l${Math.sin(a) * 36},${-Math.cos(a) * 36} z" fill="#1c7ed6"/>` +
      `<path d="M${-z},0 Q0,${-z * 0.8} ${z},0 Q0,${z * 0.8} ${-z},0 Z" fill="#fff" stroke="${C.ink}" stroke-width="5"/>` +
      `<circle r="${z * 0.36}" fill="#1c7ed6"/><circle r="${z * 0.17}" fill="#111"/><circle cx="${z * 0.1}" cy="${-z * 0.1}" r="${z * 0.07}" fill="#fff"/>` +
      (o.label ? `<text x="0" y="${z * 1.1}" font-size="${o.fs || 40}" ${FONT} fill="#1c7ed6" text-anchor="middle" dominant-baseline="hanging">${esc(o.label)}</text>` : '');
  }

  // vmul：竖式乘法。a 多位数(字符串) b 一位数 res 积 carries:{"1":"1"}(列号从右数,0=个位) bshift(因数末尾0时一位数左移几列)
  // 步骤：{do:"set",prop:"r0",v:1,dur:.4} 写出积的第 k 位（从右数）；"c1" 写进位小数字；"h0" 高亮多位数第 k 位；"line" 横线
  // 小数：竖式里的数可以带小数点（"2.35"），按末位对齐排列，小数点画在两列之间、不占列；返回 [去掉点的数字串, 小数位数]
  const splitDot = t => { t = String(t); const i = t.indexOf('.'); return i < 0 ? [t, 0] : [t.slice(0, i) + t.slice(i + 1), t.length - i - 1]; };
  const dotAt = (X, f, y, fs, col, op = 1) => f > 0 && op > 0 ? `<circle cx="${((X(f - 1) + X(f)) / 2).toFixed(1)}" cy="${(y + fs * 0.36).toFixed(1)}" r="${(fs * 0.075).toFixed(1)}" fill="${col}" opacity="${op}"/>` : '';

  function drawVmul(o, P) {
    const cw = o.cw || 96, fs = o.fs || 110, [a, fa] = splitDot(o.a), [b, fb] = splitDot(o.b), [res, fr] = splitDot(o.res || '');
    const cols = Math.max(a.length, res.length, b.length + (o.bshift || 0) + 1) + 1;
    const X = k => (cols / 2 - 0.5 - k) * cw;  // 第 k 列（从右数）中心
    const row = (str, y, shift = 0, col = C.ink, pre = '') => {
      let s = dotAt(k => X(k + shift), pre === 'a' ? fa : pre === 'b' ? fb : 0, y, fs, col);
      [...str].reverse().forEach((ch, i) => {
        const k = i + shift, hk = P['h' + k] || 0;
        if (pre === 'a' && hk > 0) s += `<circle cx="${X(k)}" cy="${y}" r="${fs * 0.55}" fill="#ffe066" opacity="${hk}"/>`;
        s += `<text x="${X(k)}" y="${y}" font-size="${fs}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central">${esc(ch)}</text>`;
      });
      return s;
    };
    let s = row(a, -fs * 1.1, 0, C.ink, 'a') + row(b, 0, o.bshift || 0, C.ink, 'b');
    s += `<text x="${X(Math.max(a.length, b.length + (o.bshift || 0)))}" y="0" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">×</text>`;
    const lk = P.line ?? 1;
    s += `<line x1="${X(cols - 1) - cw * 0.4}" y1="${fs * 0.62}" x2="${X(cols - 1) - cw * 0.4 + (X(0) + cw * 0.5 - X(cols - 1) + cw * 0.4) * lk}" y2="${fs * 0.62}" stroke="${C.ink}" stroke-width="8" stroke-linecap="round"/>`;
    [...res].reverse().forEach((ch, k) => {
      const v = P['r' + k] ?? 0;
      if (v > 0) s += `<text x="${X(k)}" y="${fs * 1.25 + (1 - v) * 24}" font-size="${fs}" ${FONT} fill="#e8590c" text-anchor="middle" dominant-baseline="central" opacity="${v}">${esc(ch)}</text>`;
    });
    s += dotAt(X, fr, fs * 1.25, fs, C.red, P.rd ?? 0);  // 积的小数点（属性 rd）
    for (const k in (o.carries || {})) {
      const v = P['c' + k] ?? 0;
      if (v > 0) s += `<text x="${X(+k) + cw * 0.05}" y="${fs * 0.35}" font-size="${fs * 0.5}" ${FONT} fill="${C.red}" text-anchor="middle" dominant-baseline="central" opacity="${v}">${esc(o.carries[k])}</text>`;
    }
    return s;
  }


  // vdiv：除法竖式（我国写法：厂字形）。a 被除数 b 除数 q 商（与被除数右对齐；qoff 商末位向左偏几列）rem 余数（写在商后“……r”）
  // rows:[{t:"9", col:2, line:true, down:1}]：t 这一行的数，col 它末位所在列（从被除数右数，0=个位），line 下面画短横线，
  // down 从被除数第几列画一条落下来的虚线箭头。属性：q{k} 商各位（k 从右数）、r{i} 第 i 行、L{i} 横线、d{i} 落下箭头、
  // ha{k} 高亮被除数某位、qr 余数尾巴、hb 高亮除数。y 是被除数那一行。
  function drawVdiv(o, P) {
    const cw = o.cw || 92, fs = o.fs || 100, [a, fa] = splitDot(o.a), b = String(o.b), [q, fq] = splitDot(o.q || ''), n = a.length;
    const lh = fs * 1.08, X = k => (n / 2 - 0.5 - k) * cw;
    const ch = (t, x, y, col, op = 1, sz = fs) => `<text x="${x}" y="${y}" font-size="${sz}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central" opacity="${op}">${esc(t)}</text>`;
    let s = '';
    const xl = X(n - 1) - cw * 0.62, top = -fs * 0.66, bot = fs * 0.6;
    [...a].reverse().forEach((c, k) => {
      const h = P['ha' + k] || 0;
      if (h > 0) s += `<circle cx="${X(k)}" cy="0" r="${fs * 0.5}" fill="#ffe066" opacity="${h}"/>`;
      s += ch(c, X(k), 0, k < (o.padA || 0) ? '#e8590c' : C.ink, k < (o.padA || 0) ? (P.za ?? 0) : 1);
    });
    s += dotAt(X, fa, 0, fs, C.ink);
    const hb = P.hb || 0;
    [...b].reverse().forEach((c, k) => {
      const x = xl - cw * 0.55 - k * cw * 0.95;
      if (hb > 0) s += `<circle cx="${x}" cy="0" r="${fs * 0.5}" fill="#a5d8ff" opacity="${hb}"/>`;
      s += ch(c, x, 0, '#1971c2');
    });
    s += `<path d="M${xl - 6},${bot} Q${xl + cw * 0.16},${(top + bot) / 2} ${xl},${top} L${X(0) + cw * 0.6},${top}" fill="none" stroke="${C.ink}" stroke-width="7" stroke-linecap="round"/>`;
    const qo = o.qoff || 0, yq = -fs * 1.3;
    [...q].reverse().forEach((c, k) => { const v = P['q' + k] ?? 0; if (v > 0) s += ch(c, X(k + qo), yq + (1 - v) * 20, '#e8590c', v); });
    s += dotAt(k => X(k + qo), fq, yq, fs, C.red, P.qd ?? 0);  // 商的小数点（属性 qd，与被除数小数点对齐）
    if (o.rem !== undefined && (P.qr || 0) > 0) s += `<text x="${X(qo) + cw * 0.55}" y="${yq}" font-size="${fs * 0.8}" ${FONT} fill="#e8590c" text-anchor="start" dominant-baseline="central" opacity="${P.qr}">……${esc(o.rem)}</text>`;
    let y = 0;
    (o.rows || []).forEach((r, i) => {
      y += lh; const t = String(r.t), v = P['r' + i] ?? 0;
      if (r.down !== undefined && (P['d' + i] || 0) > 0) {
        const x = X(r.down), dk = P['d' + i];
        s += `<g opacity="${Math.min(1, dk * 2)}"><line x1="${x}" y1="${fs * 0.5}" x2="${x}" y2="${fs * 0.5 + (y - fs * 1.0) * dk}" stroke="${C.green}" stroke-width="5" stroke-dasharray="10 8"/>` +
          (dk >= 0.98 ? `<path d="M${x},${y - fs * 0.42} l-12,-20 h24 z" fill="${C.green}"/>` : '') + `</g>`;
      }
      if (v > 0) [...t].reverse().forEach((c, k) => { s += ch(c, X(r.col + k), y + (1 - v) * 16, r.color || C.ink, v); });
      if (r.line) {
        const L = P['L' + i] ?? 0, x0 = X(r.col + Math.max(t.length, r.lw || 0) - 1) - cw * 0.5, x1 = X(r.col) + cw * 0.5;
        if (L > 0) s += `<line x1="${x0}" y1="${y + fs * 0.6}" x2="${x0 + (x1 - x0) * L}" y2="${y + fs * 0.6}" stroke="${C.ink}" stroke-width="6" stroke-linecap="round"/>`;
        y += fs * 0.22;
      }
    });
    return s;
  }

  // clock：钟面 r，h m 时分（数字可动画，m 连续走时针会跟着走）；label 下方文字；pm:true 表盘内显示“下午”
  function drawClock(o, P) {
    const r = o.r || 170, h = P.h ?? 0, m = P.m ?? 0;
    let s = `<circle r="${r}" fill="#fffdf2" stroke="${C.ink}" stroke-width="10"/>`;
    for (let i = 0; i < 60; i++) { const a = i * Math.PI / 30, big = i % 5 === 0, r1 = r * (big ? 0.84 : 0.9);
      s += `<line x1="${(r1 * Math.sin(a)).toFixed(1)}" y1="${(-r1 * Math.cos(a)).toFixed(1)}" x2="${(r * 0.95 * Math.sin(a)).toFixed(1)}" y2="${(-r * 0.95 * Math.cos(a)).toFixed(1)}" stroke="${C.ink}" stroke-width="${big ? 5 : 2}"/>`; }
    for (let i = 1; i <= 12; i++) { const a = i * Math.PI / 6;
      s += `<text x="${(r * 0.68 * Math.sin(a)).toFixed(1)}" y="${(-r * 0.68 * Math.cos(a)).toFixed(1)}" font-size="${r * 0.22}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${i}</text>`; }
    if (o.inner) for (let i = 13; i <= 24; i++) { const a = (i - 12) * Math.PI / 6;
      s += `<text x="${(r * 0.45 * Math.sin(a)).toFixed(1)}" y="${(-r * 0.45 * Math.cos(a)).toFixed(1)}" font-size="${r * 0.12}" ${FONT} fill="${C.red}" text-anchor="middle" dominant-baseline="central" opacity="${P.inner ?? 1}">${i === 24 ? 0 : i}</text>`; }
    if (o.hl && (P.hk || 0) > 0) { const [f0, f1] = o.hl; s += `<path d="${sector(r * 0.95, f0 * 6, f0 * 6 + (f1 - f0) * 6 * Math.min(1, P.hk * 1.0001))}" fill="#ffd43b" opacity="0.45"/>`; }  // hl:[起,止] 分钟刻度涂色（hk 0..1 展开）
    const ah = ((h % 12) + m / 60) * 30, am = (m % 60) * 6;
    s += `<line x1="0" y1="0" x2="0" y2="${-r * 0.48}" stroke="${C.ink}" stroke-width="14" stroke-linecap="round" transform="rotate(${ah.toFixed(2)})"/>`;
    s += `<line x1="0" y1="0" x2="0" y2="${-r * 0.74}" stroke="${C.red}" stroke-width="8" stroke-linecap="round" transform="rotate(${am.toFixed(2)})"/>`;
    if (o.sec !== undefined || P.sec !== undefined) {  // 秒针（属性 sec 0..60，可动画）
      const as = (P.sec ?? o.sec ?? 0) * 6;
      s += `<line x1="0" y1="${r * 0.15}" x2="0" y2="${-r * 0.86}" stroke="${C.green}" stroke-width="4" stroke-linecap="round" transform="rotate(${as.toFixed(2)})" opacity="${P.sk ?? 1}"/>`;
    }
    s += `<circle r="${r * 0.06}" fill="${C.ink}"/>`;
    if (o.label) s += `<text x="0" y="${r + 60}" font-size="${r * 0.3}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(P.label ?? o.label)}</text>`;
    return s;
  }


  // compass：方向盘（东南西北）。r 半径；labels 默认 北东南西（上右下左，地图“上北下南左西右东”）；
  // 属性：l0..l3 各方向字出现（默认 1）、h0..h3 高亮某方向、needle 指针角度（度，0=指向上方，可动画）、nk 指针出现（默认 0）
  function drawCompass(o, P) {
    const r = o.r || 220, L = o.labels || ['北', '东', '南', '西'];
    let s = `<circle r="${r}" fill="#fffdf2" stroke="${C.ink}" stroke-width="8"/><circle r="${r * 0.72}" fill="none" stroke="#e9d8b8" stroke-width="4"/>`;
    for (let i = 0; i < 4; i++) {
      const a = i * Math.PI / 2, x = Math.sin(a), y = -Math.cos(a), h = P['h' + i] || 0, v = P['l' + i] ?? 1;
      s += `<path d="M0,0 L${(x * r * 0.62 + y * r * 0.1).toFixed(1)},${(y * r * 0.62 - x * r * 0.1).toFixed(1)} L${(x * r * 0.8).toFixed(1)},${(y * r * 0.8).toFixed(1)} L${(x * r * 0.62 - y * r * 0.1).toFixed(1)},${(y * r * 0.62 + x * r * 0.1).toFixed(1)} Z" fill="${h > 0.5 ? C.red : '#ced4da'}" opacity="0.8"/>`;
      if (v > 0) {
        if (h > 0) s += `<circle cx="${(x * (r + 70)).toFixed(1)}" cy="${(y * (r + 70)).toFixed(1)}" r="56" fill="#ffe066" opacity="${h}"/>`;
        s += `<text x="${(x * (r + 70)).toFixed(1)}" y="${(y * (r + 70)).toFixed(1)}" font-size="${r * 0.36}" ${FONT} fill="${h > 0.5 ? C.red : C.ink}" text-anchor="middle" dominant-baseline="central" opacity="${v}">${esc(L[i])}</text>`;
      }
    }
    const nk = P.nk || 0;
    if (nk > 0) s += `<g transform="rotate(${(P.needle || 0).toFixed(2)})" opacity="${nk}"><path d="M0,${-r * 0.66} L${r * 0.09},0 L${-r * 0.09},0 Z" fill="${C.red}"/><path d="M0,${r * 0.66} L${r * 0.09},0 L${-r * 0.09},0 Z" fill="#495057"/></g>`;
    return s + `<circle r="${r * 0.07}" fill="${C.ink}"/>`;
  }

  // ruler：直尺。cm 刻度数，u 每厘米像素；x,y 是 0 刻度位置。obj:{len,color,label,off} 被测物体（off 起点偏移厘米）
  // 属性：objk(0..1 物体出现/伸长) ptr(指针厘米，<0 隐藏) hm(高亮 1 毫米小格) hmAt(那一格起点厘米) zoom(0..1 放大镜)
  function drawRuler(o, P) {
    const u = o.u || 80, n = o.cm || 10, H = 110;
    let s = `<rect x="${-40}" y="0" width="${n * u + 80}" height="${H}" rx="12" fill="#ffe8a3" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i <= n * 10; i++) {
      const x = i * u / 10, h = i % 10 === 0 ? 46 : i % 5 === 0 ? 32 : 20;
      s += `<line x1="${x}" y1="0" x2="${x}" y2="${h}" stroke="${C.ink}" stroke-width="${i % 10 ? 2.5 : 4}"/>`;
      if (i % 10 === 0) s += `<text x="${x}" y="${H - 26}" font-size="34" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${i / 10}</text>`;
    }
    s += `<text x="${n * u + 10}" y="${H - 26}" font-size="26" ${FONT} fill="${C.ink}" text-anchor="start" dominant-baseline="central">cm</text>`;
    const hm = P.hm || 0;
    if (hm > 0) { const x = (P.hmAt ?? o.hmAt ?? 0) * u; s += `<rect x="${x}" y="-6" width="${u / 10}" height="40" fill="${C.red}" opacity="${0.75 * hm}"/>`; }
    if (o.obj) {
      const k = P.objk ?? 1, off = (P.off ?? o.obj.off ?? 0) * u;
      if (k > 0) {
        s += `<rect x="${off}" y="${-70}" width="${o.obj.len * u * k}" height="52" rx="10" fill="${o.obj.color || '#4dabf7'}" stroke="${C.ink}" stroke-width="4"/>`;
        if (o.obj.label) s += `<text x="${off + o.obj.len * u * k / 2}" y="-44" font-size="34" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${esc(o.obj.label)}</text>`;
        s += `<line x1="${off}" y1="-80" x2="${off}" y2="10" stroke="${C.red}" stroke-width="4" stroke-dasharray="8 6" opacity="${P.edge ?? 0}"/>`;
      }
    }
    const ptr = P.ptr ?? -1;
    if (ptr >= 0) s += `<line x1="${ptr * u}" y1="-100" x2="${ptr * u}" y2="${H}" stroke="${C.red}" stroke-width="5"/><path d="M${ptr * u},-100 l-16,-26 h32 z" fill="${C.red}"/>`;
    const zm = P.zoom || 0;
    if (zm > 0) {  // 放大镜：把 hmAt 附近 1 厘米放大显示在尺子上方
      const c = (P.hmAt ?? o.hmAt ?? 0), cx = (c + 0.5) * u, R = 150;
      s += `<g opacity="${zm}"><line x1="${cx}" y1="0" x2="${cx}" y2="${-R - 90}" stroke="${C.ink}" stroke-width="3" stroke-dasharray="6 6"/>`;
      s += `<circle cx="${cx}" cy="${-R - 240}" r="${R}" fill="#fffdf2" stroke="${C.ink}" stroke-width="8"/>`;
      for (let i = 0; i <= 10; i++) { const x = cx + (i - 5) * 26; const h = i % 10 === 0 ? 70 : i === 5 ? 50 : 34; s += `<line x1="${x}" y1="${-R - 300}" x2="${x}" y2="${-R - 300 + h}" stroke="${C.ink}" stroke-width="${i % 10 ? 4 : 6}"/>`; }
      s += `<rect x="${cx - 130 + 26 * ((P.mmi ?? 0))}" y="${-R - 306}" width="26" height="46" fill="${C.red}" opacity="0.7"/>`;
      s += `<text x="${cx}" y="${-R - 170}" font-size="40" ${FONT} fill="${C.red}" text-anchor="middle" dominant-baseline="central">${esc(o.zoomLabel || '1小格 = 1毫米')}</text></g>`;
    }
    return s;
  }

  // geo：线段/射线/直线。x1 y1 x2 y2（相对对象中心），kind segment|ray|line；k(0..1) 画出来；ext(0..1) 射线/直线向外无限延伸的动画
  function drawGeo(o, P) {
    const k = P.k ?? 1, ext = P.ext || 0, col = o.color || '#1c7ed6';
    if (k <= 0) return '';  // 还没开始画：不留零长度线的圆头小点
    const [x1, y1, x2, y2] = [o.x1, o.y1, o.x2, o.y2], dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
    const ex = 220 * ext;
    let a1 = [x1, y1], a2 = [x1 + dx * k, y1 + dy * k];
    if (o.kind === 'line') a1 = [x1 - ux * ex, y1 - uy * ex];
    if (o.kind !== 'segment' && k >= 1) a2 = [x2 + ux * ex, y2 + uy * ex];
    let s = `<line x1="${a1[0]}" y1="${a1[1]}" x2="${a2[0]}" y2="${a2[1]}" stroke="${col}" stroke-width="9" stroke-linecap="round"/>`;
    const head = (p, ux, uy) => `<path d="M${p[0] + ux * 26},${p[1] + uy * 26} L${p[0] - uy * 16},${p[1] + ux * 16} L${p[0] + uy * 16},${p[1] - ux * 16} Z" fill="${col}" opacity="${ext > 0 ? 1 : 0}"/>`;
    const dot = p => `<circle cx="${p[0]}" cy="${p[1]}" r="13" fill="${C.red}" stroke="#fff" stroke-width="4"/>`;
    if (o.kind === 'segment') { s += dot([x1, y1]); if (k >= 1) s += dot([x2, y2]); }
    if (o.kind === 'ray') { s += dot([x1, y1]); if (k >= 1 && o.arrows !== false) s += head(a2, ux, uy); }
    if (o.kind === 'line' && k >= 1 && o.arrows !== false) { s += head(a2, ux, uy) + head(a1, -ux, -uy); }
    if (o.label) s += `<text x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 - 44}" font-size="${o.fs || 52}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central">${esc(o.label)}</text>`;
    return s;
  }

  // angle：角。顶点在对象中心；rot 第一条边方向（度，0=向右，逆时针为正）；deg 张开度数；len 边长；
  // 属性：e1 e2(0..1 两条边画出)、vk(顶点)、arc(弧线)、lab(0..1 标出“顶点/边”)、deg/len 可动画；right:true 画直角符号
  function drawAngle(o, P) {
    const rot = P.rot ?? o.rot ?? 0, deg = P.deg ?? o.deg ?? 60, len = P.len ?? o.len ?? 300, col = o.color || '#1c7ed6';
    const e1 = P.e1 ?? 1, e2 = P.e2 ?? 1, vk = P.vk ?? 1, arc = P.arc ?? (o.arc === false ? 0 : 1), lab = P.lab || 0;
    const pt2 = (r, a) => [r * Math.cos(-a * Math.PI / 180), r * Math.sin(-a * Math.PI / 180)];
    const [ax, ay] = pt2(len * e1, rot), [bx, by] = pt2(len * e2, rot + deg);
    let s = '';
    if ((P.fill ?? 0) > 0) { const R = len * 0.98, [p, q] = pt2(R, rot), [p2, q2] = pt2(R, rot + deg); s += `<path d="M0,0 L${p},${q} A${R},${R} 0 ${deg > 180 ? 1 : 0} 0 ${p2},${q2} Z" fill="#ffe066" opacity="${0.6 * P.fill}"/>`; }
    if (e1 > 0) s += `<line x1="0" y1="0" x2="${ax}" y2="${ay}" stroke="${col}" stroke-width="9" stroke-linecap="round"/>`;
    if (e2 > 0) s += `<line x1="0" y1="0" x2="${bx}" y2="${by}" stroke="${col}" stroke-width="9" stroke-linecap="round"/>`;
    if (arc > 0 && e1 >= 1 && e2 >= 1) {
      if (o.right || (o.autoRight && Math.abs(deg - 90) < 0.5)) {
        const r = 46, [p, q] = pt2(r, rot), [p2, q2] = pt2(r, rot + 90), [p3, q3] = [p + p2, q + q2];
        s += `<path d="M${p},${q} L${p3},${q3} L${p2},${q2}" fill="none" stroke="${C.red}" stroke-width="6" opacity="${arc}"/>`;
      } else {
        const r = Math.min(80, len * 0.3), [p, q] = pt2(r, rot), [p2, q2] = pt2(r, rot + deg);
        s += `<path d="M${p},${q} A${r},${r} 0 ${deg > 180 ? 1 : 0} 0 ${p2},${q2}" fill="none" stroke="${C.red}" stroke-width="6" opacity="${arc}"/>`;
      }
    }
    if (vk > 0) s += `<circle r="${13 * vk}" fill="${C.red}" stroke="#fff" stroke-width="4"/>`;
    if (lab > 0) {
      const L = o.labels || { v: '顶点', e: '边' };
      const tag = (x, y, t) => { const w = t.length * 44 + 36; return `<g opacity="${lab}"><rect x="${x - w / 2}" y="${y - 32}" width="${w}" height="64" rx="32" fill="${C.red}"/><text x="${x}" y="${y + 1}" font-size="40" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${esc(t)}</text></g>`; };
      const [m1x, m1y] = pt2(len * 0.62, rot - 9), [m2x, m2y] = pt2(len * 0.62, rot + deg + 9);
      s += tag(-60 * Math.cos((rot + deg / 2) * Math.PI / 180), 60 * Math.sin((rot + deg / 2) * Math.PI / 180) + 10, L.v) + tag(m1x, m1y + 20, L.e) + tag(m2x, m2y - 20, L.e);
    }
    return s;
  }

  // tri：三角尺（等腰直角），直角顶点在对象中心，rot 旋转（度，顺时针），size 直角边长
  function drawTri(o, P) {
    const z = o.size || 320, r = o.rot || 0;
    return `<g transform="rotate(${r})"><path d="M0,0 L${z},0 L0,${-z} Z" fill="#a5d8ff" fill-opacity="0.55" stroke="#1971c2" stroke-width="5" stroke-linejoin="round"/>` +
      `<path d="M${z * 0.22},${-z * 0.12} L${z * 0.5},${-z * 0.12} L${z * 0.22},${-z * 0.4} Z" fill="#fff8ec" stroke="#1971c2" stroke-width="3"/>` +
      `<path d="M0,-34 L34,-34 L34,0" fill="none" stroke="${C.red}" stroke-width="5"/></g>`;
  }

  // boxes：一排数字格（身份证号、邮编）。text 数字串，cw 格宽；groups:[[起,止(含),"标签","颜色"]] 用 g0 g1… 逐组亮出；d5 高亮第 5 格
  function drawBoxes(o, P) {
    const t = String(o.text), cw = o.cw || 52, n = t.length, x0 = -n * cw / 2, fs = o.fs || cw * 0.7;
    let s = '';
    [...t].forEach((ch, i) => {
      const h = P['d' + i] || 0;
      s += `<rect x="${x0 + i * cw + 3}" y="${-cw * 0.65}" width="${cw - 6}" height="${cw * 1.3}" rx="8" fill="${h > 0 ? '#ffe066' : '#fff'}" stroke="${h > 0 ? C.red : C.ink}" stroke-width="${h > 0 ? 6 : 4}"/>` +
        `<text x="${x0 + (i + 0.5) * cw}" y="2" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(ch)}</text>`;
    });
    (o.groups || []).forEach(([a, b, label, col], gi) => {
      const k = P['g' + gi] ?? 0;
      if (k <= 0) return;
      const xa = x0 + a * cw + 6, xb = x0 + (b + 1) * cw - 6, up = gi % 2 === 0, y = up ? -cw * 0.85 : cw * 0.85, d = up ? -1 : 1, c = col || '#e8590c';
      s += `<g opacity="${k}"><rect x="${xa - 3}" y="${-cw * 0.7}" width="${xb - xa + 6}" height="${cw * 1.4}" rx="10" fill="${c}" fill-opacity="0.15" stroke="${c}" stroke-width="6"/>` +
        `<path d="M${xa},${y} q0,${d * 18} 18,${d * 18} H${(xa + xb) / 2 - 14} l14,${d * 16} l14,${-d * 16} H${xb - 18} q18,0 18,${-d * 18}" fill="none" stroke="${c}" stroke-width="5"/>` +
        `<text x="${(xa + xb) / 2}" y="${y + d * 62}" font-size="${o.lfs || 40}" ${FONT} fill="${c}" text-anchor="middle" dominant-baseline="central">${esc(label)}</text></g>`;
    });
    return s;
  }

  // items：一组物体 n 个，cols 列，kind apple|star|ball|candy，gap 间距；group 每组几个（gk 0..1 画出分组虚线框）；s3 涂色第 3 个
  function drawItems(o, P) {
    const n = o.n || 6, cols = o.cols || n, g = o.gap || 110, rows = Math.ceil(n / cols), z = o.size || 40;
    const pos = i => [((i % cols) - (cols - 1) / 2) * g, (Math.floor(i / cols) - (rows - 1) / 2) * g];
    let s = '';
    const gk = P.gk || 0, m = o.group || 0;
    if (gk > 0 && m) for (let a = 0; a < n; a += m) {
      const ps = [...Array(Math.min(m, n - a)).keys()].map(j => pos(a + j)), xs = ps.map(p => p[0]), ys = ps.map(p => p[1]);
      s += `<rect x="${Math.min(...xs) - g * 0.46}" y="${Math.min(...ys) - g * 0.46}" width="${Math.max(...xs) - Math.min(...xs) + g * 0.92}" height="${Math.max(...ys) - Math.min(...ys) + g * 0.92}" rx="26" fill="none" stroke="#7048e8" stroke-width="6" stroke-dasharray="18 12" opacity="${gk}"/>`;
    }
    for (let i = 0; i < n; i++) {
      const [x, y] = pos(i), sh = P['s' + i] || 0, dim = (P.dim || 0) * (1 - sh);
      s += `<g transform="translate(${x},${y})" opacity="${1 - 0.6 * dim}">${itemArt(o.kind || 'apple', z, sh, P.lift || 0, o.color, P.label ?? o.label)}</g>`;
    }
    return s;
  }
  function itemArt(kind, z, sh, lift = 0, color, label) {
    if (['stick', 'bundle', 'coin', 'note'].includes(kind) && sh > 0) return `<rect x="${-z * 1.7}" y="${-z * 1.3}" width="${z * 3.4}" height="${z * 2.6}" rx="${z * 0.4}" fill="#ffe066" opacity="${0.8 * sh}"/>` + itemArt(kind, z, 0, lift, color, label);
    if (kind === 'stick') return `<rect x="${-z * 0.09}" y="${-z * 1.1}" width="${z * 0.18}" height="${z * 2.2}" rx="${z * 0.08}" fill="${color || '#f59f00'}" stroke="${C.ink}" stroke-width="3"/>`;
    if (kind === 'bundle') { let b = ''; for (let i = 0; i < 10; i++) { const x = (i - 4.5) * z * 0.12; b += `<rect x="${x - z * 0.07}" y="${-z * 1.1}" width="${z * 0.14}" height="${z * 2.2}" rx="${z * 0.06}" fill="${color || '#f59f00'}" stroke="${C.ink}" stroke-width="2.5"/>`; }
      return b + `<rect x="${-z * 0.68}" y="${-z * 0.12}" width="${z * 1.36}" height="${z * 0.24}" rx="${z * 0.08}" fill="${C.red}" stroke="${C.ink}" stroke-width="3"/>`; }
    if (kind === 'coin') return `<circle r="${z * 0.85}" fill="${color || '#ffd43b'}" stroke="${C.ink}" stroke-width="4"/><circle r="${z * 0.68}" fill="none" stroke="${C.ink}" stroke-width="2" opacity="0.5"/>` +
      `<text y="${z * 0.04}" font-size="${z * (String(label || '').length > 2 ? 0.42 : 0.55)}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(label || '')}</text>`;
    if (kind === 'note') return `<rect x="${-z * 1.5}" y="${-z * 0.75}" width="${z * 3}" height="${z * 1.5}" rx="${z * 0.12}" fill="${color || '#b2f2bb'}" stroke="${C.ink}" stroke-width="4"/><rect x="${-z * 1.32}" y="${-z * 0.58}" width="${z * 2.64}" height="${z * 1.16}" rx="${z * 0.08}" fill="none" stroke="${C.ink}" stroke-width="2" opacity="0.45"/>` +
      `<text y="${z * 0.04}" font-size="${z * 0.62}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(label || '')}</text>`;
    const ring = sh > 0 ? `<circle r="${z * 1.25}" fill="#ffe066" opacity="${0.8 * sh}"/>` : '';
    const leg = (x, up) => {  // up：脚向前抬起（转到身体前面，看得见）
      const a = -70 * up;
      return `<g transform="rotate(${a} ${x} ${z * 0.6})"><path d="M${x},${z * 0.55} L${x},${z * 1.05}" stroke="#e8590c" stroke-width="${z * 0.11}" stroke-linecap="round"/>` +
        `<path d="M${x - z * 0.13},${z * 1.05} h${z * 0.26}" stroke="#e8590c" stroke-width="${z * 0.09}" stroke-linecap="round"/></g>`;
    };
    if (kind === 'chick') return ring + leg(-z * 0.25, 0) + leg(z * 0.25, lift) +  // 鸡：两只脚，lift 抬起一只
      `<ellipse cx="0" cy="${z * 0.05}" rx="${z * 0.8}" ry="${z * 0.66}" fill="#ffd43b" stroke="${C.ink}" stroke-width="4"/><circle cx="${z * 0.42}" cy="${-z * 0.5}" r="${z * 0.42}" fill="#ffd43b" stroke="${C.ink}" stroke-width="4"/>` +
      `<path d="M${z * 0.8},${-z * 0.55} l${z * 0.3},${z * 0.1} l${-z * 0.3},${z * 0.12} z" fill="#f76707"/><circle cx="${z * 0.52}" cy="${-z * 0.6}" r="${z * 0.07}" fill="#111"/>` +
      `<path d="M${z * 0.3},${-z * 0.9} q${z * 0.1},${-z * 0.3} ${z * 0.22},0 q${z * 0.1},${-z * 0.25} ${z * 0.2},${z * 0.05}" fill="#fa5252"/>`;
    if (kind === 'bunny') {  // 兔：四只脚，lift 抬起两只前脚
      const bl = (x, up) => `<rect x="${x - z * 0.1}" y="${z * 0.45}" width="${z * 0.2}" height="${z * 0.5}" rx="${z * 0.1}" fill="#f1f3f5" stroke="${C.ink}" stroke-width="3" transform="rotate(${-75 * up} ${x} ${z * 0.5})"/>`;
      return ring + bl(-z * 0.6, 0) + bl(-z * 0.3, 0) + (lift > 0 ? '' : bl(z * 0.25, 0) + bl(z * 0.55, 0)) +
        `<ellipse cx="0" cy="${z * 0.15}" rx="${z * 0.85}" ry="${z * 0.55}" fill="#f8f9fa" stroke="${C.ink}" stroke-width="4"/>` + (lift > 0 ? bl(z * 0.3, lift) + bl(z * 0.6, lift) : '') +
        `<ellipse cx="${z * 0.42}" cy="${-z * 1.05}" rx="${z * 0.14}" ry="${z * 0.42}" fill="#f8f9fa" stroke="${C.ink}" stroke-width="3"/><ellipse cx="${z * 0.72}" cy="${-z * 1.0}" rx="${z * 0.14}" ry="${z * 0.42}" fill="#f8f9fa" stroke="${C.ink}" stroke-width="3" transform="rotate(18 ${z * 0.72} ${-z * 1.0})"/>` +
        `<circle cx="${z * 0.6}" cy="${-z * 0.42}" r="${z * 0.42}" fill="#f8f9fa" stroke="${C.ink}" stroke-width="4"/><circle cx="${z * 0.72}" cy="${-z * 0.5}" r="${z * 0.07}" fill="#111"/><circle cx="${z * 0.98}" cy="${-z * 0.36}" r="${z * 0.07}" fill="#f783ac"/>` +
        `<circle cx="${-z * 0.85}" cy="${z * 0.05}" r="${z * 0.17}" fill="#fff" stroke="${C.ink}" stroke-width="3"/>`;
    }
    if (kind === 'pinwheel') return ring + [0, 90, 180, 270].map((a, i) => `<path d="M0,0 L0,${-z} Q${z * 0.7},${-z * 0.7} ${z * 0.5},0 Z" fill="${['#ff6b6b', '#4dabf7', '#ffd43b', '#51cf66'][i]}" stroke="${C.ink}" stroke-width="4" transform="rotate(${a})"/>`).join('') + `<circle r="${z * 0.12}" fill="${C.ink}"/>`;
    if (kind === 'star') return ring + `<path d="${[...Array(10).keys()].map(i => { const r = i % 2 ? z * 0.45 : z, a = -Math.PI / 2 + i * Math.PI / 5; return (i ? 'L' : 'M') + (r * Math.cos(a)).toFixed(1) + ',' + (r * Math.sin(a)).toFixed(1); }).join('')}Z" fill="#fcc419" stroke="${C.ink}" stroke-width="4"/>`;
    if (kind === 'tree') return ring + `<rect x="${-z * 0.12}" y="${z * 0.2}" width="${z * 0.24}" height="${z * 0.75}" rx="4" fill="#8d5a3b" stroke="${C.ink}" stroke-width="3"/><circle cy="${-z * 0.2}" r="${z * 0.6}" fill="${color || '#51cf66'}" stroke="${C.ink}" stroke-width="4"/><circle cx="${-z * 0.2}" cy="${-z * 0.35}" r="${z * 0.14}" fill="#fff" opacity="0.35"/>`;
    if (kind === 'ball') return ring + `<circle r="${z * 0.85}" fill="${color || '#4dabf7'}" stroke="${C.ink}" stroke-width="4"/><path d="M${-z * 0.85},0 Q0,${-z * 0.5} ${z * 0.85},0" fill="none" stroke="#fff" stroke-width="5"/>`;
    if (kind === 'candy') return ring + `<path d="M${-z * 1.1},${-z * 0.4} L${-z * 0.55},0 L${-z * 1.1},${z * 0.4} Z M${z * 1.1},${-z * 0.4} L${z * 0.55},0 L${z * 1.1},${z * 0.4} Z" fill="#f783ac" stroke="${C.ink}" stroke-width="3"/><circle r="${z * 0.6}" fill="#f06595" stroke="${C.ink}" stroke-width="4"/>`;
    return ring + `<circle cx="0" cy="${z * 0.1}" r="${z * 0.85}" fill="#fa5252" stroke="${C.ink}" stroke-width="4"/><path d="M0,${-z * 0.7} q4,-${z * 0.4} ${z * 0.15},-${z * 0.5}" stroke="#5c3d1e" stroke-width="5" fill="none"/><ellipse cx="${z * 0.3}" cy="${-z * 0.85}" rx="${z * 0.3}" ry="${z * 0.14}" fill="#51cf66"/>`;
  }

  // boat：船 + 货物 + 水面，load 货物文字（如“大象”“石头”），sink(0..1) 船往下沉的程度，mk(0..1) 画吃水线记号
  function drawBoat(o, P) {
    const w = o.w || 520, sink = (P.sink ?? o.sink ?? 0) * 70, mk = P.mk || 0, lk = P.lk ?? 1;
    let s = `<g transform="translate(0,${sink})">`;
    if (lk > 0) {
      const lw = o.loadW || 220, lh = o.loadH || 150;
      s += `<g opacity="${lk}"><rect x="${-lw / 2}" y="${-lh - 40}" width="${lw}" height="${lh}" rx="24" fill="${o.loadColor || '#adb5bd'}" stroke="${C.ink}" stroke-width="5"/>` +
        `<text x="0" y="${-lh / 2 - 40}" font-size="${o.lfs || 60}" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${esc(P.load ?? o.load ?? '')}</text></g>`;
    }
    s += `<path d="M${-w / 2},-40 L${w / 2},-40 L${w / 2 - 70},60 L${-w / 2 + 70},60 Z" fill="#b5651d" stroke="${C.ink}" stroke-width="6" stroke-linejoin="round"/>`;
    s += `</g>`;
    s += `<rect x="${-w / 2 - 120}" y="30" width="${w + 240}" height="140" fill="#74c0fc" opacity="0.75"/>` +
      `<path d="M${-w / 2 - 120},30 ${[...Array(12).keys()].map(i => `q${(w + 240) / 24},-14 ${(w + 240) / 12},0`).join(' ')}" fill="none" stroke="#1c7ed6" stroke-width="5"/>`;
    if (mk > 0) {  // 吃水线记号画在水面之上，随船下沉；加长加粗才看得清
      const y = 10 - (o.mkAt ?? 0) + sink;
      s += `<line x1="${-w / 2 + 30}" y1="${y}" x2="${-w / 2 + 170}" y2="${y}" stroke="${C.red}" stroke-width="12" stroke-linecap="round" opacity="${mk}"/>`;
    }
    return s;
  }


  // protractor：量角器。中心在对象原点，R 半径，rot 旋转(度,逆时针)；内圈刻度 0 在右，外圈 0 在左。
  // 属性：ray(射线度数,按内圈；<0 不画) rk(0..1 射线画出) dot(定点度数) dk(定点出现) hl(高亮刻度读数) hk(高亮出现) cen(中心点闪烁 0..1) base(0刻度线高亮)
  function drawProtractor(o, P) {
    const R = o.R || 300, rot = P.rot ?? o.rot ?? 0, col = '#1971c2';
    const pp = (r, a) => [r * Math.cos(-a * Math.PI / 180), r * Math.sin(-a * Math.PI / 180)];
    let s = `<g transform="rotate(${-rot})">`;
    s += `<path d="M${-R},0 A${R},${R} 0 0 1 ${R},0 Z" fill="#d0ebff" fill-opacity="0.55" stroke="${col}" stroke-width="5"/>`;
    s += `<path d="M${-R * 0.5},0 A${R * 0.5},${R * 0.5} 0 0 1 ${R * 0.5},0" fill="none" stroke="${col}" stroke-width="3"/>`;
    for (let d = 0; d <= 180; d++) {
      const h = d % 10 === 0 ? R * 0.11 : d % 5 === 0 ? R * 0.075 : R * 0.045, [x1, y1] = pp(R, d), [x2, y2] = pp(R - h, d);
      s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="${d % 10 ? 1.6 : 3}"/>`;
      if (d % 10 === 0) {
        const [tx, ty] = pp(R * 0.835, d), [ux, uy] = pp(R * 0.715, d), fs = R * 0.054;
        s += `<text x="${tx}" y="${ty}" font-size="${fs}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central" transform="rotate(${90 - d} ${tx} ${ty})">${180 - d}</text>`;
        s += `<text x="${ux}" y="${uy}" font-size="${fs}" ${FONT} fill="#e8590c" text-anchor="middle" dominant-baseline="central" transform="rotate(${90 - d} ${ux} ${uy})">${d}</text>`;
      }
    }
    if ((P.base || 0) > 0) s += `<line x1="0" y1="0" x2="${R}" y2="0" stroke="${C.red}" stroke-width="10" opacity="${P.base}"/>`;
    const cen = P.cen || 0;
    s += `<circle r="${10 + 14 * cen}" fill="${cen > 0 ? C.red : col}" stroke="#fff" stroke-width="3"/>`;
    if ((P.hk || 0) > 0) { const a = P.hl ?? 0, [x, y] = pp(R * 0.715, a); s += `<circle cx="${x}" cy="${y}" r="${R * 0.07}" fill="none" stroke="${C.red}" stroke-width="6" opacity="${P.hk}"/>`; }
    if ((P.dk || 0) > 0) { const [x, y] = pp(R * 0.99, P.dot ?? 0); s += `<circle cx="${x}" cy="${y}" r="13" fill="${C.red}" stroke="#fff" stroke-width="4" opacity="${P.dk}"/>`; }
    if ((P.ray ?? -1) >= 0 && (P.rk ?? 1) > 0) { const [x, y] = pp(R * 1.25 * (P.rk ?? 1), P.ray); s += `<line x1="0" y1="0" x2="${x}" y2="${y}" stroke="${o.rayColor || C.red}" stroke-width="9" stroke-linecap="round"/>`; }
    return s + '</g>';
  }

  // bars：条形统计图（单式/复式）。原点在对象左下角(两轴交点)，w h 绘图区宽高；cats 类别；series [{name,color,vals,hatch}]（hatch:true 画斜线条纹）；
  // max step 数量轴最大值和每格；unit 数量轴单位文字；title；xname 类别轴名。horiz:true 横向（类别在纵轴从上往下，数量沿横轴；unit 写在横轴右端，xname 写在纵轴顶端）。
  // from:60 数量轴从 0 跳到 60（0 后面画折断线，只画 from..max 的刻度）。
  // 属性：ax(轴画出) g{k}(第 k 类直条长出 0..1，复式时全部系列) v(数据标签) leg(图例) hl{k}(第 k 类高亮框) tt(标题) grid(格线) brk(折断线强调)
  function drawBars(o, P) {
    const H = !!o.horiz, w = o.w || 760, h = o.h || 620, cats = o.cats || [], ser = o.series || [], max = o.max || 10, step = o.step || 1, fs = o.fs || 38;
    const ax = P.ax ?? 1, n = cats.length, m = ser.length, from = o.from || 0;
    const L = H ? w : h, CL = H ? h : w, slot = CL / n, bw = Math.min(110, slot * 0.62 / m), gap = from > 0 ? L * 0.1 : 0;
    const pos = v => v <= 0 ? 0 : from > 0 ? (v < from ? gap * v / from : gap + (L - gap) * (v - from) / (max - from)) : L * v / max;
    const V = (d, c) => H ? [d, -CL + c] : [c, -d];  // 数量方向距离 d、类别方向坐标 c → 画布坐标
    const ticks = []; for (let v = from > 0 ? from : step; v <= max + 1e-9; v += step) ticks.push(v);
    let s = '';
    ser.forEach((se, j) => { if (se.hatch) s += `<defs><pattern id="ht_${o.id}_${j}" patternUnits="userSpaceOnUse" width="16" height="16" patternTransform="rotate(45)"><rect width="16" height="16" fill="#fff"/><line x1="0" y1="0" x2="0" y2="16" stroke="${se.color || C.ink}" stroke-width="7"/></pattern></defs>`; });
    if ((P.grid ?? 1) > 0) for (const v of ticks) {
      const [x1, y1] = V(pos(v), 0), [x2, y2] = V(pos(v), CL * ax);
      s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#d6c7b0" stroke-width="2" stroke-dasharray="8 8" opacity="${P.grid ?? 1}"/>`;
    }
    s += `<line x1="0" y1="0" x2="0" y2="${-(h + 50) * ax}" stroke="${C.ink}" stroke-width="5"/><line x1="0" y1="0" x2="${(w + 40) * ax}" y2="0" stroke="${C.ink}" stroke-width="5"/>`;
    if (ax >= 1) {
      s += `<path d="M0,${-h - 70} l-12,22 h24 z" fill="${C.ink}"/><path d="M${w + 60},0 l-22,-12 v24 z" fill="${C.ink}"/>`;
      if (from > 0) {  // 折断线：0 和 from 之间
        const d = gap * 0.55, bk = P.brk || 0, zz = H ? `M${d - 14},14 l10,-10 l8,20 l10,-20 l8,20 l8,-10` : `M-14,${-d + 14} l-10,-10 l20,-8 l-20,-10 l20,-8 l-10,-8`;
        s += `<rect x="${H ? d - 14 : -14}" y="${H ? -10 : -d - 26}" width="${H ? 42 : 28}" height="${H ? 20 : 42}" fill="#fff8ee"/>` +
          `<path d="${H ? `M${d - 18},0 l9,-16 l12,32 l12,-32 l9,16` : `M0,${-d + 18} l-16,-9 l32,-12 l-32,-12 l16,-9`}" fill="none" stroke="${bk > 0 ? C.red : C.ink}" stroke-width="${5 + 4 * bk}" stroke-linejoin="round"/>`;
      }
      for (const v of [0, ...ticks]) {
        const [x, y] = V(pos(v), 0);
        s += H ? `<text x="${x}" y="${fs * 0.9}" font-size="${fs * 0.8}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${+v.toFixed(2)}</text>`
               : `<text x="-16" y="${y}" font-size="${fs * 0.85}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">${+v.toFixed(2)}</text>`;
      }
      if (o.unit) s += H ? `<text x="${w + 60}" y="${fs * 1.9}" font-size="${fs * 0.8}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">${esc(o.unit)}</text>`
                         : `<text x="10" y="${-h - 70}" font-size="${fs * 0.85}" ${FONT} fill="${C.ink}" text-anchor="start" dominant-baseline="central">${esc(o.unit)}</text>`;
      if (o.xname) s += H ? `<text x="16" y="${-h - 70}" font-size="${fs * 0.85}" ${FONT} fill="${C.ink}" text-anchor="start" dominant-baseline="central">${esc(o.xname)}</text>`
                          : `<text x="${w + 50}" y="${fs * 1.2}" font-size="${fs * 0.85}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(o.xname)}</text>`;
      cats.forEach((c, k) => {
        const [x, y] = V(0, slot * (k + 0.5));
        s += H ? `<text x="-16" y="${y}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">${esc(c)}</text>`
               : `<text x="${x}" y="${fs * 0.95}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(c)}</text>`;
      });
    }
    cats.forEach((c, k) => {
      const g = P['g' + k] ?? 1, hl = P['hl' + k] || 0;
      if (hl > 0) s += H ? `<rect x="0" y="${-CL + slot * k + 8}" width="${w + 20}" height="${slot - 16}" rx="14" fill="#ffe066" opacity="${0.45 * hl}"/>`
                         : `<rect x="${slot * k + 8}" y="${-h - 20}" width="${slot - 16}" height="${h + 20}" rx="14" fill="#ffe066" opacity="${0.45 * hl}"/>`;
      ser.forEach((se, j) => {
        const v = se.vals[k] || 0, bl = pos(v) * g, c0 = slot * (k + 0.5) - bw * m / 2 + bw * j;
        const fill = se.hatch ? `url(#ht_${o.id}_${j})` : (se.color || '#4dabf7');
        if (g > 0) s += H ? `<rect x="0" y="${-CL + c0 + 3}" width="${bl}" height="${bw - 6}" fill="${fill}" stroke="${C.ink}" stroke-width="3"/>`
                          : `<rect x="${c0 + 3}" y="${-bl}" width="${bw - 6}" height="${bl}" fill="${fill}" stroke="${C.ink}" stroke-width="3"/>`;
        const vf = fs * (m > 1 ? 0.75 : 0.9);
        if (g >= 1 && (P.v ?? 0) > 0) s += H ? `<text x="${bl + 12}" y="${-CL + c0 + bw / 2}" font-size="${vf}" ${FONT} fill="${C.ink}" dominant-baseline="central" opacity="${P.v}">${v}</text>`
                                              : `<text x="${c0 + bw / 2}" y="${-bl - fs * 0.55}" font-size="${vf}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central" opacity="${P.v}">${v}</text>`;
      });
    });
    if ((P.leg || 0) > 0 && m > 0) ser.forEach((se, j) => {
      const lx = w - 260, ly = -h - 40 + j * 54;
      s += `<g opacity="${P.leg}"><rect x="${lx}" y="${ly - 18}" width="44" height="36" fill="${se.hatch ? `url(#ht_${o.id}_${j})` : se.color}" stroke="${C.ink}" stroke-width="3"/><text x="${lx + 58}" y="${ly}" font-size="${fs * 0.85}" ${FONT} fill="${C.ink}" dominant-baseline="central">${esc(se.name)}</text></g>`;
    });
    if (o.title && (P.tt ?? 1) > 0) s += `<text x="${w / 2}" y="${o.titleBelow ? fs * (H ? 3.2 : 2.6) : -h - 130}" font-size="${fs * 1.05}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central" opacity="${P.tt ?? 1}">${esc(o.title)}</text>`;
    return s;
  }

  // table：表格（统计表、数位顺序表）。原点在表格中心；rows [[…],…]（第一行为表头）；cw 列宽（数字或数组）rh 行高 fs；
  // head 表头底色；color 二维数组可给单元格底色。属性：l{i}(第 i 行出现) h{i}(第 i 行高亮) c{i}_{j}(单元格高亮) t{i}_{j}(单元格文字替换用 set)
  function drawTable(o, P) {
    const rows = o.rows || [], nc = Math.max(...rows.map(r => r.length)), rh = o.rh || 80, fs = o.fs || 40;
    const cw = Array.isArray(o.cw) ? o.cw : Array(nc).fill(o.cw || 160), W = cw.reduce((a, b) => a + b, 0), H = rh * rows.length;
    const X = j => -W / 2 + cw.slice(0, j).reduce((a, b) => a + b, 0);
    let s = '';
    rows.forEach((r, i) => {
      const op = P['l' + i] ?? 1;
      if (op <= 0) return;
      const y = -H / 2 + i * rh, hl = P['h' + i] || 0;
      s += `<g opacity="${op}">`;
      r.forEach((txt, j) => {
        const bg = (o.color && o.color[i] && o.color[i][j]) || (i === 0 ? (o.head || '#ffe8a3') : '#ffffff'), ch = P[`c${i}_${j}`] || 0;
        s += `<rect x="${X(j)}" y="${y}" width="${cw[j]}" height="${rh}" fill="${bg}" stroke="${C.ink}" stroke-width="3"/>`;
        if (hl > 0 || ch > 0) s += `<rect x="${X(j)}" y="${y}" width="${cw[j]}" height="${rh}" fill="#ffe066" opacity="${0.75 * Math.max(hl, ch)}"/>`;
        const t = P[`t${i}_${j}`] ?? txt, lines = String(t).split('\n');
        const f = Math.min(fs, ...lines.map(ln => (cw[j] - 14) / Math.max(1, [...ln].reduce((a, ch) => a + (ch.charCodeAt(0) > 255 ? 1 : 0.58), 0))));  // 字太长自动缩小
        lines.forEach((ln, q) => s += `<text x="${X(j) + cw[j] / 2}" y="${y + rh / 2 + (q - (lines.length - 1) / 2) * f * 1.05}" font-size="${f}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(ln)}</text>`);
      });
      s += '</g>';
    });
    return s;
  }

  // poly：多边形（平行四边形、梯形、长方形…）。pts [[x,y],…]（相对对象中心）；pts2 变形目标（属性 mt 0..1 补间，演示易变形）；
  // fill color；labels ["A","B",…] 顶点字母；right [顶点下标…] 画直角符号；sides {下标:"上底"} 边的名称（第 i 条边 = 点 i→i+1）；
  // hline [[x1,y1],[x2,y2]] 高（虚线+直角符号+“高”）hlab。属性：k(描边画出) e{i}(第 i 条边高亮) hk(高画出) sl(边名出现) lab(顶点字母) fk(填色)
  function drawPoly(o, P) {
    const mt = P.mt || 0, pts = o.pts.map((p, i) => o.pts2 ? [lerp(p[0], o.pts2[i][0], mt), lerp(p[1], o.pts2[i][1], mt)] : p);
    const n = pts.length, k = P.k ?? 1, col = o.color || '#1c7ed6';
    let s = '';
    if (k >= 1) s += `<polygon points="${pts.map(p => p.join(',')).join(' ')}" fill="${o.fill || '#d0ebff'}" fill-opacity="${0.7 * (P.fk ?? 1)}" stroke="none"/>`;
    const per = pts.map((p, i) => Math.hypot(pts[(i + 1) % n][0] - p[0], pts[(i + 1) % n][1] - p[1])), tot = per.reduce((a, b) => a + b, 0);
    let left = tot * k;
    pts.forEach((p, i) => {
      const q = pts[(i + 1) % n], f = clamp(left / per[i]); left -= per[i];
      if (f <= 0) return;
      const e = P['e' + i] || 0;
      s += `<line x1="${p[0]}" y1="${p[1]}" x2="${lerp(p[0], q[0], f)}" y2="${lerp(p[1], q[1], f)}" stroke="${e > 0 ? C.red : col}" stroke-width="${8 + 6 * e}" stroke-linecap="round"/>`;
    });
    if (k >= 1) {
      for (const i of (o.right || [])) {
        const p = pts[i], a = pts[(i + 1) % n], b = pts[(i + n - 1) % n], r = 34;
        const u = [(a[0] - p[0]) / Math.hypot(a[0] - p[0], a[1] - p[1]) * r, (a[1] - p[1]) / Math.hypot(a[0] - p[0], a[1] - p[1]) * r];
        const v = [(b[0] - p[0]) / Math.hypot(b[0] - p[0], b[1] - p[1]) * r, (b[1] - p[1]) / Math.hypot(b[0] - p[0], b[1] - p[1]) * r];
        s += `<path d="M${p[0] + u[0]},${p[1] + u[1]} L${p[0] + u[0] + v[0]},${p[1] + u[1] + v[1]} L${p[0] + v[0]},${p[1] + v[1]}" fill="none" stroke="${C.red}" stroke-width="5"/>`;
      }
      const cx = pts.reduce((a, p) => a + p[0], 0) / n, cy = pts.reduce((a, p) => a + p[1], 0) / n;
      if ((P.lab ?? 1) > 0 && o.labels) pts.forEach((p, i) => {
        const dx = p[0] - cx, dy = p[1] - cy, L = Math.hypot(dx, dy) || 1;
        s += `<text x="${p[0] + dx / L * 40}" y="${p[1] + dy / L * 40}" font-size="${o.fs || 44}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central" opacity="${P.lab ?? 1}">${esc(o.labels[i])}</text>`;
      });
      if ((P.sl || 0) > 0 && o.sides) for (const i in o.sides) {
        const p = pts[+i], q = pts[(+i + 1) % n], mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2, dx = mx - cx, dy = my - cy, L = Math.hypot(dx, dy) || 1;
        const t = o.sides[i], w = [...t].length * 40 + 30;
        s += `<g opacity="${P.sl}"><rect x="${mx + dx / L * 58 - w / 2}" y="${my + dy / L * 58 - 28}" width="${w}" height="56" rx="28" fill="${C.green}"/><text x="${mx + dx / L * 58}" y="${my + dy / L * 58 + 1}" font-size="36" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${esc(t)}</text></g>`;
      }
    }
    const hk = P.hk || 0;
    if (hk > 0 && o.hline) {
      const [[x1, y1], [x2, y2]] = o.hline, xe = lerp(x1, x2, hk), ye = lerp(y1, y2, hk);
      s += `<line x1="${x1}" y1="${y1}" x2="${xe}" y2="${ye}" stroke="${C.red}" stroke-width="6" stroke-dasharray="14 10"/>`;
      if (hk >= 1) {
        const ux = (x1 - x2) / Math.hypot(x1 - x2, y1 - y2) * 30, uy = (y1 - y2) / Math.hypot(x1 - x2, y1 - y2) * 30;
        s += `<path d="M${x2 + ux},${y2 + uy} L${x2 + ux + uy},${y2 + uy - ux} L${x2 + uy},${y2 - ux}" fill="none" stroke="${C.red}" stroke-width="5"/>`;
        s += `<text x="${(x1 + x2) / 2 + 40}" y="${(y1 + y2) / 2}" font-size="44" ${FONT} fill="${C.red}" text-anchor="middle" dominant-baseline="central">${esc(o.hlab || '高')}</text>`;
      }
    }
    return s;
  }

  // lmul：多位数乘两位数竖式。a b；rows [{t:"369",shift:0,note:"3×123"},…] 部分积（shift 左移列数）；res 最后的积（rows 只有一行时可省）；
  // 属性：p{i}(第 i 个部分积写出, 0..1 逐位从右往左) n{i}(注释出现) line(第一条横线) line2(第二条横线) r(积写出 0..1) ha{k}/hb{k}(高亮 a/b 的第 k 位,从右数)
  function drawLmul(o, P) {
    const cw = o.cw || 80, fs = o.fs || 90, [a, fa] = splitDot(o.a), [b, fb] = splitDot(o.b), rows = o.rows || [], [res, fr] = splitDot(o.res || '');
    const cols = Math.max(a.length, b.length + 1, res.length, ...rows.map(r => r.t.length + (r.shift || 0))) + 1;
    const X = k => (cols / 2 - 0.5 - k) * cw - (o.noteW ?? 120);
    const row = (str, y, shift, col, hp, prog = 1) => {
      let s = ''; const d = [...str].reverse(), shown = Math.ceil(d.length * prog - 1e-6);
      d.forEach((ch, i) => {
        if (i >= shown) return;
        const k = i + shift, hk = hp ? (P[hp + k] || 0) : 0;
        if (hk > 0) s += `<circle cx="${X(k)}" cy="${y}" r="${fs * 0.52}" fill="#ffe066" opacity="${hk}"/>`;
        s += `<text x="${X(k)}" y="${y}" font-size="${fs}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central">${esc(ch)}</text>`;
      });
      return s;
    };
    const lh = fs * 1.12, xl = X(cols - 1) - cw * 0.45, xr = X(0) + cw * 0.5;
    let s = row(a, 0, 0, C.ink, 'ha') + row(b, lh, 0, C.ink, 'hb') + dotAt(X, fa, 0, fs, C.ink) + dotAt(X, fb, lh, fs, C.ink);
    s += `<text x="${X(cols - 1)}" y="${lh}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">×</text>`;
    const l1 = P.line ?? 1;
    if (l1 > 0) s += `<line x1="${xl}" y1="${lh * 1.55}" x2="${xl + (xr - xl) * l1}" y2="${lh * 1.55}" stroke="${C.ink}" stroke-width="7" stroke-linecap="round"/>`;
    const cols2 = ['#e8590c', '#1c7ed6', '#2f9e44', '#7048e8'];
    rows.forEach((r, i) => {
      const y = lh * (2.1 + i), p = P['p' + i] ?? 0;
      if (p > 0) s += row(r.t, y, r.shift || 0, cols2[i % 4], null, p);
      if (r.note && (P['n' + i] || 0) > 0) s += `<text x="${xr + 24}" y="${y}" font-size="${fs * 0.48}" ${FONT} fill="${cols2[i % 4]}" dominant-baseline="central" opacity="${P['n' + i]}">……${esc(r.note)}</text>`;
    });
    if (rows.length > 1 || o.res) {
      const y2 = lh * (1.55 + rows.length), l2 = P.line2 ?? 0;
      if (rows.length > 1 && l2 > 0) s += `<line x1="${xl}" y1="${y2}" x2="${xl + (xr - xl) * l2}" y2="${y2}" stroke="${C.ink}" stroke-width="7" stroke-linecap="round"/>`;
      if (res && rows.length > 1 && (P.r || 0) > 0) s += row(res, y2 + lh * 0.55, 0, C.red, null, P.r);
      if (res && rows.length > 1) s += dotAt(X, fr, y2 + lh * 0.55, fs, C.red, P.rd ?? 0);
    }
    return s;
  }


  // vadd：小数（或整数）加减法竖式，按小数点对齐。a b res 字符串（如 "12.5" "3.78" "16.28"），op "+"|"-"；
  // padA/padB 末尾补的 0 的个数（已写在 a/b 里，补的 0 用橙色、属性 za/zb 0..1 出现）；carries {"列":"1"}（列号从右数，0=最末位；减法退位写 "·"）；
  // strike 积/和末尾要划去的 0 的个数（属性 st）。属性：r{k} 写出结果第 k 列（从右数）；rd 结果的小数点；c{k} 进位/退位；line 横线；dp 小数点对齐竖虚线高亮；ha{k}/hb{k} 高亮数位
  function drawVadd(o, P) {
    const cw = o.cw || 88, fs = o.fs || 100, op = o.op || '+';
    const sp = t => { t = String(t); const i = t.indexOf('.'); return i < 0 ? [t, ''] : [t.slice(0, i), t.slice(i + 1)]; };
    const A = sp(o.a), Bn = sp(o.b), R = sp(o.res || '');
    const F = Math.max(A[1].length, Bn[1].length, R[1].length), I = Math.max(A[0].length, Bn[0].length + 1, R[0].length);
    const cols = F + I, X = k => ((cols - 1) / 2 - k) * cw - (k < F ? 0 : cw * 0.22) + (F ? cw * 0.11 : 0);  // 第 k 列（从右数）中心，小数点处让出空隙
    const dotX = X(F) + cw * 0.39 + 4;
    const lh = fs * 1.15, cols2 = { a: C.ink, b: C.ink };
    const num = (N, y, key, pad, padK, col, prog = 1) => {
      let s = ''; const [ip, fp] = N;
      const digs = []; [...fp].forEach((ch, j) => digs.push([F - 1 - j, ch, j >= fp.length - pad])); [...ip].reverse().forEach((ch, i) => digs.push([F + i, ch, false]));
      for (const [k, ch, isPad] of digs) {
        const v = key === 'r' ? (P['r' + k] ?? 0) : 1, hk = key !== 'r' ? (P['h' + key + k] || 0) : 0, pk = isPad ? (P[padK] ?? 0) : 1;
        if (v <= 0 || pk <= 0) continue;
        if (hk > 0) s += `<circle cx="${X(k)}" cy="${y}" r="${fs * 0.52}" fill="#ffe066" opacity="${hk}"/>`;
        s += `<text x="${X(k)}" y="${y + (1 - v) * 24}" font-size="${fs}" ${FONT} fill="${isPad ? '#e8590c' : col}" text-anchor="middle" dominant-baseline="central" opacity="${Math.min(v, pk)}">${esc(ch)}</text>`;
      }
      const dv = key === 'r' ? (P.rd ?? 0) : 1;
      if (fp.length && dv > 0) s += `<circle cx="${dotX}" cy="${y + fs * 0.36}" r="${fs * 0.075}" fill="${key === 'r' ? C.red : col}" opacity="${dv}"/>`;
      return s;
    };
    const ya = -lh, yb = 0, yr = lh * 1.42;
    let s = '';
    if ((P.dp || 0) > 0) s += `<line x1="${dotX}" y1="${ya - fs * 0.7}" x2="${dotX}" y2="${yr + fs * 0.7}" stroke="${C.red}" stroke-width="5" stroke-dasharray="12 10" opacity="${P.dp}"/>`;
    s += num(A, ya, 'a', o.padA || 0, 'za', C.ink) + num(Bn, yb, 'b', o.padB || 0, 'zb', C.ink);
    s += `<text x="${X(cols - 1) - cw * 0.15}" y="${yb}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${op === '-' ? '−' : '+'}</text>`;
    const lk = P.line ?? 1, xl = X(cols - 1) - cw * 0.6, xr = X(0) + cw * 0.5;
    if (lk > 0) s += `<line x1="${xl}" y1="${fs * 0.78}" x2="${xl + (xr - xl) * lk}" y2="${fs * 0.78}" stroke="${C.ink}" stroke-width="8" stroke-linecap="round"/>`;
    s += num(R, yr, 'r', 0, '', C.red);
    for (const k in (o.carries || {})) {
      const v = P['c' + k] ?? 0, ch = o.carries[k];
      if (v > 0) s += ch === '·' ? `<circle cx="${X(+k)}" cy="${ya - fs * 0.62}" r="${fs * 0.07}" fill="${C.red}" opacity="${v}"/>`
        : `<text x="${X(+k) + cw * 0.36}" y="${fs * 0.56}" font-size="${fs * 0.38}" ${FONT} fill="${C.red}" text-anchor="middle" dominant-baseline="central" opacity="${v}">${esc(ch)}</text>`;
    }
    const st = P.st || 0;
    if (st > 0) for (let k = 0; k < (o.strike || 0); k++) s += `<line x1="${X(k) - cw * 0.35}" y1="${yr + fs * 0.35}" x2="${X(k) - cw * 0.35 + cw * 0.7 * st}" y2="${yr - fs * 0.35}" stroke="${C.ink}" stroke-width="7" stroke-linecap="round"/>`;
    return s;
  }

  // cubes：小正方体搭的立体（斜二测）。cells [[列,前后(0=最前),层(0=底)]…]，u 棱长，color。属性：hf_front/hf_top/hf_side 高亮那一面的全部面
  function drawCubes(o, P) {
    const u = o.u || 110, d = u * 0.45, col = o.color || '#ffa94d', cells = (o.cells || []).slice();
    const has = (c, r, l) => cells.some(q => q[0] === c && q[1] === r && q[2] === l);
    const mc = Math.max(...cells.map(q => q[0])) + 1, mr = Math.max(...cells.map(q => q[1])) + 1, ml = Math.max(...cells.map(q => q[2])) + 1;
    const ox = -(mc * u + mr * d) / 2, oy = (ml * u - mr * d) / 2;
    const P2 = (c, r, l) => [ox + c * u + r * d, oy - l * u - r * d];
    const face = (pts, fill, h) => `<polygon points="${pts.map(p => p.map(v => v.toFixed(1)).join(',')).join(' ')}" fill="${h > 0 ? '#ffe066' : fill}" stroke="${h > 0 ? C.red : C.ink}" stroke-width="${h > 0 ? 6 : 4}" stroke-linejoin="round"/>`;
    cells.sort((a, b) => (b[1] - a[1]) || (a[2] - b[2]) || (a[0] - b[0]));
    let s = '';
    for (const [c, r, l] of cells) {
      const f = [P2(c, r, l), P2(c + 1, r, l), P2(c + 1, r, l + 1), P2(c, r, l + 1)];
      if (!has(c, r, l + 1)) s += face([P2(c, r, l + 1), P2(c + 1, r, l + 1), P2(c + 1, r + 1, l + 1), P2(c, r + 1, l + 1)], shadeCol(col, 1.25), P.hf_top || 0);
      if (!has(c + 1, r, l)) s += face([P2(c + 1, r, l), P2(c + 1, r + 1, l), P2(c + 1, r + 1, l + 1), P2(c + 1, r, l + 1)], shadeCol(col, 0.8), P.hf_side || 0);
      if (!has(c, r - 1, l)) s += face(f, col, P.hf_front || 0);
    }
    return s;
  }

  // grid：方格纸。cols rows u（原点在左上角）；cells [[列,行,颜色?]…] 涂色小方格（属性 ck 0..1 出现）；axis {x:列线}|{y:行线} 对称轴（属性 ax 0..1 画出，红色虚线，伸出方格外）
  // dots [[列线,行线,"A"]…] 格点上的点和字母（属性 dk）
  function drawGrid(o, P) {
    const c = o.cols || 10, r = o.rows || 8, u = o.u || 70;
    let s = `<rect x="0" y="0" width="${c * u}" height="${r * u}" fill="#fff" stroke="#adb5bd" stroke-width="3"/>`;
    for (let i = 1; i < c; i++) s += `<line x1="${i * u}" y1="0" x2="${i * u}" y2="${r * u}" stroke="#ced4da" stroke-width="2"/>`;
    for (let j = 1; j < r; j++) s += `<line x1="0" y1="${j * u}" x2="${c * u}" y2="${j * u}" stroke="#ced4da" stroke-width="2"/>`;
    const ck = P.ck ?? 1;
    if (ck > 0) for (const [x, y, col] of (o.cells || [])) s += `<rect x="${x * u + 2}" y="${y * u + 2}" width="${u - 4}" height="${u - 4}" fill="${col || '#74c0fc'}" opacity="${0.85 * ck}"/>`;
    const ax = P.ax ?? 0, A = o.axis;
    if (A && ax > 0) {
      const ext = u * 0.8;
      s += A.x !== undefined ? `<line x1="${A.x * u}" y1="${-ext}" x2="${A.x * u}" y2="${-ext + (r * u + 2 * ext) * ax}" stroke="${C.red}" stroke-width="6" stroke-dasharray="20 12"/>`
                             : `<line x1="${-ext}" y1="${A.y * u}" x2="${-ext + (c * u + 2 * ext) * ax}" y2="${A.y * u}" stroke="${C.red}" stroke-width="6" stroke-dasharray="20 12"/>`;
    }
    const dk = P.dk ?? 1;
    if (dk > 0) for (const [x, y, lab] of (o.dots || [])) s += `<g opacity="${dk}"><circle cx="${x * u}" cy="${y * u}" r="11" fill="${C.red}"/>` + (lab ? `<text x="${x * u + 18}" y="${y * u - 22}" font-size="40" ${FONT} fill="${C.red}" dominant-baseline="central">${esc(lab)}</text>` : '') + `</g>`;
    return s;
  }


  // circcut：圆切拼成近似长方形（六上圆的面积）。r 半径，n 等份（偶数，默认 16）。属性：cut 0..1 画出分割半径；
  // k 0..1 从圆变成近似长方形（上半圆橙色→尖朝下，下半圆蓝色→尖朝上，交错拼成长 πr、宽 r）；lab 0..1 标出“πr”“r”。
  function drawCirccut(o, P) {
    const r = o.r || 200, n = o.n || 16, w = 360 / n, k = E.inOut(clamp(P.k || 0)), ck = P.cut ?? 1;
    const s0 = 2 * Math.PI * r / n, L = Math.PI * r;
    let s = '';
    for (let i = 0; i < n; i++) {
      const a0 = -90 + i * w, mid = a0 + w / 2, up = i < n / 2;
      const j = up ? 2 * i : 2 * (i - n / 2) + 1;
      const tx = up ? -L / 2 + s0 / 2 + (j / 2) * s0 : -L / 2 + s0 + ((j - 1) / 2) * s0, ty = up ? r / 2 : -r / 2;
      let d = (up ? 0 : 180) - mid; d = ((d + 540) % 360) - 180;
      const col = up ? '#ffa94d' : '#74c0fc';
      s += `<g transform="translate(${(tx * k).toFixed(2)},${(ty * k).toFixed(2)}) rotate(${(d * k).toFixed(2)})">` +
        `<path d="${sector(r, a0, a0 + w)}" fill="${col}" stroke="${C.ink}" stroke-width="${ck > 0 || k > 0 ? 3 : 0}" stroke-opacity="${Math.max(ck, k > 0 ? 1 : 0)}" stroke-linejoin="round"/></g>`;
    }
    if (k < 0.02) s += `<circle r="${r}" fill="none" stroke="${C.ink}" stroke-width="7"/>`;
    const lb = P.lab || 0;
    if (lb > 0) {
      const t = (x, y, txt, c) => `<text x="${x}" y="${y}" font-size="${o.fs || 56}" ${FONT} fill="${c}" text-anchor="middle" dominant-baseline="central" opacity="${lb}">${esc(txt)}</text>`;
      s += `<line x1="${-L / 2}" y1="${-r / 2 - 40}" x2="${L / 2 + s0 / 2}" y2="${-r / 2 - 40}" stroke="${C.red}" stroke-width="5" opacity="${lb}"/>` + t(0, -r / 2 - 80, o.top || '长 ≈ πr', C.red);
      s += `<line x1="${L / 2 + s0 / 2 + 30}" y1="${-r / 2}" x2="${L / 2 + s0 / 2 + 30}" y2="${r / 2}" stroke="#1971c2" stroke-width="5" opacity="${lb}"/>` + t(L / 2 + s0 / 2 + 90, 0, o.side || '宽 = r', '#1971c2');
    }
    return s;
  }

  // numline：数轴。from to（整数）step（刻度间隔，默认 1）u（每单位像素）label 每几个刻度写一个数（默认 1）。
  // pts:[{v,label,color}] 属性 p{i} 0..1 点出现（点上方写 label）；jumps:[{a,b,label,color}] 属性 j{i} 0..1 从 a 到 b 画弧线箭头（label 写在弧上）；
  // 属性 k 0..1 画出数轴、h0 高亮 0 点、hn 负数一侧涂浅红、hp 正数一侧涂浅蓝。
  function drawNumline(o, P) {
    const a = o.from ?? -5, b = o.to ?? 5, st = o.step || 1, u = o.u || 80, fs = o.fs || 44, k = P.k ?? 1;
    const X = v => (v - (a + b) / 2) * u, x0 = X(a) - u * 0.6, x1 = X(b) + u * 0.8;
    let s = '';
    if ((P.hn || 0) > 0 && a < 0) s += `<rect x="${x0}" y="-30" width="${X(0) - x0}" height="60" fill="#ffc9c9" opacity="${P.hn}"/>`;
    if ((P.hp || 0) > 0 && b > 0) s += `<rect x="${X(0)}" y="-30" width="${x1 - X(0)}" height="60" fill="#a5d8ff" opacity="${P.hp}"/>`;
    const xe = x0 + (x1 - x0) * k;
    s += `<line x1="${x0}" y1="0" x2="${xe}" y2="0" stroke="${C.ink}" stroke-width="6" stroke-linecap="round"/>`;
    if (k >= 0.99) s += `<path d="M${x1 + 4},0 l-28,-15 v30 z" fill="${C.ink}"/>`;
    let i = 0;
    for (let v = a; v <= b + 1e-9; v += st, i++) {
      const x = X(v); if (x > xe) break;
      s += `<line x1="${x}" y1="-14" x2="${x}" y2="14" stroke="${C.ink}" stroke-width="4"/>`;
      if (i % (o.label || 1) === 0) {
        const t = Math.round(v * 1000) / 1000, z = Math.abs(t) < 1e-9;
        s += `<text x="${x}" y="${fs * 1.0}" font-size="${fs}" ${FONT} fill="${z ? C.red : t < 0 ? '#c92a2a' : C.ink}" text-anchor="middle" dominant-baseline="central">${t < 0 ? '−' + (-t) : t}</text>`;
      }
    }
    if ((P.h0 || 0) > 0) s += `<circle cx="${X(0)}" cy="0" r="22" fill="none" stroke="${C.red}" stroke-width="6" opacity="${P.h0}"/>`;
    (o.jumps || []).forEach((J, i) => {
      const v = P['j' + i] || 0; if (v <= 0) return;
      const xa = X(J.a), xb = X(J.b), mx = (xa + xb) / 2, h = Math.min(160, Math.abs(xb - xa) * 0.35 + 40), col = J.color || '#2f9e44';
      const t2 = v, qx = xa + (mx - xa) * 2 * t2 * (1 - t2) + (xb - xa) * t2 * t2 * 0 , ex = xa + (xb - xa) * t2;
      s += `<path d="M${xa},-20 Q${mx},${-20 - h * 2} ${xb},-20" fill="none" stroke="${col}" stroke-width="5" stroke-dasharray="${(Math.abs(xb - xa) * 1.6).toFixed(0)}" stroke-dashoffset="${(Math.abs(xb - xa) * 1.6 * (1 - v)).toFixed(0)}"/>`;
      if (v >= 0.98) s += `<path d="M${xb},-20 l${xb > xa ? -22 : 22},-14 l${xb > xa ? 4 : -4},22 z" fill="${col}"/>`;
      if (J.label) s += `<text x="${mx}" y="${-20 - h - 30}" font-size="${fs * 0.9}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central" opacity="${v}">${esc(J.label)}</text>`;
    });
    (o.pts || []).forEach((p, i) => {
      const v = P['p' + i] || 0; if (v <= 0) return;
      const x = X(p.v), col = p.color || C.red;
      s += `<circle cx="${x}" cy="0" r="${14 * v + 2}" fill="${col}" opacity="${v}"/>`;
      if (p.label) s += `<text x="${x}" y="${-fs * 1.1}" font-size="${fs}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central" opacity="${v}">${esc(p.label)}</text>`;
    });
    return s;
  }


  // abacus：算盘（一上珠四下珠）。cols 档数（默认 4），vals [各档的数，从左到右]，labels 档下的字（默认 千百十个 取右边几个），u 档距。
  // 属性 v{i} 第 i 档（从左数）的数 0..9（数字可动画，取整拨珠）；nm 0..1 标出“框、梁、档、上珠、下珠”；hc{i} 高亮第 i 档。
  function drawAbacus(o, P) {
    const n = o.cols || 4, u = o.u || 130, bw = u * 0.78, bh = u * 0.3, W = n * u + u * 0.5, top = -u * 1.35, beam = -u * 0.45, bot = u * 2.05;
    const names = o.labels || ['万', '千', '百', '十', '个'].slice(-n);
    let s = `<rect x="${-W / 2}" y="${top}" width="${W}" height="${bot - top}" rx="18" fill="#fff4e6" stroke="#8d5a3b" stroke-width="16"/>`;
    s += `<rect x="${-W / 2}" y="${beam - 7}" width="${W}" height="14" fill="#8d5a3b"/>`;
    for (let i = 0; i < n; i++) {
      const x = -W / 2 + u * 0.75 + i * u, v = Math.max(0, Math.min(9, Math.round(P['v' + i] ?? (o.vals || [])[i] ?? 0)));
      const hc = P['hc' + i] || 0;
      if (hc > 0) s += `<rect x="${x - u * 0.47}" y="${top + 10}" width="${u * 0.94}" height="${bot - top - 20}" rx="12" fill="#ffe066" opacity="${0.6 * hc}"/>`;
      s += `<line x1="${x}" y1="${top + 8}" x2="${x}" y2="${bot - 8}" stroke="#5c3b24" stroke-width="6"/>`;
      const bead = (y, on, up) => `<ellipse cx="${x}" cy="${y}" rx="${bw / 2}" ry="${bh / 2}" fill="${on ? (up ? '#e03131' : '#2f9e44') : '#ced4da'}" stroke="${C.ink}" stroke-width="3"/>`;
      const upOn = v >= 5, lo = v % 5;
      s += bead(upOn ? beam - 7 - bh / 2 - 2 : top + 8 + bh / 2 + 4, upOn, true);
      for (let k = 0; k < 4; k++) {
        const on = k < lo, y = on ? beam + 7 + bh / 2 + 2 + k * (bh + 3) : bot - 8 - bh / 2 - 4 - (3 - k) * (bh + 3);
        s += bead(y, on, false);
      }
      s += `<text x="${x}" y="${bot + u * 0.42}" font-size="${u * 0.36}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(names[i] || '')}</text>`;
      if (o.showVal) s += `<text x="${x}" y="${top - u * 0.38}" font-size="${u * 0.42}" ${FONT} fill="${C.red}" text-anchor="middle" dominant-baseline="central" opacity="${P.sv ?? 1}">${v}</text>`;
    }
    const nm = P.nm || 0;
    if (nm > 0) {
      const tag = (x, y, tx, ty, t) => `<g opacity="${nm}"><line x1="${x}" y1="${y}" x2="${tx}" y2="${ty}" stroke="${C.red}" stroke-width="4"/><circle cx="${x}" cy="${y}" r="7" fill="${C.red}"/><text x="${tx}" y="${ty}" font-size="${u * 0.32}" ${FONT} fill="${C.red}" text-anchor="${tx < 0 ? 'end' : 'start'}" dominant-baseline="central" dx="${tx < 0 ? -8 : 8}">${t}</text></g>`;
      const x0 = -W / 2 + u * 0.75;
      s += tag(-W / 2, top + 40, -W / 2 - 40, top - 30, '框') + tag(W / 2 - 30, beam, W / 2 + 40, beam - 40, '梁') + tag(x0 + (n - 1) * u, bot - 30, W / 2 + 40, bot + 10, '档');
      s += tag(x0 + bw / 2 - 6, top + 8 + bh / 2 + 4, -W / 2 - 40, beam - 50, '上珠') + tag(x0 + bw / 2 - 6, bot - 8 - bh / 2 - 4, -W / 2 - 40, bot - 20, '下珠');
    }
    return s;
  }


  // split：分合图（数的分与合）。top 上面的数，parts [左, 右]（可多个），w 宽；属性 k 0..1 画出分叉线，p{i} 第 i 个部分出现（数字可换 t{i}）；up:true 倒过来画（合：两个数合成上面的数，上面的数在下）
  function drawSplit(o, P) {
    const fs = o.fs || 80, parts = o.parts || [], n = parts.length, w = o.w || 320, h = o.h || 170, k = P.k ?? 1, up = !!o.up;
    const ty = up ? h : 0, by = up ? 0 : h;
    const box = (x, y, t, col, op) => `<g opacity="${op}"><circle cx="${x}" cy="${y}" r="${fs * 0.72}" fill="#fff" stroke="${col}" stroke-width="6"/><text x="${x}" y="${y}" font-size="${fs}" ${FONT} fill="${col}" text-anchor="middle" dominant-baseline="central">${esc(t)}</text></g>`;
    let s = '';
    parts.forEach((t, i) => {
      const x = n === 1 ? 0 : -w / 2 + (w * i) / (n - 1);
      const y0 = ty + (up ? -fs * 0.72 : fs * 0.72), y1 = by + (up ? fs * 0.72 : -fs * 0.72);
      if (k > 0) s += `<line x1="0" y1="${y0}" x2="${(x * k).toFixed(1)}" y2="${(y0 + (y1 - y0) * k).toFixed(1)}" stroke="${C.ink}" stroke-width="6" stroke-linecap="round"/>`;
      const v = P['p' + i] ?? 0;
      if (v > 0) s += box(x, by, P['t' + i] ?? t, i % 2 ? '#1c7ed6' : '#e8590c', v);
    });
    s += box(0, ty, P.top ?? o.top, C.ink, P.tk ?? 1);
    return s;
  }

  // counter：计数器（几根杆，珠子一颗一颗叠上去）。cols 杆数，vals 各杆珠子数（从左到右），labels 杆下的字（默认 …百位 十位 个位），u 杆距。
  // 属性 v{i} 第 i 杆珠子数（数字可动画，取整），hc{i} 高亮某杆
  function drawCounter(o, P) {
    const n = o.cols || 2, u = o.u || 170, bh = o.bh || 30, H = bh * 10 + 40, W = n * u;
    const names = o.labels || ['千位', '百位', '十位', '个位'].slice(-n), cols = ['#7048e8', '#e03131', '#1c7ed6', '#2f9e44'].slice(-n);
    let s = `<rect x="${-W / 2 - 20}" y="${H / 2}" width="${W + 40}" height="34" rx="10" fill="#8d5a3b"/>`;
    for (let i = 0; i < n; i++) {
      const x = -W / 2 + u / 2 + i * u, v = Math.max(0, Math.min(10, Math.round(P['v' + i] ?? (o.vals || [])[i] ?? 0))), hc = P['hc' + i] || 0;
      if (hc > 0) s += `<rect x="${x - u * 0.45}" y="${-H / 2 - 20}" width="${u * 0.9}" height="${H + 60}" rx="14" fill="#ffe066" opacity="${0.6 * hc}"/>`;
      s += `<line x1="${x}" y1="${-H / 2}" x2="${x}" y2="${H / 2}" stroke="#5c3b24" stroke-width="7" stroke-linecap="round"/>`;
      for (let k = 0; k < v; k++) s += `<ellipse cx="${x}" cy="${H / 2 - bh / 2 - 2 - k * bh}" rx="${u * 0.3}" ry="${bh * 0.46}" fill="${cols[i]}" stroke="${C.ink}" stroke-width="3"/>`;
      s += `<text x="${x}" y="${H / 2 + 80}" font-size="${o.fs || 44}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(names[i] || '')}</text>`;
    }
    return s;
  }

  // cylnet：圆柱侧面展开。r 底面半径(px) h 高(px)；属性 k 0..1 从圆柱展开成长方形（长 = 底面周长 2πr，宽 = 高），
  // caps 0..1 两个底面圆移到长方形上下（表面积展开图），lab 0..1 标出“底面周长”“高”（top/side 改文字）；slant:true 斜着剪开展成平行四边形
  function drawCylnet(o, P) {
    const r = o.r || 90, h = o.h || 260, k = E.inOut(clamp(P.k || 0)), e = r * 0.32, col = o.color || '#74c0fc';
    const W = 2 * r + (2 * Math.PI * r - 2 * r) * k, ex = e * (1 - k), sl = o.slant ? h * 0.45 * k : 0;
    let s = `<path d="M${-W / 2 + sl},${-h / 2} L${-W / 2},${h / 2} ${ex > 1 ? `A${W / 2},${ex} 0 0 0 ${W / 2},${h / 2}` : `L${W / 2},${h / 2}`} L${W / 2 + sl},${-h / 2} ${ex > 1 ? `A${W / 2},${ex} 0 0 0 ${-W / 2 + sl},${-h / 2}` : 'Z'}" fill="${col}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`;
    const cp = P.caps || 0;
    if (k < 0.5 && cp <= 0) s += `<ellipse cx="0" cy="${-h / 2}" rx="${W / 2}" ry="${ex}" fill="${shadeCol(col, 1.2)}" stroke="${C.ink}" stroke-width="5" opacity="${1 - k * 2}"/>`;
    if (cp > 0) for (const sg of [-1, 1]) s += `<circle cx="${(o.capX ?? (W / 2 - r * 1.15)) * cp}" cy="${sg * (h / 2 + r) * cp}" r="${r}" fill="${shadeCol(col, 1.2)}" stroke="${C.ink}" stroke-width="5" opacity="${cp}"/>`;
    const lb = P.lab || 0;
    if (lb > 0) {
      const t = (x, y, txt, c, a = 'middle') => `<text x="${x}" y="${y}" font-size="${o.fs || 46}" ${FONT} fill="${c}" text-anchor="${a}" dominant-baseline="central" opacity="${lb}">${esc(txt)}</text>`;
      const ly = cp > 0 ? -h / 2 - 30 : h / 2 + 40, ty2 = cp > 0 ? -h / 2 - 75 : h / 2 + 85;  // 有底面圆时（圆在右端）标注放到长方形上方左边
      s += `<line x1="${-W / 2}" y1="${ly}" x2="${cp > 0 ? W / 2 - r * 2.4 : W / 2}" y2="${ly}" stroke="${C.red}" stroke-width="5" opacity="${lb}"/>` + t(cp > 0 ? -W / 2 : 0, ty2, o.bottom || '长 = 底面周长', C.red, cp > 0 ? 'start' : 'middle');
      s += `<line x1="${W / 2 + sl + 30}" y1="${-h / 2}" x2="${W / 2 + 30}" y2="${h / 2}" stroke="#1971c2" stroke-width="5" opacity="${lb}"/>` + t(W / 2 + 50, 0, o.side || '宽 = 高', '#1971c2', 'start');
    }
    return s;
  }

  // tank：装水的容器（正面看，长方体或量杯）。w h（px），lv 水位 0..1（可动画），unit 量杯刻度个数（>0 画刻度和 label 数字 marks[]）；
  // obj {kind:'stone'|'cube', size} 属性 ok 0..1 物体从上方放入水中；属性 hl 0..1 高亮升高的那一段水（hlFrom 原水位）
  function drawTank(o, P) {
    const w = o.w || 360, h = o.h || 420, lv = clamp(P.lv ?? o.lv ?? 0.4), x0 = -w / 2, y0 = -h / 2;
    let s = `<rect x="${x0}" y="${y0 + h * (1 - lv)}" width="${w}" height="${h * lv}" fill="#74c0fc" opacity="0.75"/>`;
    if ((P.hl || 0) > 0 && o.hlFrom !== undefined) s += `<rect x="${x0}" y="${y0 + h * (1 - lv)}" width="${w}" height="${h * Math.max(0, lv - o.hlFrom)}" fill="#ffd43b" opacity="${0.7 * P.hl}"/>`;
    if (o.obj && (P.ok || 0) > 0) {
      const z = o.obj.size || 110, yy = -h / 2 - z - 40 + (h - z / 2 - 6 + 40 + z / 2) * E.inOut(clamp(P.ok)) - 0;
      const yb = Math.min(yy, h / 2 - z / 2 - 6);
      s += o.obj.kind === 'cube' ? `<rect x="${-z / 2}" y="${yb - z / 2}" width="${z}" height="${z}" fill="#ffa94d" stroke="${C.ink}" stroke-width="4"/>`
        : `<ellipse cx="0" cy="${yb}" rx="${z * 0.62}" ry="${z * 0.45}" fill="#868e96" stroke="${C.ink}" stroke-width="4"/>`;
    }
    s += `<path d="M${x0},${y0 - 20} L${x0},${y0 + h} L${x0 + w},${y0 + h} L${x0 + w},${y0 - 20}" fill="none" stroke="${C.ink}" stroke-width="8" stroke-linejoin="round"/>`;
    const n = o.unit || 0;
    for (let i = 1; i <= n; i++) { const y = y0 + h - (h * i) / n;
      s += `<line x1="${x0}" y1="${y}" x2="${x0 + 30}" y2="${y}" stroke="${C.ink}" stroke-width="3"/>`;
      if (o.marks && o.marks[i - 1] !== undefined) s += `<text x="${x0 - 14}" y="${y}" font-size="${o.fs || 32}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">${esc(o.marks[i - 1])}</text>`; }
    return s;
  }

  // balance：天平。w 横梁长；tilt -1..1（属性可动画，正数右边低）；left/right 盘上的文字或物品数（items 字符串，如“●●●”）
  function drawBalance(o, P) {
    const w = o.w || 560, t = clamp(P.tilt ?? 0, -1, 1), a = t * 14 * Math.PI / 180, ph = 140;
    const ex = (w / 2) * Math.cos(a), ey = (w / 2) * Math.sin(a);
    let s = `<path d="M-120,${ph + 120} L120,${ph + 120} L30,${ph + 90} L10,-10 L-10,-10 L-30,${ph + 90} Z" fill="#adb5bd" stroke="${C.ink}" stroke-width="5"/>`;
    s += `<line x1="${-ex}" y1="${-ey}" x2="${ex}" y2="${ey}" stroke="${C.ink}" stroke-width="12" stroke-linecap="round"/><circle r="14" fill="${C.red}"/>`;
    for (const [sg, txt] of [[-1, P.left ?? o.left], [1, P.right ?? o.right]]) {
      const x = sg * ex, y = sg * ey;
      s += `<line x1="${x}" y1="${y}" x2="${x - 70}" y2="${y + ph}" stroke="${C.ink}" stroke-width="3"/><line x1="${x}" y1="${y}" x2="${x + 70}" y2="${y + ph}" stroke="${C.ink}" stroke-width="3"/>`;
      s += `<path d="M${x - 110},${y + ph} Q${x},${y + ph + 50} ${x + 110},${y + ph}" fill="#ffe8cc" stroke="${C.ink}" stroke-width="5"/>`;
      if (txt) s += `<text x="${x}" y="${y + ph - 28}" font-size="${o.fs || 48}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${esc(txt)}</text>`;
    }
    return s;
  }

  // plot：坐标图（正比例/反比例）。w h（px），xmax ymax，xstep ystep，xname yname；pts [[x,y],…] 属性 p{i} 描点；
  // inv:k 反比例精确画 y=k/x；line:"lin"|"curve" 属性 k 0..1 连线（lin=过原点直线连到最后一点，curve=按点连成光滑曲线）；属性 g0 坐标轴出现（默认 1）；dash:true 点到轴的虚线
  function drawPlot(o, P) {
    const w = o.w || 700, h = o.h || 560, xm = o.xmax || 10, ym = o.ymax || 10, xs = o.xstep || 1, ys = o.ystep || 1, fs = o.fs || 34;
    const X = v => -w / 2 + (v / xm) * w, Y = v => h / 2 - (v / ym) * h;
    let s = `<g opacity="${P.g0 ?? 1}">`;
    for (let v = xs; v <= xm + 1e-9; v += xs) s += `<line x1="${X(v)}" y1="${Y(0)}" x2="${X(v)}" y2="${Y(ym)}" stroke="#dee2e6" stroke-width="2"/><text x="${X(v)}" y="${Y(0) + fs}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="middle" dominant-baseline="central">${+v.toFixed(2)}</text>`;
    for (let v = ys; v <= ym + 1e-9; v += ys) s += `<line x1="${X(0)}" y1="${Y(v)}" x2="${X(xm)}" y2="${Y(v)}" stroke="#dee2e6" stroke-width="2"/><text x="${X(0) - 14}" y="${Y(v)}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">${+v.toFixed(2)}</text>`;
    s += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(xm) + 30}" y2="${Y(0)}" stroke="${C.ink}" stroke-width="5"/><path d="M${X(xm) + 44},${Y(0)} l-22,-11 v22 z" fill="${C.ink}"/>`;
    s += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(0)}" y2="${Y(ym) - 30}" stroke="${C.ink}" stroke-width="5"/><path d="M${X(0)},${Y(ym) - 44} l-11,22 h22 z" fill="${C.ink}"/>`;
    s += `<text x="${X(0) - 14}" y="${Y(0) + fs}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">0</text>`;
    if (o.xname) s += `<text x="${X(xm) + 40}" y="${Y(0) + fs * 1.1}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="end" dominant-baseline="central">${esc(o.xname)}</text>`;
    if (o.yname) s += `<text x="${X(0) + 16}" y="${Y(ym) - 40}" font-size="${fs}" ${FONT} fill="${C.ink}" text-anchor="start" dominant-baseline="central">${esc(o.yname)}</text>`;
    s += '</g>';
    const pts = o.pts || [], k = clamp(P.k || 0), col = o.color || C.red;
    if (k > 0 && pts.length > 1) {
      let d;
      if (o.inv) { const x0 = Math.max(o.inv / ym, pts[0][0]), x1 = pts[pts.length - 1][0]; d = '';  // 反比例：精确画 y = inv / x
        for (let i = 0; i <= 80; i++) { const x = x0 + (x1 - x0) * i / 80; d += `${i ? 'L' : 'M'}${X(x).toFixed(1)},${Y(o.inv / x).toFixed(1)}`; } }
      else if (o.line === 'curve') { d = `M${X(pts[0][0])},${Y(pts[0][1])}`; for (let i = 1; i < pts.length; i++) {  // Catmull-Rom
        const p0 = pts[Math.max(0, i - 2)], p1 = pts[i - 1], p2 = pts[i], p3 = pts[Math.min(pts.length - 1, i + 1)];
        const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
        d += ` C${X(c1[0])},${Y(c1[1])} ${X(c2[0])},${Y(c2[1])} ${X(p2[0])},${Y(p2[1])}`; } }
      else { const L = pts[pts.length - 1]; d = `M${X(0)},${Y(0)} L${X(L[0])},${Y(L[1])}`; }
      s += `<path d="${d}" fill="none" stroke="${col}" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${(1 - k).toFixed(3)}"/>`;
    }
    pts.forEach((p, i) => { const v = P['p' + i] || 0; if (v <= 0) return;
      if (o.dash) s += `<path d="M${X(p[0])},${Y(0)} V${Y(p[1])} H${X(0)}" fill="none" stroke="${col}" stroke-width="3" stroke-dasharray="8 6" opacity="${v * 0.8}"/>`;
      s += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${11 * v}" fill="${col}"/>`; });
    return s;
  }

  const DRAW = { pie: drawPie, rect: drawRect, frac: drawFrac, text: drawText, mark: drawMark, board: drawBoard, arrow: drawArrow,
                 math: drawMath, solid: drawSolid, eye: drawEye, vmul: drawVmul, ruler: drawRuler, geo: drawGeo, angle: drawAngle,
                 tri: drawTri, boxes: drawBoxes, items: drawItems, boat: drawBoat,
                 protractor: drawProtractor, bars: drawBars, table: drawTable, poly: drawPoly, lmul: drawLmul,
                 vadd: drawVadd, cubes: drawCubes, grid: drawGrid, vdiv: drawVdiv, clock: drawClock, compass: drawCompass, circcut: drawCirccut, numline: drawNumline, abacus: drawAbacus, split: drawSplit, counter: drawCounter, cylnet: drawCylnet, tank: drawTank, balance: drawBalance, plot: drawPlot };

  // ---------------- 主持人头像 ----------------
  function hosts(t) {
    const who = (B.lines.find(l => t >= l.start - 0.08 && t <= l.end + 0.12) || {}).who;
    if (B.pip) {  // 画中画：底部相框（3D 配音镜头由 ffmpeg 叠进框里），上沿两个名牌，说话的亮起
      const p = B.pip;
      let s = `<rect x="${p.x - 12}" y="${p.y - 12}" width="${p.w + 24}" height="${p.h + 24}" rx="40" fill="#ffffff" filter="url(#sh)"/>`;
      for (const [k, name, col, x] of [['柚', '柚柚', C.yy, p.x + 70], ['墨', '墨点儿', C.md, p.x + p.w - 80]]) {
        const on = who === k, w = name.length * 38 + 44;
        s += `<g transform="translate(${x},${p.y - 52}) scale(${on ? 1.08 : 0.9})" opacity="${on ? 1 : 0.55}">` +
             `<rect x="${-w / 2}" y="-28" width="${w}" height="56" rx="28" fill="${col}" stroke="#fff" stroke-width="4"/>` +
             `<text x="0" y="1" font-size="34" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${name}</text></g>`;
      }
      return s;
    }
    if (B.hosts === false) return '';
    let s = '';
    for (const [k, x, name, col] of [['柚', 170, '柚柚', C.yy], ['墨', 910, '墨点儿', C.md]]) {
      const on = who === k;
      const bob = on ? -8 * Math.abs(Math.sin(t * Math.PI * 3.2)) : 0, sc = on ? 0.95 : 0.8;
      s += `<g transform="translate(${x},${1360 + bob}) scale(${sc})" opacity="${on ? 1 : 0.7}">`;
      s += `<circle r="108" fill="${col}" opacity="${on ? 1 : 0.5}"/>`;
      s += `<image href="av_${k === '柚' ? 'yy' : 'md'}.png" x="-100" y="-100" width="200" height="200" clip-path="url(#avclip)"/>`;
      s += `<rect x="-78" y="92" width="156" height="58" rx="29" fill="${col}"/><text x="0" y="122" font-size="36" ${FONT} fill="#fff" text-anchor="middle" dominant-baseline="central">${name}</text></g>`;
    }
    return s;
  }

  function header() {
    if (!B.header) return '';
    const txt = B.header, w = [...txt].length * 44 + 80;
    return `<rect x="${540 - w / 2}" y="96" width="${w}" height="76" rx="38" fill="#ffffff" stroke="#f0c98a" stroke-width="4"/>` +
      `<text x="540" y="136" font-size="40" ${FONT} fill="#b0651c" text-anchor="middle" dominant-baseline="central">${esc(txt)}</text>`;
  }

  // ---------------- 入口 ----------------
  window.load = beat => {
    B = beat; TR = {};
    const defs = document.getElementById('defs');
    defs.querySelectorAll('pattern[id^=pz_]').forEach(e => e.remove());
    for (const o of B.objs) {
      o.init = { x: o.x || 0, y: o.y || 0, s: o.s || 1, spin: o.spin || 0, sx: o.sx ?? 1, op: o.hidden ? 0 : 1, pop: 1, n: o.n || 1, cuts: o.cuts || null,
                 rows: o.rows || null, cols: o.cols || null, parts: o.parts || null, cutk: 1, sep: o.sep || 0 };
      if (o.type === 'frac' && o.build) Object.assign(o.init, { line: 0, num: 0, den: 0 });
      if ((o.type === 'board' || o.type === 'math') && o.build) o.lines.forEach((_, i) => { o.init['l' + i] = 0; });
      for (const k in o) if (typeof o[k] === 'number' && !(k in o.init) && !(o.type === 'frac' && (k === 'num' || k === 'den'))) o.init[k] = o[k];  // frac 的 num/den 是数字时别当成出现进度  // 对象上写的数字属性都可作初值（e1/ext/k…）
      if (o.type === 'table' && o.build) o.rows.forEach((_, i) => { o.init['l' + i] = 0; });
      if (o.type === 'bars' && o.build) { o.init.ax = 0; o.init.v = 0; o.cats.forEach((_, k) => { o.init['g' + k] = 0; }); }
      for (const i of (o.shaded || [])) o.init['s' + i] = 1;
      if (o.type === 'pie' && o.fill === 'pizza') defs.insertAdjacentHTML('beforeend', pizzaPattern(o));
    }
    for (const s of [...B.steps].sort((a, b) => a.t - b.t)) expand(s);
    for (const id in TR) for (const p in TR[id]) TR[id][p].sort((a, b) => a.t - b.t);
    document.getElementById('head').innerHTML = header();
    return true;
  };

  window.seek = t => {
    let s = '';
    for (const o of B.objs) {
      const P = props(o, t);
      if (P.op <= 0.001) continue;
      const sc = P.s * (0.55 + 0.45 * P.pop) * (1 + 0.1 * (P.p || 0));  // pulse 对所有对象都有效（整体轻跳）
      s += `<g transform="translate(${P.x},${P.y}) rotate(${(P.spin || 0).toFixed(2)}) scale(${(sc * (P.sx ?? 1)).toFixed(4)},${sc.toFixed(4)})" opacity="${clamp(P.op).toFixed(3)}">${DRAW[o.type](o, P)}</g>`;
    }
    const wd = document.getElementById('world');
    wd.setAttribute('transform', B.pip ? 'translate(54,30) scale(0.9)' : '');
    wd.innerHTML = s;
    document.getElementById('hosts').innerHTML = hosts(t);
  };
  window.SCENE_READY = true;
})();
