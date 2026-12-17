# 课文动画视频工厂

把小学语文 / 数学 / 英语课文做成视频。用户会直接粘贴课文原文，Claude 按下面的流程快速出片。

## 当前主线：写实 AI 视频（默认只出竖屏 1080×1920）
用户要“像真人、真实场景，活灵活现”，不要卡通。画面由 Agnes AI 生成，我负责原文配音/字幕/配乐/剪辑：
- 接口：`engine/agnes.py`。key 写在仓库根目录 `.env`，**不进 git**。
  - 主账号：`AGNES_API_KEY` / `AGNES_BASE`（https://api.agnes-ai.cn/v1）。
  - 并行账号：`AGNES_API_KEY_2` / `AGNES_BASE_2`（apihub.agnes-ai.com）。每个账号开 2 个线程，镜头不会重复提交。
  - 模型：`AGNES_VIDEO_MODEL=agnes-video-2.5-flash`。default 分组的 sk- key 调它按 ¥0 计费（任务 quota=0）。apk- key 属于 AgentPlan-Lite 套餐，会扣 Credits。
  - 文生图：`POST /images/generations`，模型 agnes-image-2.5-flash，720x1280。
  - 视频：`POST /videos`，查询用 `GET /videos/{id}`，完成后视频地址在 `metadata.url`。
  - 视频参数：`mode=keyframe` 加 `first_frame` 是图生视频；`seconds` 是 "4"–"12" 的字符串；`size` 只能是 "720P"；`aspect_ratio` 用 "9:16"（**keyframe 模式不能带 aspect_ratio**，2026-11-26 起接口报 400；agnes.py 已自动去掉，输出 720x1260 跟随首帧）。
  - 本机 mihomo 是 TUN 全局模式（clash-update-sub 每天 04:36 强制 mode=global），代理出口连 api.agnes-ai.cn 报
    `SSL: WRONG_VERSION_NUMBER`（2026-12-02 起）。`.env` 写 `AGNES_DIRECT_HOSTS=agnes-ai.cn`，agnes.py 对这些域名用阿里 DoH
    解析真实 IP、绑 eth0 直连，其余流量照旧走代理；不要去改 mihomo 配置。
    shell 环境带 `HTTPS_PROXY=127.0.0.1:7890` 时 urllib 会先连代理、直连补丁失效（同样报 WRONG_VERSION_NUMBER，2026-12-03）：agnes.py 已自动把直连域名加进 no_proxy。
    shell 环境还带 `ALL_PROXY=socks5://…` 时，faster-whisper 加载模型会让 huggingface 联网检查、报缺 socksio（2026-12-03）：
    kp3d 的 ASR 直接失败；build_ai 的 speechscan 失败不报错，但整课环境音变成 0/N（看合成日志“环境音：x/N”）。
    两处调用已去掉 all_proxy 并设 HF_HUB_OFFLINE=1（模型在 ~/.cache/huggingface）。
  - 免费通道经常返回 video_queue_full，脚本每 45 秒自动重试。
  - 每个镜头约 4 分钟。一课 26 个镜头，单账号约 2 小时。
  - 结果按请求 hash 缓存在 `<课>/.cache/gen/`，任何模型生成过的都会复用。
- 分镜：`<课>/shots.json`——`style`/`video_style` 统一画风，`cast` 是固定角色描述（保证各镜头人物一致，
  用 `{han}` 这类占位引用），`shots[]` 每个镜头 `at`（句序号+词 或 秒；负数=距结尾）、`clip`(5/10 秒)、
  `image`（首帧图提示词）、`motion`（运动提示词）；单个镜头可写 `image_style` 覆盖统一画风（如室内课里的户外自然镜头）。画面里不出现文字。儿童服装要得体、不露腰。
  文生图审核：提示词含 “Tibet/Tibetan” 会被整课拒绝（六下《藏戏》，2026-12-04），改写 “Xizang plateau / Zang opera / Zang monk” 可过；
  泛泛的 “Soldiers standing solemnly” 也可能被拒，写具体（服装、地点、动作）。
- 出片：`python3 engine/build_ai.py <课目录>`；`--images` 只出首帧图 + 联系表（先检查再花钱生成视频）；
  `--no-video` 用首帧图慢推占位预览节奏；`--regen id1,id2` 重做镜头；`--regen-video id` 只重做视频；`--wait-quota` 额度不足或排队时自动等待重试（批量时都加上）。
