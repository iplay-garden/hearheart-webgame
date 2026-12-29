#!/usr/bin/env python3
"""히어하트 웹게임 대사·연출 DB v1.2 빌드.
입력: v1.1 lines.csv / stage_talk.csv (이전 저장소), data_*.txt (신규 대사), clips_data.py
출력: dialogue-db/*.csv, 히어하트_웹게임_대사DB.xlsx
"""
import csv, re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips_data import CLIPS, LOSE_SIDE, WIN_SIDE, SIDE_OF, SIDE_KO

OLD = OUT = None
WORK = os.path.dirname(os.path.abspath(__file__))

PACKS = {
  "bff-motel-01": dict(prefix="BF", archetype="장난", work="절친이 내남친", data="data_bff.txt",
                      outfits={1:"후드 집업 + 티셔츠 + 청바지",2:"티셔츠 + 청바지",3:"3단계 의상(레이 화보 수위) + 청바지"}),
  "areum-lab-01": dict(prefix="AR", archetype="승부욕", work="공대 아름이의 학점 비결", data="data_areum.txt",
                      outfits={1:"과잠 + 니트 + 롱스커트",2:"니트 + 롱스커트",3:"3단계 의상(레이 화보 수위) + 롱스커트"}),
  "bff-home-02": dict(prefix="BH", archetype="장난", work="절친이 내남친 (2화 · 참참참)", data="",
                      outfits={1:"오버사이즈 맨투맨 + 돌핀 팬츠",2:"나시 + 돌핀 팬츠",3:"3단계 의상(레이 화보 수위) + 돌핀 팬츠"}),
  "areum-mt-02": dict(prefix="AM", archetype="승부욕", work="공대 아름이의 학점 비결 (2화 · 참참참)", data="",
                      outfits={1:"학과 후드티 + 트레이닝 바지",2:"크롭 티 + 트레이닝 바지",3:"3단계 의상(레이 화보 수위) + 트레이닝 바지"}),
  "bff-trip-03": dict(prefix="BT", archetype="장난", work="절친이 내남친 (3화 · 타이밍 탭)", data="",
                      outfits={1:"선드레스",2:"수영복 + 걸친 린넨 셔츠",3:"3단계 의상(레이 화보 수위): 셔츠 벗음"}),
  "areum-sing-03": dict(prefix="AS", archetype="승부욕", work="공대 아름이의 학점 비결 (3화 · 타이밍 탭)", data="",
                      outfits={1:"니트 원피스 + 코트",2:"니트 원피스",3:"3단계 의상(레이 화보 수위): 니트 원피스 벗음"}),
  "lazy-home-03": dict(prefix="LH", archetype="나른", work="귀차니즘 여자친구와 느릿느릿 슬로우 섹스 (3화 · 타이밍 탭)", data="",
                      outfits={1:"남자친구 셔츠 + 반바지",2:"남자친구 셔츠만",3:"3단계 의상(레이 화보 수위): 셔츠 단추가 풀림"}),
  "bff-visit-04": dict(prefix="BV", archetype="장난", work="절친이 내남친 (4화 · 유혹 버티기)", data="",
                      outfits={1:"롱패딩 + 몸에 붙는 미니 드레스",2:"미니 드레스",3:"3단계 의상(레이 화보 수위): 드레스 벗음"}),
  "areum-room-04": dict(prefix="AB", archetype="승부욕", work="공대 아름이의 학점 비결 (4화 · 유혹 버티기)", data="",
                      outfits={1:"실크 로브",2:"레이스 슬립",3:"3단계 의상(레이 화보 수위): 슬립 벗음"}),
  "lazy-move-04": dict(prefix="LV", archetype="나른", work="귀차니즘 여자친구와 느릿느릿 슬로우 섹스 (4화 · 유혹 버티기)", data="",
                      outfits={1:"멜빵 오버롤 + 크롭 탱크톱",2:"크롭 탱크톱 + 속옷 하의",3:"3단계 의상(레이 화보 수위): 탱크톱 벗음"}),
  "lazy-home-01": dict(prefix="LZ", archetype="나른", work="귀차니즘 여자친구와 느릿느릿 슬로우 섹스", data="data_lazy.txt",
                      outfits={1:"수면 가디건 + 잠옷",2:"잠옷",3:"3단계 의상(레이 화보 수위) + 잠옷 하의"}),
  "lazy-onsen-02": dict(prefix="LO", archetype="나른", work="귀차니즘 여자친구와 느릿느릿 슬로우 섹스 (2화 · 참참참)", data="",
                      outfits={1:"유카타 + 하오리",2:"유카타",3:"3단계 의상(레이 화보 수위): 유카타가 흘러내림"}),
}
COMMON = dict(prefix="CM", archetype="새침")

MIGRATE = {"start":"g.start","rps_bluff":"g.bluff","p_win":"w.base","p_lose":"l.base","draw":"d.normal",
  "p_streak2":"f.hot","c_streak":"f.cold","idle_wait":"g.idle","ceiling":"g.ceiling","continue":"g.continue1",
  "stage_clear":"w.clinch","final_before":"g.final_before","end_win":"g.end_win","end_lose":"g.end_lose",
  "revisit_won":"m.back_won","revisit_lost":"m.back_lost","p_win_ex":"ex.w","p_lose_ex":"ex.l","draw_ex":"ex.d"}

def default_emotion(key, stage):
    if key.startswith(("w.","ex.w")): return {0:"분함",1:"분함",2:"당황",3:"부끄러움"}[stage]
    if key.startswith(("l.","ex.l")): return {0:"도발",1:"도발",2:"안도",3:"안도"}[stage]
    if key.startswith(("d.","ex.d")): return "의아"
    return {"f.hot":"놀람","f.cold":"신남","g.start":"여유","g.bluff":"도발","g.idle":"의아","g.ceiling":"다정",
            "g.continue1":"여유","g.final_before":"부끄러움","g.end_win":"다정","g.end_lose":"아쉬움"}.get(key,"도발")

