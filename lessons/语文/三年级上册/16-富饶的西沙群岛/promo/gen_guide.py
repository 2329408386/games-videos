"""公开课导入视频：西沙导游邀请三年级6班当小小代言人（原生中文对白，对口型）。"""
import sys, time, os
sys.path.insert(0, 'engine'); import agnes
D = 'lessons/语文/三年级上册/16-富饶的西沙群岛/promo'
URL = "https://cos-platform-outputs.agnes-ai.cn/images/t2i/task_zIX6gDg0kRwy0bj965hoVkqK9IJDY5Bg/output_dc03cb10c58640baa98f119806797c0b.png"
SAY = "三年级六班的同学们，你们好！西沙群岛正在招募小小代言人，欢迎你们来参加！"
P = ("The young woman tour guide smiles warmly at the camera, waves her hand in greeting, then opens her arms in a welcoming gesture "
     "and finally points toward the camera invitingly, gentle sea breeze moving her hair, seabirds gliding behind her. "
     f"She says in Mandarin Chinese in a bright, friendly, enthusiastic voice: “{SAY}” "
     "Natural lip sync, realistic live-action documentary footage, the woman keeps exactly the same look, steady camera. "
     "Audio: only her Mandarin Chinese words spoken clearly plus soft natural sea waves and seabird sounds; no music, no other speech.")
for t in range(40):
    try:
        print(agnes.video(P, D, image_url=URL, duration=12, tag="guide_vid"), flush=True); break
    except Exception as e:
        print("retry", str(e)[:120], time.strftime("%H:%M"), flush=True); time.sleep(60)