- 合成临时文件：`<课>/.cache/ai_build` 是指向 `/root/data/disk/gv-build/<学科>/<册>/<课>` 的软链接（系统盘紧张，新课也要这样建）。
  `<课>/.cache/gen`（AI 镜头缓存，一册 5–8GB）也软链到 `/root/data/disk/gv-gen/<学科>/<册>/<课>`：四下起新课一开始就建；六上已迁移（2026-11-27，系统盘只剩 2GB）。
  xfade 分组（每组 ≤6 路）拼接，峰值内存约 2GB；一次拼 30+ 路曾把 8GB 机器 OOM 卡死。
- 合成：每个镜头按句子时长裁切/最多 0.74 倍慢放，0.6s 交叉淡化；字幕是 ASS 卡拉 OK（`engine/subtitle_ass.py`，霞鹜文楷）。
- **配音：默认豆包语音合成 2.0**（`engine/tts.py`，`.env` 的 `DOUBAO_TTS_API_KEY`；音色名不以 zh-CN- 开头就走豆包）。
  **语速：用户要求以后所有课文都放慢一点（“太快了听不清”，2026-11-24）。**
  四至六年级旁白用 `-12%`（豆包成人音色 +0% 时约 4.3 字/秒，-12% 约 3.8–4.0 字/秒）；一至三年级用 `-6%`～`-8%`。
  不要再写“越说越快”“急促”这类语气。改完语速要重查镜头时长（≤15.6 秒）。
  sent_style、角色、台词的 rate 是绝对值，不是在旁白上叠加，所以要跟着同幅度往下平移（见 `六年级上册/_cfg/mkscript.py` 的 shift_rates）。
  pitch 对豆包无效。旁白默认 `zh_female_vv_uranus_bigtts`（Vivi）。
  角色常用：少年 `zh_male_shaonianzixin`、青年男 `zh_male_ruyaqingnian`、成熟男 `zh_male_m191` / `zh_male_yuanboxiaoshu`、
  知性女 `zh_female_zhixingnv`、可爱女孩 `zh_female_mengyatou`、童声 `zh_male_tiancaitongsheng`、温柔妈妈 `zh_female_wenroumama`、
  婆婆 `zh_female_popo`（都要加 `_uranus_bigtts` 后缀）。女角色多时旁白换男声（如 m191）。
  豆包不返回拼音，多音字靠 `tts_replace` 换同音字（长着→涨着、没过→末过、朝阳→招阳、盛饭→承饭、重瓣→虫瓣 等）。
  用豆包时 `recite` 吟诵加工自动跳过（切段插静音会卡顿），古诗整句交给豆包读。三上 16–26 课已换成豆包（edge 旧版已删除）。
- **声情并茂（豆包 2.0 语气指令）**：`tts.synth(..., ctx=)` 把指令放进 `additions.context_texts`（不会被读出来，逐字时间戳照常）。
  script.json：`context` 旁白整课基调（片名也用它）；`roles[名].context` 角色默认语气；`quotes[i]` 可写成
  `{"role":"刘胡兰","context":"坚定、毫不畏惧","rate":"-5%"}` 给单句台词定语气；`sent_style {"句序号": {"context","rate"}}`
  只标高潮/转折/抒情的关键句（每课 3–8 句，语速 -15%~+8%）。音色按题材选：童话儿歌 vv/mengyatou，写景 vv/zhixingnv，
  历史英雄与古诗文 m191/yuanboxiaoshu，第一人称少年 shaonianzixin，科普 ruyaqingnian。二上、四上全册已按此配音（2026-11-21）。
  句内换行（诗行）送豆包前会去掉（标点后直接删，否则换全角空格），否则换行后的逐字时间戳会挤成一团、镜头锚点错位（2026-11-21 修）。
  豆包读低年级儿歌常一字一拍、时长每次合成都有浮动，镜头锚点一律以重新 build_timing 后的结果为准。
  配音时长变了：先查镜头是否超过约 16 秒（clip 12 秒 × 最多 1.35 倍慢放），否则末尾会定格，需要加镜头。