# ── 상황 키 정의 ───────────────────────────────────────────────
# (키, 분류, 언제 나오나, 단계 구분, 말할 확률, 대신 쓸 키, 감탄사, 리액션 영상, 팩당 권장 줄 수(단계당), 비고)
KEYS = [
 ("ex.w","감탄사","이용자가 이긴 판의 공개 순간 (캐릭터가 짐)","단계별","항상","—","—","—","10","6자 안팎. 최근 3개 제외. 테이크 3개를 번갈아 씀"),
 ("ex.w.big","감탄사","이용자 승 중 큰 순간: 단계 클리어·역전·연승 끊기","단계별+공통","항상","ex.w","—","—","4","크게, 길게"),
 ("ex.l","감탄사","이용자가 진 판의 공개 순간 (캐릭터가 이김)","단계별","항상","—","—","—","8",""),
 ("ex.l.big","감탄사","이용자 패 중 큰 순간: 단계 실패·역전패·연승 끊기","단계별+공통","항상","ex.l","—","—","4",""),
 ("ex.d","감탄사","비김 공개 순간","공통","항상","—","—","—","10",""),
 ("nv.*","비언어","리액션 영상에 얹는 웃음·한숨·숨소리 (글자 없음)","공통","리액션의 50%","—","—","—","12","nv.laugh · nv.sigh · nv.shy · nv.tease · nv.hum"),
 ("w.first","판 결과","0:0에서 이용자가 첫 판을 가져감 (→1:0)","단계별","70%","w.base","ex.w","lose 쪽","6",""),
 ("w.equalize","판 결과","0:1에서 이용자가 따라잡음 (→1:1)","단계별","70%","w.base","ex.w","lose 쪽","6",""),
 ("w.clinch_sweep","판 결과·결정타","1:0에서 이용자 2:0 완승, 단계 클리어","단계별","항상","w.clinch → w.base","ex.w.big","clear","6","단계 대화 직전 마지막 한마디"),
 ("w.clinch_close","판 결과·결정타","1:1 결판에서 이용자 승 (이용자가 먼저 앞섰던 단계)","단계별","항상","w.clinch → w.base","ex.w.big","clear","5",""),
 ("w.clinch_comeback","판 결과·결정타","1:1 결판에서 이용자 승 (0:1로 뒤졌다 뒤집음 = 역전승)","단계별","항상","w.clinch → w.base","ex.w.big","clear","5",""),
 ("w.clinch","대체 키","결정타 대사가 모자랄 때 쓰는 공통 결정타 (v1.1 stage_clear)","단계별","—","w.base","—","—","2",""),
 ("w.base","대체 키","맥락 키에 대사가 없을 때 쓰는 이용자 승 대사 (v1.1 p_win)","단계별","—","—","—","—","3",""),
 ("l.first","판 결과","0:0에서 캐릭터가 첫 판을 가져감 (→0:1)","단계별","70%","l.base","ex.l","win 쪽","6",""),
 ("l.equalize","판 결과","1:0에서 캐릭터가 따라잡음 (→1:1)","단계별","70%","l.base","ex.l","win 쪽","6",""),
 ("l.clinch_sweep","판 결과·결정타","0:1에서 캐릭터 2:0 완승, 단계 실패","단계별","항상","l.clinch → l.base","ex.l.big","fail","6","단계 실패 화면 직전"),
 ("l.clinch_close","판 결과·결정타","1:1 결판에서 캐릭터 승 (캐릭터가 먼저 앞섰던 단계)","단계별","항상","l.clinch → l.base","ex.l.big","fail","5",""),
 ("l.clinch_comeback","판 결과·결정타","1:1 결판에서 캐릭터 승 (이용자가 1:0으로 앞섰는데 뒤집힘 = 역전패)","단계별","항상","l.clinch → l.base","ex.l.big","fail","5",""),
 ("l.base","대체 키","맥락 키에 대사가 없을 때 쓰는 이용자 패 대사 (v1.1 p_lose)","단계별","—","—","—","—","3",""),
 ("f.hot","흐름","이용자 3연승 이상 이어가는 중 (단계를 넘어 셈, 비김은 끊지 않음)","단계별","항상","판 결과 키","ex.w","lose 쪽","5","결정타 키가 걸리면 결정타가 우선"),
 ("f.cold","흐름","캐릭터 3연승 이상 이어가는 중 (이용자 3연패)","단계별","항상","판 결과 키","ex.l","win 쪽","5",""),
 ("f.break_hot","흐름","캐릭터가 이용자의 3연승 이상을 끊음","단계별","항상","판 결과 키","ex.l.big","win 쪽","5",""),
 ("f.break_cold","흐름","이용자가 3연패 이상을 끊음","단계별","항상","판 결과 키","ex.w.big","lose 쪽","5",""),
 ("d.normal","비김","일반 비김","단계별","50%","—","ex.d","draw","3",""),
 ("d.decider","비김","1:1 결판에서 비김","공통","항상","d.normal","ex.d","draw","5","긴장도 최고"),
 ("d.chain","비김","2번 연속 이상 비김","공통","항상","d.normal","ex.d","draw","5",""),
 ("w.sudden","특수 판","서든데스(한 판으로 끝내자) 판에서 이용자 승","공통","항상","w.clinch → w.base","ex.w.big","clear","4",""),
 ("l.sudden","특수 판","서든데스 판에서 이용자 패","공통","항상","l.base","ex.l.big","fail","4",""),
 ("w.bonus","특수 판","보너스 판에서 이용자 승 (보너스 스틸 해금)","공통","항상","w.base","ex.w.big","lose 쪽","4",""),
 ("l.bonus","특수 판","보너스 판에서 이용자 패","공통","항상","l.base","ex.l","win 쪽","4",""),
 ("g.start","게임 순간","게임 시작 (기억 대사가 없을 때)","공통","항상","—","—","idle","6",""),
 ("g.bluff","게임 순간","카운트다운 직전 블러프. 실제 손과 무관","단계별","30%","—","—","idle","4","m.habit_* 가 있으면 그중 30%는 습관 대사"),
 ("g.idle","게임 순간","입력 없이 2초","단계별","항상","—","—","idle","3",""),
 ("g.timeout","게임 순간","3초 미입력, 무작위 자동 선택","공통","항상","g.idle","—","idle","4","미결 사항 결정 전 가안"),
 ("g.continue1","게임 순간","이어하기 첫 번째","공통","항상","—","—","idle","4",""),
 ("g.continue2","게임 순간","같은 단계 이어하기 두 번째","공통","항상","g.continue1","—","idle","4",""),
 ("g.ceiling","게임 순간","천장 발동 (세 번째 실패에서 그냥 클리어)","공통","항상","—","—","clear","4",""),
 ("g.skip_watch","게임 순간","단계 실패 화면에서 '바로 감상' 선택","공통","항상","—","—","—","3",""),
 ("g.final_before","게임 순간","최종 보상 직전. 마지막 한 겹을 벗기 전 (성행위 묘사·예고 없음)","3단계","항상","—","—","—","6","속삭임 녹음 권장"),
 ("g.end_full","게임 순간","완전 노출에 도달한 순간의 마무리 한마디. 이 대사와 함께 게임 종료 (12/27)","공통","항상","g.end_win","—","final","6","가까운 거리, 숨을 섞어"),
 ("g.end_win","게임 순간","완주 후 종료 (g.end_full이 없을 때 대신)","공통","항상","—","—","—","4",""),
 ("touch.poke","터치","대기 중 이용자가 캐릭터를 탭함 (쿨다운 2.5초)","단계별","탭할 때마다","—","—","touch","5","판 진행 중에는 대사·컷인만, 판 밖에서는 터치 영상과 함께"),
 ("touch.more","터치","한 단계에서 네 번째 탭부터 (그만 만지라는 반응)","단계별","탭할 때마다","touch.poke","—","touch","3",""),
 ("g.end_lose","게임 순간","완패 엔딩. 여운 + 다른 게임 복선","단계별+공통","항상","—","—","lose_end","3","실패한 단계 대사 우선"),
 ("cham.atk","참참참","이용자 공격 차례 직전","단계별","항상","—","—","idle","4","참참참 2화 팩"),
 ("cham.def","참참참","캐릭터 공격 차례 직전","단계별","항상","—","—","idle","4",""),
 ("cham.dodge","참참참","이용자 공격을 캐릭터가 피함 (점수 없음)","단계별","70%","—","ex.cham_dodge","look","6","비김 자리. 연승·연패를 끊지 않음"),
 ("cham.escape","참참참","캐릭터 공격을 이용자가 피함 (점수 없음)","단계별","70%","—","ex.cham_escape","point","6",""),
 ("cham.dodge_chain","참참참","2번 연속 이상 점수 없음","공통","항상","cham.dodge","—","—","5",""),
 ("ex.cham_dodge","감탄사","캐릭터가 이용자 공격을 피한 순간","단계별","항상","—","—","—","5",""),
 ("ex.cham_escape","감탄사","이용자가 캐릭터 공격을 피한 순간","단계별","항상","—","—","—","5",""),
 ("m.ep1_won","기억 (화 연결)","2화를 처음 할 때, 1화(가위바위보)를 완주한 이용자","공통","항상","m.ep1_none","—","idle","4","m.first_meet 대신"),
 ("m.ep1_lost","기억 (화 연결)","2화를 처음 할 때, 1화에서 지고 나간 이용자","공통","항상","m.ep1_none","—","idle","4",""),
 ("m.ep1_perfect","기억 (화 연결)","2화를 처음 할 때, 1화를 무패로 완주","공통","항상","m.ep1_won","—","idle","2",""),
 ("m.ep1_none","기억 (화 연결)","2화를 처음 할 때, 1화를 안 한 이용자. 1화 사건을 한 줄로","공통","항상","g.start","—","idle","3",""),
 ("tap.ready","타이밍 탭","포즈 신호 (\"지금이야\")","단계별","50%","—","—","pose","5",""),
 ("tap.perfect","타이밍 탭","PERFECT로 잡음","단계별","판 결과 키 대신 50%","w.base","ex.tap_perfect","shot_p","5",""),
 ("tap.good","타이밍 탭","GOOD으로 잡음","공통","판 결과 키 대신 30%","w.base","ex.w","shot","4",""),
 ("tap.miss_early","타이밍 탭","너무 일찍 탭","공통","판 결과 키 대신 50%","l.base","ex.tap_miss","miss","3",""),
 ("tap.miss_late","타이밍 탭","너무 늦게 탭","공통","판 결과 키 대신 50%","l.base","ex.tap_miss","miss","3",""),
 ("tap.miss_none","타이밍 탭","탭을 안 함","공통","판 결과 키 대신 50%","l.base","ex.tap_miss","miss","4",""),
 ("ex.tap_perfect","감탄사","PERFECT 순간","단계별+공통","항상","ex.w","—","—","5",""),
 ("ex.tap_miss","감탄사","놓친 순간","단계별+공통","항상","ex.l","—","—","5",""),
 ("w.match_point","판 결과","2:2에서 이용자가 잡아 결판 직전 (3점 기준 게임)","공통","항상","w.base","ex.w","lose 쪽","3","타이밍 탭·유혹 버티기"),
 ("l.match_point","판 결과","2:2에서 이용자가 놓쳐 결판 직전 (3점 기준 게임)","공통","항상","l.base","ex.l","win 쪽","3",""),
 ("m.ep2_won","기억","2화를 완주한 이용자의 3화 첫 게임","공통","항상","m.ep2_none","—","idle","4",""),
 ("m.ep2_lost","기억","2화에서 지고 나간 이용자의 3화 첫 게임","공통","항상","m.ep2_none","—","idle","4",""),
 ("m.ep2_none","기억","2화를 안 한 이용자의 3화 첫 게임","공통","항상","g.start","—","idle","3",""),
 ("m.saga_all","기억","1·2화를 모두 완주한 이용자의 3화 첫 게임","공통","항상","m.ep2_won","—","idle","3",""),
 ("tempt.ready","유혹 버티기","유혹 신호 (\"자, 버텨 봐\")","단계별","60%","—","—","idle","5","4화 팩"),
 ("tempt.during","유혹 버티기","유혹 중 속삭임 (게이지 절반 즈음)","단계별","50%","—","—","tempt","6","속삭임 녹음"),
 ("tempt.bait","유혹 버티기","미끼 순간 ('다가가기' 버튼이 번쩍일 때)","단계별","항상","—","—","bait","5",""),
 ("tempt.held","유혹 버티기","이용자가 버팀 (판 결과 키 대신)","단계별","판 결과 키 대신 50%","w.base","ex.tempt_held","held","5",""),
 ("tempt.gave_release","유혹 버티기","이용자가 손을 떼서 넘어감","단계별","판 결과 키 대신 50%","l.base","ex.tempt_gave","gave","3",""),
 ("tempt.gave_bait","유혹 버티기","이용자가 미끼를 눌러 넘어감","단계별","판 결과 키 대신 60%","tempt.gave_release","ex.tempt_gave","gave","3",""),
 ("tempt.strip","유혹 버티기","단계를 깨고 그녀가 스스로 벗기 직전 (\"이래도?\")","단계별","항상","w.clinch","—","clear","4","결정타 대사 다음, 단계 대화 앞"),
 ("ex.tempt_held","감탄사","이용자가 버틴 순간","단계별+공통","항상","ex.w","—","—","5",""),
 ("ex.tempt_gave","감탄사","이용자가 넘어간 순간","단계별+공통","항상","ex.l","—","—","5",""),
 ("m.ep3_won","기억","3화를 완주한 이용자의 4화 첫 게임","공통","항상","m.ep3_none","—","idle","4",""),
 ("m.ep3_lost","기억","3화에서 지고 나간 이용자의 4화 첫 게임","공통","항상","m.ep3_none","—","idle","4",""),
 ("m.ep3_perfect","기억","3화를 한 번도 안 놓치고 완주한 이용자","공통","항상","m.ep3_won","—","idle","2",""),
 ("m.ep3_none","기억","3화를 안 한 이용자의 4화 첫 게임","공통","항상","g.start","—","idle","3",""),
 ("m.first_meet","기억","이 팩을 처음 함 (계정 평생 1회)","공통","항상","g.start","—","idle","3","기억 키는 시작 대사 자리에 g.start 대신 나옴"),
 ("m.back_won","기억","재방문, 지난 게임을 완주","공통","항상","g.start","—","idle","3",""),
 ("m.back_lost","대체 키","재방문, 지난 게임에서 나감 (v1.1 revisit_lost)","공통","—","g.start","—","—","2",""),
 ("m.back_lost_s1","기억","재방문, 지난번 1단계에서 멈춤","공통","항상","m.back_lost","—","idle","3",""),
 ("m.back_lost_s2","기억","재방문, 지난번 2단계에서 멈춤","공통","항상","m.back_lost","—","idle","3",""),
 ("m.back_lost_s3","기억","재방문, 지난번 3단계에서 멈춤","공통","항상","m.back_lost","—","idle","3",""),
 ("m.back_long","기억","마지막 게임 뒤 7일 이상 지나서 옴","공통","항상","g.start","—","idle","3","다른 기억 키보다 우선"),
 ("m.back_sameday","기억","같은 날 이 팩 세 번째 게임 이상","공통","50%","g.start","—","idle","3",""),
 ("m.clear_3","기억","이 팩 완주 3회째 게임 시작","공통","항상","g.start","—","idle","2","마일스톤은 해당 게임 1회만"),
 ("m.clear_10","기억","완주 10회째","공통","항상","g.start","—","idle","2",""),
 ("m.clear_30","기억","완주 30회째","공통","항상","g.start","—","idle","2",""),
 ("m.perfect_last","기억","지난 게임을 한 판도 안 지고 완주","공통","항상","m.back_won","—","idle","3",""),
 ("m.other_pack","기억","최근 24시간 안에 다른 팩을 함","공통","50%","g.start","—","idle","4","질투. 팩 이름은 말하지 않음"),
 ("m.habit_rock","기억","이 계정이 가장 자주 낸 손이 바위 (20판 이상 기록)","공통","블러프의 30%","g.bluff","—","idle","2","블러프 자리에 나옴"),
 ("m.habit_scissors","기억","가장 자주 낸 손이 가위","공통","블러프의 30%","g.bluff","—","idle","2",""),
 ("m.habit_paper","기억","가장 자주 낸 손이 보","공통","블러프의 30%","g.bluff","—","idle","2",""),
 ("m.dawn","기억","이용자 현지 시각 0~5시에 시작","공통","50%","g.start","—","idle","3",""),
 ("m.morning","기억","이용자 현지 시각 6~10시에 시작","공통","50%","g.start","—","idle","2",""),
]
KEY_ORDER = {k[0]:i for i,k in enumerate(KEYS)}