- 节奏：句间 1.0s、段间 1.6s（约每课比初版慢 12%）。
- 音效只用自然声（bell/birds），不要 pop/sparkle 这类卡通音效。
- **环境音**：合成时自动把每个 AI 镜头自带的现场声（雨、风、水、动物叫、人群声）按镜头时间铺成环境音轨，
  响度归一到约 -26dB、配音时压低（`build_ai.build_ambience`）。视频模型偶尔生成英文台词，
  先用 `.venv-asr`（faster-whisper，不进 git）跑 `engine/speechscan.py` 检测并静音人声。
  script.json：`amb_volume`（默认 0.7，0 关闭）、`amb_mute`: [镜头id]。shots.json 的 video_style 要写
  “Audio: realistic natural ambient sound effects…; no speech, no dialogue, no music”。
  音效括号里**不要列 fire**（旧写法 “wind, rain, water, fire, …” 会让模型在雨景、雪景里凭空生火堆），改写成
  “(only sounds of things already visible in the scene, e.g. wind, rain, water, birds, footsteps, rustling leaves) … do not add fire, flames, smoke or any new objects that are not in the first frame”（一上起用；2026-11-22）。
- **多角色配音**（script.json）：`roles` = {角色名: {voice, rate, pitch}}，`quotes` = 按出现顺序给每个外层“…”指定说话人
  （null = 旁白读，用于拟声词“唰唰”、强调用的引号如“侦察”）。数量必须等于正文里 “ 的个数（跨段引语：新段开头的 “ 如果上一段引号未闭合，算续引、不计数，沿用同一说话人；《池子与河流》，2026-11-26）。引号里的话用角色音色，
  其余用旁白音色，拼成一句一个 wav；字幕不变。可用音色：Xiaoxiao(女旁白) Xiaoyi(活泼女孩) Yunxi(少年/青年男)
  Yunxia(小男孩) Yunyang(沉稳男) Yunjian(有力男)，再用 pitch/rate 区分同音色角色。第一人称男孩课文旁白可用 Yunxi。
- **BGM 风格**（script.json `bgm`）：`folk` 自然风光（五声音阶）/ `playful` 童话寓言（轻快跳音）/
  `poetic` 古诗文言（古筝式拨弦）/ `solemn` 历史英雄（小调、低沉）。
- **吟诵**（script.json `recite`）：古诗 `{"style":"poem"}`——七言 2|2|3、五言 2|3 小停顿，半句间停 0.55s，
  半句末字 atempo 拖长（0.72）；文言文 `{"style":"prose"}`——按标点分半句，四字 2|2，末字拖长 0.8。
  edge-tts 对诗句只给整句边界，逐字时刻用能量低谷估计（`build.recite_synth`）。古诗、文言文课都要开。
- **多音字**：`tts_replace` {原词: 等长同音词}，只改送 TTS 的文字，字幕不变（如 挑促织→窕促织，稍息→哨息）。
- **批量流水线**：scratchpad 里的 pipeline.sh——每课先 `--wait-quota --workers 2 --gen-only` 生成，生成完立刻后台合成
  （`--no-video`），同时开始下一课生成。限流（429 rate exceeds）时指数退避 60→300s；video_queue_full 每 20–30s 重试。
  只有提交视频（POST /videos）限流，每个 key 约 90 秒 1 条；查询/图片不限：agnes.py 只给提交加了按账号闸门（.env AGNES_MIN_INTERVAL=90），
  每个 key 同时跑 2 个任务（AGNES_WORKERS=2），多开 key 也能提速；同一用户的多个 key 不要叠加（会一起被限流）。
  提交闸门跨进程共享（`/run/lock/agnes_gate_<keyhash>` + flock，2026-11-22），可以同时开 2 个生成进程（gen.sh + gen2.sh 共用队列）：
  课小、镜头少于“key 数 × 2”时单进程大部分账号空闲。生成和合成一直是并行的（生成完一课立刻开始下一课，合成在另一条队列里串行）。
  **夜间策略已取消（2026-12-03 用户要求全天同一策略）**：`.env` 里 `AGNES_NIGHT_HOURS=0-0`（没有夜间时段），
  `AGNES_NIGHT_INTERVAL=90`、`AGNES_NIGHT_WORKERS=3` 也改成和白天一样（已在跑的旧进程现读这两个值）。全天提交间隔 90 秒、每个 key 并发 `AGNES_WORKERS=3`。
  并发上限是跨进程的槽位锁（`/run/lock/agnes_slot_<keyhash>_<i>`，`agnes.slot`），`--wait-quota` 时镜头按空闲槽位动态分配账号。
  **插队**：进程带环境变量 `AGNES_PRIORITY=1` 运行时，在 /run/lock 写 `agnes_prio_<pid>`，其他进程不再占新槽（已占的做完才放），
  优先进程独占全部账号；进程退出自动恢复（2026-12-02 加；已在跑的旧进程要重启才认，build_ai 有断点续跑，重启不浪费）。

下面的 SVG 动画流程（scene.html + build.py 渲染）保留作备用，横屏也暂不做。

## 知识点视频（主线：3D 动画对话，`engine/kp3d/`）
用户定的风格：类似皮克斯的 3D 毛绒动画，知识点放在两个角色的**自然对话**里讲，不要照本宣科；声音由视频模型原生生成（对口型、像真人对话）。
- 固定角色（原创，`knowledge/_cast/cast.json`）：**柚柚**（白色小兔女孩，柚绿毛线帽带叶子，黄色雨衣，讲解担当）、
  **墨点儿**（小企鹅，头顶毛笔尖形卷毛，红围巾，踩坑担当：写错、读错，让柚柚纠正）。每个镜头的首帧图都把定妆图 `ref_url` 作为参考图
  （agnes `extra={"image": url}`）传入，角色长相才能一致；本地备份是 `cast_ref.png`。不要模仿任何现有 IP（用户给的参考图是别家形象）。
- 脚本：`<课>/epN_3d.json`——`ep_title`、`shots[]`：`scene`（首帧图）、`action`、`lines` [[柚|墨, 台词]]、
  `say`{行号: 送给视频模型的同音字版本}（多音字/生僻字：参→深/餐/岑、扇→善/山、贰→二、帛→博、戟→几、匮→愧；字幕照 lines 显示）、
  `card`（`{big,py,note}` / `{head,rows:[[标签,文字]],note}` / `{pair:[[字,词]],note}`，木牌卡片，太宽会自动缩小）、首镜 `title: true`。
  单元/园地类没有课号时写 `title_tag`（如 “三上语文 · 第三单元”），片头显示 lesson_title 不加书名号。
- 每镜台词合计 ≤ 约 42 字（视频最长 12 秒）；太短的开头感叹句（“快来看！”）模型常常吞掉，要并进长句。
- 出片：`python3 engine/kp3d/build_kp3d.py <目录> --ep N [--images | --gen-only] [--regen id] [--regen-video id]`。
  生成后自动用 `.venv-asr` 转写打“台词吻合度”（<0.6 提示重做；ASR 常把同音字认错，要人工看是不是真的念错/漏句），
  并出 `contact_videos.png`。临时文件在 `/root/data/disk/gv-build/知识点3d/`。输出 `output/知识点/<学科>/<册>/<目录名>_<集><标题>_3D竖屏.mp4`。
- **不做封面（2026-12-03 用户要求）**：只出视频，build_kp3d 不再生成 `_封面.png`；NAS 上原有 33 张封面已删。`engine/kp3d/cover.py` 留着备用，别再自动调用。
- 一集 9–15 个镜头，约 70–130 秒；一课 1–2 集（西沙=字词/词句两集），园地按专题一集一个知识点。
- 知识内容逐字取自 `source.md`（用户给的资料转录），串场台词可以自由写。

## 数学知识点视频（`engine/kpmath/`，2026-12-06 起）
用户定的：**3D 情境（柚柚/墨点儿，Agnes）+ 程序化精确动画演示**（math.js：pie/rect/frac/text/mark/board/arrow，步骤按台词逐字时刻触发），一集一个知识点。
- 脚本 `knowledge/数学/<册>/<NN>-<知识点>/epN_math.json`（beats：3d / anim；lines 第三项 `{"ctx":"语气"}`；3d 镜头写死 `clip` 才能复用已生成视频）。
- **配音：视频模型原生对白 + 画中画**（2026-12-07 用户定；edge、千问 TTS 都嫌不自然，语文 kp3d 的原生对白才自然）。
  每段台词按 ≤38 字分组，每组生成一个 3D 配音镜头（两人坐在教室书桌后对镜头说，共用一张首帧图）：3d beat 整屏播放，
  anim beat 缩成底部画中画小窗（PIP 480×340，取景中心 PIP_CROP_Y=0.5），动画整体缩到 0.9 上移让位，小窗上沿名牌显示谁在说。
  `engine/align_asr.py`（faster-whisper）对齐逐字时刻 → 动画步骤照常卡词；镜头按说话区间裁切后首尾相接；吻合度 <0.75 提示 `--regen-video <beat>_v<k>`。
  数字用 `say` 换汉字（写2→写二）。字幕 58 号、每行 16 字，最多两行，免得压住小窗。tts.py 的千问后端（qwen:<模型>:<音色>）留作备用。