# ── 파서 ─────────────────────────────────────────────────────
def parse_data(path):
    rows=[]; key=None; stage=0; section=""
    if not os.path.exists(path): return rows
    for raw in open(path,encoding="utf-8"):
        line=raw.rstrip("\n")
        if line.startswith("###"): section=line; continue
        if not line.strip() or line.startswith("#"): continue
        if line.startswith("@"):
            p=line[1:].split(); key=p[0]; stage=int(p[1]); continue
        head,text=line.split("|",1); text=text.strip(); memo=""
        if " // " in text: text,memo=[s.strip() for s in text.split(" // ",1)]
        head=head.strip().split(); rarity="N"
        if head[0] in ("R","SR"): rarity=head.pop(0)
        emo=head[0]; weight=1
        if "*" in emo: emo,w=emo.split("*"); weight=int(w)
        lvl3 = "수위 3" in section
        rows.append(dict(key=key,stage=stage,text=text,emotion=emo,rarity=rarity,weight=weight,memo=memo,
                         src="v1.2 신규",spice_hint=3 if lvl3 else (2 if "수위 보강" in section else 0),old_id=""))
    return rows

SPICY=["벗","브라","가슴","몸","속옷","알몸","흥분","침대","뜨거","달아올","다 봤","다 보여","보여 주","가릴","숨길","끈","포즈","여자로","변태","대담","짐승","한 겹","책임"]
SPICY3=["몸이","몸도","몸을","내 몸","이 몸","벗기고","침 삼","변태","달아올","만져","알몸","다 벗","대담","흥분","여자로","너 보라고","유출 금지","가릴 게","가슴","브라","속옷","반응해","반응하잖아"]
def spice(r):
    if r["spice_hint"]==3: return 3
    if any(s in r["text"] for s in SPICY3): return 3
    t=r["text"]; base=1
    if any(s in t for s in SPICY): base=2
    if r["stage"]==3 and not r["key"].startswith(("ex.","nv.")): base=max(base,2)
    return max(base, r["spice_hint"] or 0)