- 出片：`python3 engine/kpmath/build_kpmath.py <目录> --ep N [--stills | --images | --no-3d]`；输出 `output/知识点/数学/<册>/<目录>_<集><标题>_竖屏.mp4`。
- 批量：`setsid nohup python3 -u engine/kpmath/run_queue.py <册或单元目录…> --gen 4 > /root/data/disk/logs/<名>.log 2>&1 < /dev/null &`
  （4 集并行生成、串行合成；**多个单元写进同一个 run_queue，别同时开多条队列**：2026-12-08 三条队列=3 路合成+11 路生成把 8GB 机器 OOM，内核杀进程连带 ttyd-tmux 整组被杀、白停 4 小时。长队列用 `systemd-run --unit=kpmath-xx --collect --working-directory=… /bin/bash -c "exec python3 -u engine/kpmath/run_queue.py … >> log 2>&1"` 独立成服务，不受终端服务连坐；已出片/已推 NAS 的集跳过；每集日志 `/root/data/disk/logs/kpmath/`，结尾汇总低吻合度镜头）。
- **教材来源**：三上起按用户 NAS `原始物料/数学/<册>/` 的 PDF 知识点总结做（新人教版内容，用户指定，优先于上面“数学北师大版”）。
  一个小知识点一集；每个单元目录的 source.md 是 PDF 转录 + 分集表，清单见 `knowledge/数学/<册>/知识点清单.md`。
  编写说明（给子代理）：标题牌 “三上数学 · <单元>”，title_tag “三年级上册 · 数学”；台词里的数字写汉字；画面内容放在 y 230–1230。
  2026-12-07 修：① Agnes 返回 `upload_failed` 的任务会从 meta 清掉并重新提交（以前留在缓存里，每次续跑都读到同一失败结果）；
  ② `align_asr.py` 带原文提示时 whisper 偶尔整段不出字，覆盖率 <75% 会去掉提示再转一次（以前把好镜头误判为 0 分而白白重做）；
  ③ 对齐缓存键带视频大小+修改时间（以前 `--regen-video` 后仍用旧时间戳）；④ 生成后吻合度 <0.4 的镜头自动重做，最多两轮。
  四下新增组件（2026-12-08）：vadd 小数加减竖式、cubes 小正方体立体、grid 方格纸、bars 横向/折断线/斜线条纹、items 鸡兔（lift 抬脚），用法见 math.js 开头注释。
  2026-12-10 修：同单元几集并行生成时会同时生成同一张课桌首帧图、互相覆盖，先提交的配音镜头合成时 hash 对不上被全部重做；`agnes.image` 已加文件锁（`<图>.png.lock`）。
  二上新增 compass 方向盘（东南西北，2026-12-10）。
  五上新增（2026-12-11）：vmul/lmul/vdiv 的数可带小数点（点不占列，rd 积的小数点、qd 商的小数点、vdiv padA 补 0），items kind tree 树、color 改球/树颜色。
  一上/一下/五下/六下新增（2026-12-13）：split 分合图、counter 计数器、cylnet 圆柱展开、tank 水槽、balance 天平、plot 坐标图（inv 反比例）、solid cone、items stick/bundle/coin/note。
  已完成册的 gv-build/知识点数学/<册> 移到系统盘 /root/gv-archive/知识点数学/数学/<册>，原位置是软链接（数据盘 50G 不够）。
  二下新增（2026-12-13）：clock 秒针 sec、hl+hk 涂刻度；abacus 算盘。数据盘满过两次：完成的册删 gv-build/知识点数学/<册>/*/ep*/{stills,mix.wav,voice.wav} 和 anim/（可重建，不删 gen）。
  六上新增（2026-12-12）：math 行内分数 {3/4}（[r]{3/10}[/] 上色，lh≥fs×2）、circcut 圆切拼长方形、numline 数轴。
  五上 PDF ④“除以大于0的数商变小”是错的（应为大于1），source.md 已标勘误。build_kp3d.cast_ok 偶发握手超时会重试（2026-12-10 二上两集因此失败）。
  三下新增组件（2026-12-09）：vdiv 除法竖式（厂字形，逐位商/乘/减/落）、clock 钟面（inner 内圈 13–0）、任何对象 spin 旋转 / sx 水平镜像、items pinwheel 风车。
  三下 PDF 是新版教材（分数已移到三上）：旧三下《认识分数》样片已移到 `knowledge/数学/_样片/`（NAS 上那集保留）。
  图形比例要对：圆柱主视/侧视是明显的长方形（solid 圆柱 `hr` 设 1.5，视图长方形 110×165，俯视圆直径与长方形宽一致）。

## 旧版知识点视频（备用：卡通 SVG + 课文实拍虚化底）
- 源：`/root/candy/games/knowledge/<册>知识点/NN-课题.md` → 复制成 `knowledge/<学科>/<册>/<NN>-<课题>/source.md`；
  每集一个 `epN.json`（一课 1–2 集，**每集 ≤180s**，build 会报时长）。西沙（16 课）是样板：ep1 字词闯关、ep2 词句通关。
- 固定主持人（`engine/lib/cast.js`，全科全册不变）：**小柚**（三年级女孩，柚子发卡，黄 T 恤+蓝背带裙，讲解担当，Xiaoyi）
  和 **墨点儿**（蓝黑小墨滴精灵，头顶毛笔尖，“踩坑担当”：故意写错/读错让小朋友纠正，Yunxia +18Hz）。
  姿势 yy：idle/point/thumbs/think/shrug/cheer/wave/present；表情 md：happy/proud/oops/surprised/think。设定图：`build_kp.py --cast-sheet`。
- 固定栏目：开场 → 各关（横幅“第一关 · …”）→ 墨点儿踩坑（`oops`/`fix`）→ 通关小测（3 秒倒计时）→ 下集预告。
- beat 类型：intro / words（看拼音写词语）/ chars（生字组词）/ pairs（形近字+部首）/ polyphone（多音字+例句注音）/
  synant / bank / match / define / parallel / mindmap / quiz / outro。步骤 `{"who":"柚|墨","text","say?","cue":["名=词"],"yy","md","cap"}`；
  `{"read":"0-9","fmt":"{0}，{1}"}` 逐条朗读；`{"wait":3,"countdown":i}`。cue 名首字母：c 条目出现、r 部首、m 注音、a 答案（叮）。
- 知识内容必须逐字出自 source.md（`engine/kp/check_kp.py` 校验）；串词是主持人台词，可以另写，但讲解要准确。
- 出片：`python3 engine/kp/build_kp.py <目录> --ep 1 [--timing | --stills all]`；临时文件在 `/root/data/disk/gv-build/知识点/`
  （`.cache/kp_build` 软链），背景取课文 `.cache/gen` 里已生成的 AI 镜头（每个 beat 的 `bg` 写镜头 id）。
  输出 `output/知识点/<学科>/<册>/<课>_<集><标题>_竖屏.mp4`。渲染约 25–35 分钟/集（透明 PNG 逐帧）。
- 知识点视频是卡通风，允许 pop/ding/boing/tick 音效；课文视频的“只用自然声”规则不变。

## 成片自动推送到 NAS（2026-11-21 起）
- `output/` 下的成片由 systemd `push-nas.timer`（每 10 分钟）调用 `engine/push_nas.sh`，推到家里绿联 NAS 的 `/volume1/教学视频/`
  （目录结构保持不变）。连接走 Tailscale，ssh 别名 `nas`（用户 13550361701，NAS 地址 100.117.70.117），**sha256 一致后删除本地文件**，
  记录在 `output/.pushed.tsv`，日志在 `/root/data/disk/logs/push_nas.log`。只推修改超过 5 分钟的文件；`--dry-run` / `--keep` / `PUSH_ONLY=子路径:…` / `PUSH_EXCLUDE=通配`。
  push-nas.service 不设排除，所有册出片后自动推送（合成中的文件 mtime 一直在变，5 分钟门槛会跳过）。重做已推送的课，新成片 sha 不同会覆盖 NAS 旧版。