def kind_of(key):
    if key.startswith("ex."): return "감탄사"
    if key.startswith("nv."): return "비언어"
    if key.startswith("m."): return "기억 대사"
    return "대사"

def intensity(r):
    k=r["key"]
    if k.startswith("ex.") and k.endswith(".big"): return 3
    if "clinch" in k or k.startswith("f.break") or k in ("w.sudden","l.sudden","d.decider"): return 3
    if r["stage"]==3: return 2
    if r["stage"]==2: return 2
    return 1

def vlen(t):
    n=len(re.sub(r"[\s\.,!?~…·'\"()]","",t))
    return n

def target_len(r):
    if r["key"].startswith("ex."): return round(min(0.9,max(0.4,vlen(r["text"])*0.13)),1)
    if r["key"].startswith("nv."): return 1.0
    return round(max(0.8, vlen(r["text"])/6.5+0.3),1)

def grade(r):
    k=r["key"]
    if r["rarity"]!="N" or k.startswith("m."): return "C"
    if k.startswith(("ex.","nv.")) or "clinch" in k or k in ("g.start","g.end_lose","g.final_before","w.sudden","l.sudden"): return "A"
    return "B"

def game_of(k):
    if k in ("g.bluff",) or k.startswith("m.habit"): return "rps"
    if k.startswith(("cham.","ex.cham","m.ep1")): return "cham"
    if k.startswith(("tempt.","ex.tempt","m.ep3")): return "tempt"
    if k.startswith(("tap.","ex.tap","m.ep2","m.saga")) or k.endswith(".match_point"): return "tap"
    return "common"

# ── 수집 ────────────────────────────────────────────────────
def load_old():
    rows=list(csv.DictReader(open(os.path.join(OLD,"lines.csv"),encoding="utf-8-sig")))
    out=collections.defaultdict(list)
    for x in rows:
        pack=x["캐릭터ID"] or "_common"
        key=MIGRATE[x["상황 키"]]; st=int(x["단계"])
        if key=="ex.l" and st==0 and pack!="_common": st=0
        out[pack].append(dict(key=key,stage=st,text=x["대사"],emotion=default_emotion(key,st),rarity="N",
             weight=int(x["가중치"] or 1),memo="",src="v1.1에서 옮김",spice_hint=0,old_id=x["대사ID"],
             voice_old=x["음성"]))
    return out

def build_pack(pack_id, prefix, archetype, rows):
    seen=set(); merged=[]
    for r in rows:
        if r["text"] in seen: continue
        seen.add(r["text"]); merged.append(r)
    def order(r):
        k="nv.*" if r["key"].startswith("nv.") else r["key"]
        return (KEY_ORDER.get(k, 999), r["stage"])
    merged.sort(key=order)  # 안정 정렬: 같은 키·단계 안에서는 작성 순서 유지
    n_line=n_ex=n_nv=0; out=[]
    for r in merged:
        k=r["key"]
        if k.startswith("ex."): n_ex+=1; lid=f"{prefix}X{n_ex:03d}"
        elif k.startswith("nv."): n_nv+=1; lid=f"{prefix}N{n_nv:02d}"
        else: n_line+=1; lid=f"{prefix}{n_line:04d}"
        has_var="{" in r["text"]
        voice="N" if has_var else "Y"
        takes = 3 if k.startswith(("ex.","nv.")) else 1
        out.append({
          "대사ID":lid,"팩ID":pack_id if pack_id!="_common" else "","성격 유형":archetype,
          "상황 키":k,"단계":r["stage"],"종류":kind_of(k),"대사":r["text"],"감정":r["emotion"],
          "강도":intensity(r),"수위":spice(r),"희귀도":r["rarity"],"가중치":r["weight"],
          "음성":voice,"녹음 등급":grade(r) if voice=="Y" else "—","목표 길이(초)":target_len(r) if voice=="Y" else "",
          "사용 테이크 수":takes if voice=="Y" else 0,"연기 메모":r["memo"],"게임":game_of(k),
          "출처":r["src"],"이전 ID":r.get("old_id",""),
        })
    return out

LINE_COLS=["대사ID","팩ID","성격 유형","상황 키","단계","종류","대사","감정","강도","수위","희귀도","가중치","음성","녹음 등급","목표 길이(초)","사용 테이크 수","연기 메모","게임","출처","이전 ID"]

# ── 단계 대화 ──────────────────────────────────────────────
TALK_NEW = {
 "bff-motel-01": [
  (1,"B","집업 하나쯤이야… 뭐, 괜찮아.","그럼 벗어","…말투 봐라. 알았어.","보너스 한 판 어때?","욕심은. 좋아, 덤벼.","한 판으로 끝내자","단판? 자신 있나 보네.","여유"),
  (1,"C","비 와서 춥단 말이야… 그래도 벗어?","약속이잖아","…너 은근 냉정하다. 좋아.","한 판만 더 하자","좋아, 이번엔 진짜 안 봐줘.","한 판으로 끝내자","급하긴. 그래, 단판이다.","부끄러움"),
  (2,"B","티셔츠 벗으면 진짜 속옷뿐이야… 그래도 볼래?","응, 보고 싶어","…솔직해서 미워할 수가 없네.","한 판 더 하고 보자","그렇게 쉽게는 안 보여 주지.","한 판으로 끝내자","좋아. 지면 네가 눈 감아.","부끄러움"),
  (2,"C","우리… 이래도 내일 친구 맞지?","당연하지","…그 말 믿는다. 진짜.","한 판 더 하고 생각하자","도망치는 거 아니지? 좋아.","한 판으로 끝내자","그래, 마지막 한 판이다.","다정"),
 ],
}
TALK_COLS=["대화ID","팩ID","단계","변형","캐릭터 질문","선택1 문구","선택1 반응","선택1 효과","선택2 문구","선택2 반응","선택2 효과","선택3 문구","선택3 반응","선택3 효과","감정","수위","출처"]