- UGOS 的 rsync / sftp 不认 ssh 传来的 `/volume1/...` 路径，所以脚本用 `ssh nas "cat > x.part && mv"` 流式写入。跨境大约 200KB/s。
  单条 TCP 晚高峰会掉到约 25KB/s（2026-12-05，丢包限速；Tailscale 已是直连）：push_nas.sh 对 >16MB 的文件分 4MB 块、8 条独立 ssh 连接并行上传
  （不复用 ControlMaster），块存在 NAS 的 `.<文件名>.chunks/`，断点续传，到齐后在 NAS 上拼回再 sha256 校验；6 路实测合计约 135KB/s。`PUSH_PAR` 调并行数。
- **中间产物也推到 NAS（2026-12-02 起）**：systemd `push-cache.timer`（每 30 分钟）调用 `engine/push_cache.sh`，把各课 `.cache`
  （gen 镜头、tts、ai_build、联系表、mix.wav、日志，软链接指向的数据盘文件也算）打成 `<时间>_<gen|tts|ai_build|misc>.tar.zst`
  推到 `/volume1/教学视频/中间产物/<学科>/<册>/<课>/`，sha256 一致后删本地。条件：成片已被 push_nas.sh 推走、
  `.cache` 里所有文件的 mtime 早于成片推送时间且超过 60 分钟、没有进程在处理这课。清单在 `<课>/.cache/.nas/manifest.tsv`，
  日志 `/root/data/disk/logs/push_cache.log`；`--dry-run` / `--keep` / 指定课目录。
  **重做已推走的课先拉回**：`engine/pull_cache.sh <课目录>`（有 `.cache/.nas/offloaded` 时 `build.build_timing` 直接报错，
  免得重新花钱生成镜头）。拉回后没改过的文件下次按 manifest 直接删、不重复上传；重做产生的新文件只增量推。
  知识点视频用 `.cache/gen` 当背景，做之前也要先拉回对应课。
- 要重处理旧成片（如 `cover.py --all`），先从 NAS 拉回来：`ssh nas "cat '/volume1/教学视频/<相对路径>'" > output/<相对路径>`。

## 硬性规则
- **原文一字不改，标点也不改**：旁白、台词、字幕都只用课文原文。`build.py` 会逐字校验，不一致就报错。
- 粘贴内容里的来源标注（如“抖音百科”、网址、“### 1”这类编号）不属于课文，要去掉，并在回复里说明。
- 粘贴时段落换行常常丢失：按语义分段（只影响镜头分组，不改字），在回复里说明分段方式。
- 画面里只允许出现课文里的词（如民族名标签），不额外编写台词或旁白。
- 动画形象、场景全部原创（SVG 手绘），不仿制任何现有动画 IP；民族服饰要尊重、抓住特征。
- 教材版本：语文 **统编版**；数学 **北师大版**；英语 **外研版（三年级起点）**。
- 配音：edge-tts。语文默认 `zh-CN-XiaoxiaoNeural`，语速 -12%；低年级可以用 `zh-CN-XiaoyiNeural`；英语对话按角色分配不同英文音色（如 `en-US-AnaNeural` 童声）。

## 目录结构
```
catalog/build_catalog.py   全套目录数据源 → 生成 catalog.json、目录.md（完成一课就在 DONE 里加一项）
engine/
  build.py      一键出片：python3 engine/build.py <课目录> [--only landscape|portrait] [--stills 3,10.5] [--range 20-35]
  textutil.py   读 text.txt、切句、切字幕行（只切不改）
  tts.py        逐句 edge-tts + 词级时间戳（有缓存）
  audio.py      程序化 BGM（五声音阶）+ 音效（bell/birds/sparkle/whoosh/pop/monkey/tiptoe/chirp）+ 混音
  render.py     headless Chromium 逐帧截图 → ffmpeg
  contact.py    多张截图拼成联系表，方便检查
  lib/core.js   引擎：时间轴、缓动、镜头 shot()、相机 camera()、卡拉OK 字幕、片头片尾、纸纹理
  lib/art.js    美术库：A.kid（han/dai/jingpo/achang/deang/teacher/plain 服饰）、A.bird、A.butterfly、
                A.monkey、A.squirrel、A.leopardCat、A.banyan、A.bell、A.bamboo、A.pompom、A.flowerBed、
                A.school、A.flag、A.sun、A.cloud、A.mist、A.ridge、A.motes、A.note、A.sparkle、A.heart、A.tag
  fonts/        霞鹜文楷（OFL），已在 .gitignore 里；缺失时从 jsdelivr 下载 lxgw/LxgwWenKai@v1.330
lessons/<学科>/<册>/<两位序号>-<课题>/
  text.txt      第1行标题，第2行作者（可空），空一行，正文段落之间空一行
  script.json   音色/语速/停顿/音效锚点（音效用“第几句 + 词语”定位）
  scene.html    本课镜头（参考 lessons/语文/三年级上册/01-大青树下的小学/scene.html）
output/<学科>/<册>/<课>_横屏.mp4 / _竖屏.mp4
```