def build_talk():
    old=list(csv.DictReader(open(os.path.join(OLD,"stage_talk.csv"),encoding="utf-8-sig")))
    out=[]
    for x in old:
        pack=x["캐릭터ID"]; pre=PACKS[pack]["prefix"]; st=int(x["단계"])
        out.append({"대화ID":f"{pre}T{st}A","팩ID":pack,"단계":st,"변형":"A","캐릭터 질문":x["캐릭터 질문"],
          "선택1 문구":x["선택1 문구"],"선택1 반응":x["선택1 반응"],"선택1 효과":"proceed",
          "선택2 문구":x["선택2 문구"],"선택2 반응":x["선택2 반응"],"선택2 효과":"rematch_bonus",
          "선택3 문구":x["선택3 문구"],"선택3 반응":x["선택3 반응"],"선택3 효과":"sudden_death",
          "감정":"부끄러움" if st==2 else "분함","수위":2,"출처":"v1.1에서 옮김 (이전 "+x["대화ID"]+")"})
    for pack,items in TALK_NEW.items():
        pre=PACKS[pack]["prefix"]
        for (st,var,q,c1,r1,c2,r2,c3,r3,emo) in items:
            out.append({"대화ID":f"{pre}T{st}{var}","팩ID":pack,"단계":st,"변형":var,"캐릭터 질문":q,
              "선택1 문구":c1,"선택1 반응":r1,"선택1 효과":"proceed","선택2 문구":c2,"선택2 반응":r2,"선택2 효과":"rematch_bonus",
              "선택3 문구":c3,"선택3 반응":r3,"선택3 효과":"sudden_death","감정":emo,"수위":3 if "속옷" in q else 2,"출처":"v1.2 신규"})
    out.sort(key=lambda r:(r["팩ID"],r["단계"],r["변형"]))
    return out

# ── 리액션 영상·표정 컷인 ──────────────────────────────────
EMO_CODE_KO={"look":"고개 돌리기","point":"가리키기","pout":"분함","grit":"오기","shock":"놀람","fluster":"당황","shy":"부끄러움","tease":"도발","smug":"여유","glee":"신남","relief":"안도","puzzle":"의아","clear":"패배 인정","fail":"승리 세리머니"}
def accepts(stage, code):
    table = LOSE_SIDE[stage] if SIDE_OF[code]=="lose" else WIN_SIDE[stage] if SIDE_OF[code]=="win" else None
    if code in ("look","point"): return "참참참 판정 방향으로 고름"
    if table is None: return {"puzzle":"의아 (비김 전부)","clear":"결정타 대사 (이용자 승)","fail":"결정타 대사 (이용자 패)"}[code]
    return ", ".join(e for e,codes in table.items() if codes[0]==code)

def build_clips():
    out=[]
    for pack,stages in CLIPS.items():
        for st,items in stages.items():
            for code,var,desc in items:
                big = code in ("clear","fail")
                if code in ("look","point"):
                    out.append({"클립ID":f"s{st}_{code}_{var}","팩ID":pack,"단계":st,"쪽":SIDE_KO["cham"],"감정 코드":code,"감정":EMO_CODE_KO[code],"변형":var,
                      "필수/권장":"필수","길이":"2초 (length 25)","시작 → 끝":f"앵커 {st} → 앵커 {st} (AA)","동작":desc,"받는 대사 감정":accepts(st,code)})
                    continue
                out.append({"클립ID":f"s{st}_{'r_' if not big and code!='puzzle' else ''}{code}_{var}" if code!="puzzle" else f"s{st}_draw_{var}",
                  "팩ID":pack,"단계":st,"쪽":SIDE_KO[SIDE_OF[code]],"감정 코드":code,"감정":EMO_CODE_KO[code],"변형":var,
                  "필수/권장":"필수" if var=="a" else "권장","길이":"3초 (length 37)" if big else "2초 (length 25)",
                  "시작 → 끝":f"앵커 {st} → 앵커 {st} (AA)","동작":desc,"받는 대사 감정":accepts(st,code)})
    return out

FACE_TAGS={"분함":"pout, puffed cheeks, annoyed, looking at viewer","오기":"determined, clenched teeth, v-shaped eyebrows, glaring",
 "놀람":"surprised, wide-eyed, open mouth","당황":"flustered, blush, sweatdrop, wavy mouth","부끄러움":"embarrassed, full-face blush, averting eyes, closed mouth",
 "도발":"smug, teasing smile, one eye closed, tongue out","여유":"light smile, half-closed eyes, confident","신남":"grin, :d, sparkling eyes",
 "안도":"relieved, soft smile, exhaling","의아":"head tilt, confused, raised eyebrow","다정":"gentle smile, blush, soft eyes, looking at viewer",
 "아쉬움":"sad smile, looking back, wistful","나른":"sleepy, half-closed eyes, drowsy smile"}

def build_faces(lines_by_pack):
    out=[]
    for pack,info in PACKS.items():
        used=collections.defaultdict(set)
        for r in lines_by_pack.get(pack,[]):
            k=r["상황 키"]
            if k.split(".")[0] in ("w","l","f","d","ex") or k.startswith("g.final"):
                stages=[r["단계"]] if r["단계"] else [1,2,3]
                for s in stages: used[s].add(r["감정"])
        if not used:  # 아직 대사를 다 못 쓴 팩은 절친 팩의 감정 세트를 가안으로
            for r in lines_by_pack["bff-motel-01"]:
                k=r["상황 키"]
                if k.split(".")[0] in ("w","l","f","d","ex"):
                    for s in ([r["단계"]] if r["단계"] else [1,2,3]): used[s].add(r["감정"])
        if info["archetype"]=="나른": used[1].add("나른"); used[2].add("나른")
        core={1:{"분함","오기","놀람","도발","여유","신남","의아"},2:{"당황","분함","놀람","안도","도발","신남","의아"},3:{"부끄러움","당황","오기","안도","도발","신남","다정"}}
        for st in (1,2,3): used[st] |= core[st]
        order=list(FACE_TAGS)
        for st in (1,2,3):
            for emo in sorted(used[st], key=order.index):
                out.append({"컷인ID":f"face_s{st}_{[c for c,k in EMO_CODE_KO.items() if k==emo][0] if emo in EMO_CODE_KO.values() else {'다정':'tender','아쉬움':'wistful','나른':'sleepy'}[emo]}",
                   "팩ID":pack,"단계":st,"감정":emo,"필수/권장":"필수" if emo in core[st] else "권장",
                   "의상":info["outfits"][st],"표정 태그 (NovelAI)":FACE_TAGS[emo],
                   "구도":"얼굴 클로즈업 (bust 위), 1024×1024","희귀":"아니오","연결 대사":""})
        for r in lines_by_pack.get(pack,[]):
            if r["희귀도"]=="SR":
                st=r["단계"] or 3
                out.append({"컷인ID":f"face_sr_{r['대사ID']}","팩ID":pack,"단계":st,"감정":r["감정"],"필수/권장":"필수",
                   "의상":info["outfits"][st],"표정 태그 (NovelAI)":FACE_TAGS[r["감정"]]+", 희귀 연출용으로 조명·앵글을 바꿈",
                   "구도":"얼굴 클로즈업, 1024×1024 (일반 컷인과 다른 앵글)","희귀":"SR","연결 대사":r["대사ID"]+" "+r["대사"]})
    return out

# ── 녹음 대본 ───────────────────────────────────────────────
SCENE={"ex.w":"판 결과 공개 순간, 캐릭터가 졌다","ex.w.big":"단계를 내주는 결정적인 패배·역전패 순간","ex.l":"판 결과 공개 순간, 캐릭터가 이겼다",
 "ex.l.big":"단계를 지켜 낸 결정적인 승리 순간","ex.d":"비긴 순간","w.first":"단계 첫 판을 내줬다 (0:1)","w.equalize":"앞서다가 따라잡혔다 (1:1)",
 "w.clinch_sweep":"한 판도 못 이기고 단계를 내줬다. 곧 옷을 벗는다","w.clinch_close":"결판에서 졌다. 곧 옷을 벗는다","w.clinch_comeback":"이기고 있다가 역전당해 단계를 내줬다",
 "w.clinch":"단계를 내줬다","w.base":"한 판 졌다","l.first":"단계 첫 판을 가져갔다","l.equalize":"뒤지다가 따라잡았다 (1:1)","l.clinch_sweep":"한 판도 안 내주고 단계를 지켰다",
 "l.clinch_close":"결판에서 이겨 단계를 지켰다","l.clinch_comeback":"지고 있다가 역전해 단계를 지켰다","l.base":"한 판 이겼다","f.hot":"이용자에게 3연패 이상 중",
 "f.cold":"3연승 이상 중","f.break_hot":"이용자의 연승을 드디어 끊었다","f.break_cold":"연승이 끊겼다","d.normal":"비겼다","d.decider":"결판에서 비겼다","d.chain":"계속 비긴다",
 "w.sudden":"한 판 승부에서 졌다","l.sudden":"한 판 승부에서 이겼다","w.bonus":"보너스 판에서 져서 사진을 보여 주게 됐다","l.bonus":"보너스 판에서 이겼다",
 "g.start":"게임 시작","g.bluff":"가위바위보 직전 허세","g.idle":"이용자가 머뭇거린다","g.timeout":"이용자가 시간 안에 못 냈다","g.continue1":"이용자가 다시 도전한다",
 "g.continue2":"이용자가 또 다시 도전한다","g.ceiling":"세 번째 실패라 그냥 넘겨준다","g.skip_watch":"이용자가 게임 없이 바로 보겠다고 한다","g.final_before":"최종 보상 직전, 가까워진 분위기",
 "g.end_win":"게임이 끝났다 (이용자 완주)","g.end_full":"마지막 한 겹까지 벗었다. 다 보여 준 뒤의 마무리","touch.poke":"이용자가 캐릭터를 손으로 툭 건드렸다","touch.more":"이용자가 자꾸 만진다","g.end_lose":"이용자가 포기하고 나간다. 여운","m.first_meet":"처음 만나 게임을 시작","m.back_won":"지난번 완주한 이용자가 다시 왔다",
 "m.back_lost":"지난번 나간 이용자가 다시 왔다","m.back_long":"오랜만에 왔다","m.back_sameday":"오늘 여러 번 왔다","m.perfect_last":"지난번 한 판도 안 진 이용자",
 "tempt.ready":"이번엔 내가 유혹할 차례. 버텨 보라고 신호를 준다","tempt.during":"아주 가까이 다가와 귓가에 속삭인다","tempt.bait":"만져도 된다며 미끼를 던진다",
 "tempt.held":"이렇게 유혹했는데 버텼다. 분하고 놀랍다","tempt.gave_release":"이용자가 참다 못해 손을 놓았다. 이겼다","tempt.gave_bait":"미끼에 이용자가 넘어왔다. 이겼다",
 "tempt.strip":"더 세게 유혹하려고 스스로 한 겹 벗기 직전","ex.tempt_held":"이용자가 버틴 순간","ex.tempt_gave":"이용자가 넘어온 순간",
 "m.ep3_won":"3화를 완주한 이용자와 4화에서 다시 만남","m.ep3_lost":"3화에서 진 이용자와 4화에서 다시 만남","m.ep3_perfect":"3화를 하나도 안 놓친 이용자","m.ep3_none":"3화를 안 한 이용자. 지난 일을 한 줄로",
 "m.other_pack":"다른 캐릭터와 놀다 왔다","m.dawn":"새벽","m.morning":"아침"}
def scene_of(k):
    if k in SCENE: return SCENE[k]
    for p in ("m.back_lost_s","m.clear_","m.habit_","nv."):
        if k.startswith(p):
            if p=="m.back_lost_s": return f"지난번 {k[-1]}단계에서 멈춘 이용자가 다시 왔다"
            if p=="m.clear_": return f"완주 {k.split('_')[1]}회째 이용자"
            if p=="m.habit_": return "이용자의 손 버릇을 안다"
            return "리액션 영상에 얹는 소리 (글자 없음)"
    return ""

STAGE_MOOD={0:"단계 무관",1:"1단계 · 여유",2:"2단계 · 당황",3:"3단계 · 부끄러움"}
def build_script(lines, talks):
    out=[]; n=0
    def gk(r):  # 등급 → 팩 → 단계 → 종류(감탄사 먼저) → 감정
        return ({"A":0,"B":1,"C":2}[r["녹음 등급"]], r["팩ID"], r["단계"], 0 if r["종류"] in ("감탄사","비언어") else 1, r["감정"])
    for r in sorted([x for x in lines if x["음성"]=="Y" and x["팩ID"]], key=gk):
        n+=1
        out.append({"녹음 순번":n,"음성ID":r["대사ID"],"팩ID":r["팩ID"],"녹음 등급":r["녹음 등급"],"단계 분위기":STAGE_MOOD[r["단계"]],
          "상황 (성우용)":scene_of(r["상황 키"]),"종류":r["종류"],"감정":r["감정"],"강도":r["강도"],"수위":r["수위"],"대사":r["대사"],
          "목표 길이(초)":r["목표 길이(초)"],"테이크":"변형 최대 3" if r["사용 테이크 수"]==3 else "2 (1개 선택)",
          "연기 메모":r["연기 메모"],"녹음 방식":"기존 감탄사 자료에서 매칭 (없으면 추가 녹음)" if r["종류"] in ("감탄사","비언어") else "신규 녹음 (최종 승인 뒤)","기존 녹음 파일":"","원본 파일명":f"{r['팩ID']}_{r['대사ID']}_t1.wav …","서비스 파일명":
          (f"voice/{r['대사ID']}_1.mp3 ~ _3.mp3" if r["사용 테이크 수"]==3 else f"voice/{r['대사ID']}_1.mp3")})
    for t in talks:
        for part,txt in (("Q",t["캐릭터 질문"]),("A1",t["선택1 반응"]),("A2",t["선택2 반응"]),("A3",t["선택3 반응"])):
            n+=1; vid=t["대화ID"]+part
            out.append({"녹음 순번":n,"음성ID":vid,"팩ID":t["팩ID"],"녹음 등급":"A","단계 분위기":STAGE_MOOD[t["단계"]],
              "상황 (성우용)":"단계 클리어 후 옷을 벗기 전 대화" + (" (질문)" if part=="Q" else f" (선택 {part[1]} 반응)"),"종류":"단계 대화",
              "감정":t["감정"],"강도":2,"수위":t["수위"],"대사":txt,"목표 길이(초)":round(max(1.0,vlen(txt)/6.5+0.3),1),
              "테이크":"2 (1개 선택)","연기 메모":"","녹음 방식":"신규 녹음 (최종 승인 뒤)","기존 녹음 파일":"","원본 파일명":f"{t['팩ID']}_{vid}_t1.wav …","서비스 파일명":f"voice/{vid}_1.mp3"})
    return out