## 用户粘贴一篇新课文后的步骤
1. 在 `catalog/目录.md` 里找到课次，建目录 `lessons/<学科>/<册>/<NN>-<课题>/`。
2. 写 `text.txt`（清理来源标注，恢复分段），再用 python 去掉空白后和用户粘贴的原文比对，必须完全一致。
3. 复制上一课的 `script.json` 改元数据和音效锚点；先跑 `python3 -c "import sys;sys.path.insert(0,'engine');import build;build.build_timing('<课目录>')"` 拿到每句的时间。
4. 写 `scene.html`：每个镜头 `shot({start, end, build(cam){…; return t => {…}}})`，用 `mid(i)` 当镜头分界，
   `at(i,'词')` 让动作对准朗读时刻，`P(横屏值, 竖屏值)` 分别给横竖屏取景。所有动画都必须是 t 的纯函数。
5. 先出关键帧检查：`--stills` 横竖都看，用 `engine/contact.py` 拼成联系表；重点看字幕有没有挡住人物、画面有没有空。
6. 正式渲染（2 核机器约 1 分钟成片要 10–15 分钟/版，放后台跑），然后用 ffprobe 检查时长和音轨。
7. 在 `catalog/build_catalog.py` 的 DONE 里加上这一课，重新运行生成目录。

## 年级风格
- 一、二年级：更圆润、颜色更饱和，动作夸张，镜头少切换，字幕字号可以更大。
- 三、四年级：绘本水彩感，用细节动作制造趣味（参考《大青树下的小学》）。
- 五、六年级：更写意、更细腻，可以用光影、水墨、剪影；古诗词配意境画面。
- 数学：情境动画演示课本问题，可以用课本里的算式/图形做板书（只用课本原文和原题）。
- 英语：对话角色分配不同音色，字幕显示英文原文。

## 已知坑
- BGM 杂音：乐器必须是纯加性合成+平滑淡入淡出（audio.py 已改），不要再用白噪声气声或逐周期 Karplus-Strong。
- Playwright 自带浏览器版本可能和本机不匹配，`render.py::_chrome()` 会回退到 `~/.cache/ms-playwright` 里已装的 headless shell。
- 卡拉 OK 高亮依赖 edge-tts 的 WordBoundary；标点没有时间戳，会沿用前一个字的时刻。
- 字幕里不能有原样换行：句内换行（诗行）在 ASS 里会截断事件，后半句不显示。现在 `textutil.split_display` 遇到 `\n` 强制分条，`subtitle_ass._esc` 去掉换行（2026-11-25 修复；一上 14 课、四上 2 课、五上 1 课、六上 1 课已重新合成）。
- 合成 OOM（2026-11-29）：混音原先整段用 float64 + 多份临时数组，16 分钟的课（四下雨来 994s）峰值约 4.5GB，被内核 OOM 杀掉。
  `audio.mix` / `build_ambience` 已改 float32、原地运算、用完即删，平滑包络用前缀和 `audio._box`（与 np.convolve same 结果一致，快约 18 倍）；峰值约 2GB。
  队列脚本（gen.sh / gen2.sh / asm.sh）要用 `setsid nohup` 启动，否则 Claude Code 会话结束时会被一起杀掉。
  `.cache/ai_build` 的 seg_/chunk_/body.mp4 合成完就可删（数据盘曾被四下 15GB 中间文件写满）。