RULES=[
 ("성인 서비스 수위","한국에서 합법적으로 운영하는 성인 서비스입니다. 야한 재미를 임의로 깎지 않습니다. 시선, 노출, 몸, 설렘, 흥분, 욕망을 직접 말하는 대사를 적극적으로 씁니다. 심의 기준은 성행위만 없으면 색드립과 탈의 대부분이 된다는 것이 확인됐으므로(12/27 정원 님), 몸·시선·흥분·욕망을 직접 말하는 색드립을 적극적으로 씁니다. 성행위 묘사와 H씬 예고만 쓰지 않습니다. 단계 의상의 노출은 '레이의 첫 번째 고수위 화보' 선이고, 최종 보상만 성행위를 제외한 완전 노출입니다. 완전 노출 순간의 마무리 대사(g.end_full)는 다 보여 준 뒤의 부끄러움·설렘·여운으로 쓰고, 성행위를 예고하지 않습니다 (12/27 정원 님)."),
 ("수위 목표 (12/27 개정)","단계마다 목표를 둡니다. 1단계·단계 0은 수위 1~2(여유 있는 장난), 2단계는 수위 2 이상이 70% 이상, 3단계는 모두 수위 2 이상이고 수위 3이 40% 이상. 12/27 밤 기준 3단계는 모두 2 이상이 됐고, 2단계는 수위 1이 팩마다 76~97줄 남아 다시 쓰는 중입니다. 감탄사·비언어는 계산에서 뺍니다."),
 ("가중치 (12/27)","2·3단계의 수위 2·3 일반 대사는 가중치 2로 둡니다. 같은 상황에서 야한 대사가 먼저 나오게 하기 위해서입니다. 계정마다 안 들은 대사가 우선이라 순한 대사도 결국 나옵니다."),
 ("수위 표시","수위 1은 일상 대화, 2는 탈의·시선·설렘을 말하는 야릇한 대사, 3은 몸·흥분·욕망을 직접 말하는 야한 대사입니다. G0 결과에 따라 팩 단위로 수위 상한을 걸 수 있게 남겨 둡니다."),
 ("성인·동의","모든 캐릭터는 20세 이상 성인이고, 둘 다 원해서 하는 게임이라는 분위기를 지킵니다. 강요·위협하는 대사는 쓰지 않습니다."),
 ("길이","한 줄은 15자 안팎, 음성 1.8초 이내가 기준입니다. 감탄사는 6자 안팎, 0.4~0.9초입니다."),
 ("단계 감정","1단계 여유 → 2단계 당황 → 3단계 부끄러움이 기본 흐름이고, 3단계로 갈수록 수위가 올라갑니다. 단계 0은 모든 단계에서 씁니다."),
 ("감정 태그","대사마다 감정을 하나 답니다. 엔진은 이 감정으로 리액션 영상과 표정 컷인을 고릅니다. 쓰는 감정: 분함·오기·놀람·당황·부끄러움·도발·여유·신남·안도·의아·다정·아쉬움·나른."),
 ("상황 키","판 결과는 스코어 흐름(첫 판·따라잡기·결정타·역전)과 연승 흐름(f.*)으로 나눕니다. 대사가 모자란 키는 '대신 쓸 키'로 내려갑니다. 정의는 '상황 키' 시트에 있습니다."),
 ("변수","{닉네임}·{연승}은 음성 'N' 대사에만 씁니다. 성우 녹음 대사는 문장이 고정이어야 합니다."),
 ("중복 방지","같은 게임 안에서 같은 대사는 다시 나오지 않습니다. 계정 기준으로 안 들은 대사를 먼저 내고, 다 들었으면 가장 오래전에 들은 대사를 냅니다. 감탄사는 최근 3개, 리액션 영상은 최근 2개를 제외합니다."),
 ("희귀도","N은 일반, R은 5%, SR은 1% 확률로 먼저 뽑힙니다. SR은 전용 표정 컷인이 붙습니다. 희귀 대사는 '안 들은 것 우선'으로 확률이 올라가지 않습니다."),
 ("가중치","1이 기본, 2는 두 배 자주 나옵니다. 캐릭터의 대표 대사에 씁니다."),
 ("대사ID","v1.2부터 대사ID는 바꾸지 않습니다. 음성 파일명이 되기 때문입니다. 대사를 지우면 ID는 비워 두고 다시 쓰지 않습니다."),
 ("성우 애드리브","녹음 때 성우가 더 좋은 표현으로 바꾸면 그 녹음을 쓰고, DB의 대사 글자를 녹음에 맞춰 고칩니다. 연기 메모에 '애드리브 반영'이라고 적습니다."),
 ("금지 표현","미성년을 떠올리게 하는 표현(나이·학년·학교·교복), 코인·배수·배당·베팅·도박·내기 같은 돈과 내기 표현, 실존 인물·브랜드 이름은 쓰지 않습니다."),
 ("블러프","g.bluff와 m.habit_*는 실제로 낼 손과 관계없습니다. 결과를 약속하거나 확률을 말하지 않습니다."),
 ("세계관 팩","팩은 히어하트 기존 작품 하나의 세계관을 잇습니다. 원작의 관계·말투·장소를 살리고, 원작에 없는 사건은 만들지 않습니다."),
 ("완패 엔딩","g.end_lose는 이용자를 놀리고 끝내지 않습니다. 아쉬움과 '다음엔 다른 걸로' 같은 복선을 팩마다 1줄 이상 둡니다."),
 ("기억 대사","m.*는 게임 시작 대사 자리에 g.start 대신 나옵니다. 다른 팩 이름, 결제·코인 이야기는 하지 않습니다."),
 ("검수","음성을 만들기 전에 PD가 팩 대사를 전부 읽고 확인합니다. 원작 설정표를 받으면 말투를 다시 맞춥니다."),
]

def migrate():
    """v1.1 → v1.2 한 번만 쓰는 변환 (2026-12-26 실행 완료)."""
    old=load_old()
    lines_all=[]; by_pack={}
    for pack,info in PACKS.items():
        rows = old.get(pack,[]) + parse_data(os.path.join(WORK,info["data"]))
        built=build_pack(pack,info["prefix"],info["archetype"],rows); by_pack[pack]=built; lines_all+=built
    common=build_pack("_common",COMMON["prefix"],COMMON["archetype"],old["_common"]); lines_all+=common
    write_all(lines_all, by_pack, build_talk())

def next_ids(lines, prefix):
    mx={"L":0,"X":0,"N":0}
    for r in lines:
        i=r["대사ID"]
        if not i.startswith(prefix): continue
        rest=i[len(prefix):]
        if rest[0]=="X": mx["X"]=max(mx["X"],int(rest[1:]))
        elif rest[0]=="N": mx["N"]=max(mx["N"],int(rest[1:]))
        else: mx["L"]=max(mx["L"],int(rest))
    return mx

def rebuild(add_files):
    """대사 DB(lines.csv·stage_talk.csv)를 원본으로 삼아 파생 시트를 다시 만든다.
    add_files: '@키 단계 / 감정 | 대사' 형식의 새 대사 파일. 파일 이름 앞부분 = 팩ID. 기존 ID는 절대 바꾸지 않고 뒤에 붙인다."""
    lines=list(csv.DictReader(open(os.path.join(OUT,"lines.csv"),encoding="utf-8-sig")))
    for r in lines:
        for c in ("단계","강도","수위","가중치","사용 테이크 수"): r[c]=int(r[c]) if str(r[c]).strip() not in ("",) else r[c]
    talks=list(csv.DictReader(open(os.path.join(OUT,"stage_talk.csv"),encoding="utf-8-sig")))
    for t in talks: t["단계"]=int(t["단계"]); t["수위"]=int(t["수위"])
    texts={(r["팩ID"],r["대사"]) for r in lines}
    for f in add_files:
        pack=os.path.basename(f).split("__")[0]; info=PACKS[pack]; pre=info["prefix"]
        mx=next_ids(lines,pre); added=0
        for r in parse_data(f):
            if (pack,r["text"]) in texts: continue
            k=r["key"]
            if k.startswith("ex."): mx["X"]+=1; lid=f"{pre}X{mx['X']:03d}"
            elif k.startswith("nv."): mx["N"]+=1; lid=f"{pre}N{mx['N']:02d}"
            else: mx["L"]+=1; lid=f"{pre}{mx['L']:04d}"
            voice="N" if "{" in r["text"] else "Y"; takes=3 if k.startswith(("ex.","nv.")) else 1
            lines.append({"대사ID":lid,"팩ID":pack,"성격 유형":info["archetype"],"상황 키":k,"단계":r["stage"],"종류":kind_of(k),
              "대사":r["text"],"감정":r["emotion"],"강도":intensity(r),"수위":spice(r),"희귀도":r["rarity"],"가중치":r["weight"],
              "음성":voice,"녹음 등급":grade(r) if voice=="Y" else "—","목표 길이(초)":target_len(r) if voice=="Y" else "",
              "사용 테이크 수":takes if voice=="Y" else 0,"연기 메모":r["memo"],"게임":game_of(k),"출처":r["src"],"이전 ID":""})
            texts.add((pack,r["text"])); added+=1
        print(f, "추가", added)
    def order(r):
        k="nv.*" if r["상황 키"].startswith("nv.") else r["상황 키"]
        return (r["팩ID"]=="", r["팩ID"], 0 if r["종류"]=="감탄사" else 1 if r["종류"]=="비언어" else 2, KEY_ORDER.get(k,999), r["단계"], r["대사ID"])
    lines.sort(key=order)
    by_pack={p:[r for r in lines if r["팩ID"]==p] for p in PACKS}
    write_all(lines, by_pack, talks)

def write_all(lines_all, by_pack, talks):
    clips=build_clips(); faces=build_faces(by_pack); script=build_script(lines_all,talks)
    os.makedirs(OUT,exist_ok=True)
    def wcsv(name,rows,cols=None):
        cols=cols or list(rows[0].keys())
        with open(os.path.join(OUT,name),"w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); [w.writerow(r) for r in rows]
    key_cols=["상황 키","분류","언제 나오나","단계 구분","말할 확률","대신 쓸 키","감탄사","리액션 영상","팩당 권장 줄 수(단계당)","비고"]
    keys=[dict(zip(key_cols,k)) for k in KEYS]
    wcsv("situation_keys.csv",keys,key_cols)
    wcsv("lines.csv",lines_all,LINE_COLS)
    wcsv("stage_talk.csv",talks,TALK_COLS)
    wcsv("clips.csv",clips); wcsv("faces.csv",faces); wcsv("voice_script.csv",script)
    wcsv("writing_rules.csv",[{"항목":a,"규칙":b} for a,b in RULES])
    # 팩별 현황
    status=[]
    for pack,info in PACKS.items():
        L=by_pack[pack]
        cells={(r["상황 키"],r["단계"]) for r in L if r["종류"] not in ("감탄사","비언어")}
        status.append({"팩ID":pack,"원작":info["work"],"성격 유형":info["archetype"],
          "대사(감탄사·비언어 제외)":sum(1 for r in L if r["종류"] in ("대사","기억 대사")),
          "감탄사":sum(1 for r in L if r["종류"]=="감탄사"),"비언어":sum(1 for r in L if r["종류"]=="비언어"),
          "단계 대화":sum(1 for t in talks if t["팩ID"]==pack),"상황 키 칸(키×단계)":len(cells),
          "수위 3 대사":sum(1 for r in L if r["수위"]==3),"희귀 R/SR":sum(1 for r in L if r["희귀도"]!="N"),
          "리액션 영상(필수/전체)":f"{sum(1 for c in clips if c['팩ID']==pack and c['필수/권장']=='필수')}/{sum(1 for c in clips if c['팩ID']==pack)}",
          "표정 컷인":sum(1 for f in faces if f["팩ID"]==pack),
          "녹음 컷":sum(1 for s in script if s["팩ID"]==pack),
          "상태":"v1.2 목표 규모" if sum(1 for r in L if r["종류"] in ("대사","기억 대사"))>=400 else "확장 중"})
    wcsv("pack_status.csv",status)
    # xlsx
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb=Workbook(); ws=wb.active; ws.title="안내"
    guide=[("히어하트 웹게임 대사·연출 DB v1.2 (2026-12-26)",),("",),
      ("시트","내용"),("팩별 현황","팩마다 대사·감탄사·영상·컷인·녹음 분량"),("상황 키","언제 어떤 대사가 나오는지, 대사가 없을 때 대신 쓸 키"),
      ("대사","모든 대사·감탄사·비언어. 감정 태그로 영상·컷인과 연결"),("단계 대화","단계 클리어 후 대화. 단계마다 변형 A·B·C"),
      ("리액션 영상","팩×단계×감정별 2초 리액션과 3초 결정타 영상 목록"),("표정 컷인","공개 순간에 뜨는 얼굴 클로즈업 일러스트 목록"),
      ("녹음 대본","성우 녹음용. 등급 A→B→C, 단계·감정 순"),("작성 규칙","대사를 쓰고 고칠 때 지킬 것"),("",),
      ("한 판의 연출 = 감탄사 + 표정 컷인 → 리액션 영상 → 짧은 대사. 자세한 규칙은 docs/01 기획서의 '대사·연출 시스템'에 있습니다.",)]
    for row in guide: ws.append(row)
    ws["A1"].font=Font(bold=True,size=14); ws.column_dimensions["A"].width=18; ws.column_dimensions["B"].width=70
    sheets=[("팩별 현황",status),("상황 키",keys),("대사",lines_all),("단계 대화",talks),("리액션 영상",clips),("표정 컷인",faces),("녹음 대본",script),("작성 규칙",[{"항목":a,"규칙":b} for a,b in RULES])]
    head=PatternFill("solid",fgColor="2F3B52")
    for name,rows in sheets:
        s=wb.create_sheet(name); cols=list(rows[0].keys()); s.append(cols)
        for r in rows: s.append([r[c] for c in cols])
        for i,c in enumerate(cols,1):
            cell=s.cell(row=1,column=i); cell.font=Font(bold=True,color="FFFFFF"); cell.fill=head
            width=max(len(str(c))*1.8, *[min(60,len(str(r[c]))*1.6) for r in rows[:200]])
            s.column_dimensions[get_column_letter(i)].width=max(8,min(60,width))
        s.freeze_panes="A2"; s.auto_filter.ref=s.dimensions
        for row in s.iter_rows(min_row=2):
            for cell in row: cell.alignment=Alignment(vertical="top",wrap_text=False)
    wb.save(os.path.join(OUT,"히어하트_웹게임_대사DB.xlsx"))
    for s in status: print(s)
    print("총 대사 행",len(lines_all),"단계 대화",len(talks),"영상",len(clips),"컷인",len(faces),"녹음",len(script))

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(description="히어하트 웹게임 대사 DB 도구")
    ap.add_argument("cmd",choices=["migrate","rebuild"])
    ap.add_argument("--db",required=True,help="dialogue-db 폴더")
    ap.add_argument("--old",help="migrate용 v1.1 폴더")
    ap.add_argument("--add",nargs="*",default=[],help="rebuild 때 붙일 새 대사 파일 (팩ID__설명.txt)")
    a=ap.parse_args(); OUT=a.db; OLD=a.old
    migrate() if a.cmd=="migrate" else rebuild(a.add)
