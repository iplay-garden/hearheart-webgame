#!/usr/bin/env python3
"""참참참 프로토타입(prototype/chamchamcham.html)을 만든다.
스피드 가위바위보 프로토타입(prototype/index.html)을 틀로 쓰고, 판 진행만 참참참으로 바꾼다.
대사 데이터는 dialogue-db의 CSV에서 2화 팩 3종만 넣는다.
사용: python3 tools/build_cham.py   (저장소 루트에서. 대사 DB를 고친 뒤에는 proto_data.py와 함께 다시 실행)"""
import csv, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = R + '/prototype/index.html'
DST = R + '/prototype/chamchamcham.html'
EP2 = ['bff-home-02', 'areum-mt-02', 'lazy-onsen-02']
KIND = {'감탄사': 'x', '비언어': 'n', '대사': 'l', '기억 대사': 'm'}

h = open(SRC, encoding='utf-8').read()

def rep(old, new, count=1):
    global h
    if old not in h:
        raise SystemExit('틀에서 찾지 못함: ' + old[:60])
    h = h.replace(old, new, count)

# ── 제목·설명 ──
rep('<title>스피드 가위바위보 프로토타입</title>', '<title>참참참 프로토타입</title>')
h = re.sub(r'<meta name="claude:search" content="[^"]*">',
           '<meta name="claude:search" content="히어하트 작품 세 편의 캐릭터와 참참참을 해서 세 단계를 깨는 모바일·PC 웹게임 프로토타입(2화)입니다. 공격 차례엔 캐릭터 고개를, 수비 차례엔 손가락을 피합니다.">', h, count=1)

# ── 팩: 2화 3종 ──
i = h.find('const PACKS=['); j = h.find('];', i) + 2
h = h[:i] + """const PACKS=[
 {id:'bff-home-02',prev:'bff-motel-01',work:'절친이 내남친 · 2화',name:'절친',place:'며칠 뒤, 그녀의 자취방',archetype:'장난',outfits:['오버사이즈 맨투맨','나시','3단계 의상(레이 화보 기준)'],colors:['#6b7f9a','#e6d6cf','#c98aa0'],room:['#33303f','#100e16']},
 {id:'areum-mt-02',prev:'areum-lab-01',work:'공대 아름이의 학점 비결 · 2화',name:'아름',place:'학과 엠티 숙소의 빈 방, 새벽',archetype:'승부욕',outfits:['학과 후드티','크롭 티','3단계 의상(레이 화보 기준)'],colors:['#4a5a7a','#d9c2b0','#c98aa0'],room:['#1f2a33','#0a0f13']},
 {id:'lazy-onsen-02',prev:'lazy-home-01',work:'귀차니즘 여자친구 · 2화',name:'여자친구',place:'둘이 간 온천 여행, 료칸 방',archetype:'나른',outfits:['유카타 + 하오리','유카타','3단계 의상(레이 화보 기준)'],colors:['#7a5a6e','#e8dcc8','#c98aa0'],room:['#3a2e28','#130e0b']}];""" + h[j:]
rep("Object.assign(PACK,{idx:i,id:p.id,", "Object.assign(PACK,{idx:i,prev:p.prev,id:p.id,")

# ── 대체 키 ──
rep('"touch.more":["touch.poke"],"g.end_full":["g.end_win"]};',
    '"touch.more":["touch.poke"],"g.end_full":["g.end_win"],"cham.dodge_chain":["cham.dodge"],"m.ep1_perfect":["m.ep1_won"]};')

# ── 기억: 1화(가위바위보) 기록과 잇기 ──
rep("if(!m.games)c.push('m.first_meet');",
    "if(!m.games){const p=MEMALL[PACK.prev];c.push(!p||!p.games?'m.ep1_none':(p.last&&p.last.won&&p.last.perfect)?'m.ep1_perfect':p.clears?'m.ep1_won':'m.ep1_lost')}")

# ── 판 진행: 참참참 ──
a = h.find('async function round(bonus=false){'); b = h.find('function choose(i,el)')
h = h[:a] + r"""const DIRS=['왼쪽','오른쪽'],DIRK=['left','right'];
function dirBand(on){band(DIRS.map((d,i)=>({t:d,s:i?'2 · →':'1 · ←',off:!on,f:el=>choose(i,el)})))}
async function round(bonus=false){
 const t=++T;S.phase='READY';S.bonus=bonus;
 const atk=bonus||S.mode==='sudden'?true:S.turn%2===0;S.atk=atk;hud();dirBand(false);$('timer').style.visibility='hidden';
 {const c=$('count');c.textContent=atk?'내 공격':'내 수비';c.style.fontSize='clamp(34px,11vw,60px)';c.classList.remove('go');void c.offsetWidth;c.classList.add('go')}
 if(Math.random()<.6)sayKey(atk?'cham.atk':'cham.def');
 await sleep(700);if(t!==T)return;
 S.phase='COUNTDOWN';$('count').style.fontSize='';
 for(let k=0;k<3;k++){const c=$('count');c.textContent=k<2?'참':'참!';c.classList.remove('go');void c.offsetWidth;c.classList.add('go');sfx('tick');$('char').classList.remove('punch');void $('char').offsetWidth;$('char').classList.add('punch');
  if(k===2)break;await sleep(350);if(t!==T)return}
 S.phase='INPUT';dirBand(true);
 const ti=$('timerI');$('timer').style.visibility='visible';ti.style.transition='none';ti.style.transform='scaleX(1)';void ti.offsetWidth;ti.style.transition='transform 1.2s linear';ti.style.transform='scaleX(0)';
 let p=await new Promise(r=>{resolvePick=r;setTimeout(()=>r('timeout'),1200)});
 resolvePick=null;if(t!==T)return;$('count').classList.remove('go');$('count').style.opacity=0;
 const auto=p==='timeout';if(auto){p=rnd(2);sayKey('g.timeout',0)}
 ti.style.transition='none';
 S.phase='JUDGING';[...$('bandRow').children].forEach((b,i)=>{b.disabled=true;b.classList.toggle('pressed',i===p)});
 await sleep(60+rnd(80));if(t!==T)return; // 서버 판정 대기 (가짜)
 // 테스트 도구의 '승'은 이용자 점수, '패'는 캐릭터 점수, '비김'은 점수 없음(피함)
 const same=S.force==='win'?atk:S.force==='lose'?!atk:S.force==='draw'?false:rnd(2)===0;
 const c=same?p:1-p,caught=p===c,res=caught?(atk?1:2):0;
 S.turn++;
 logEv('round_result',{stage:S.stage,atk,me:DIRK[p],cpu:DIRK[c],res,auto});
 const clip=`s${S.stage}_${atk?'look':'point'}_${DIRK[c]}`;
 S.phase='REVEAL';const pv=play(clip,{dur:2000,cls:''});{const d=document.createElement('div');d.innerHTML=`<small>${atk?'고개':'가리키기'} 영상 ${esc(clip)}.mp4 · ${atk?'캐릭터가 고개를':'캐릭터가 손가락을'} ${DIRS[c]}으로</small>`;$('log').prepend(d)}
 await sleep(300);if(t!==T)return;
 $('rHand').textContent=(atk?'고개 ':'손가락 ')+(c?'→':'←');$('rRes').textContent=res===1?(auto?'자동 선택 · 잡았다!':'잡았다!'):res===2?(auto?'자동 선택 · 잡혔다':'잡혔다'):atk?'피했다…':'피했다!';
 const rv=$('reveal');rv.classList.remove('pop');void rv.offsetWidth;rv.classList.add('pop');sfx('reveal');buzz(res?[30,30,30]:20);
 let cx,line,exl;
 if(res===0){S.drawChain++;const key=S.drawChain>=2&&Math.random()<.5?'cham.dodge_chain':atk?'cham.dodge':'cham.escape';
  cx={key,side:'draw',ex:atk?'ex.cham_dodge':'ex.cham_escape',clinch:false,prob:.7}}
 else{cx=ctxOf(res,bonus)}
 line=Math.random()<cx.prob?pick(cx.key,S.stage):null;exl=pick(cx.ex,S.stage,true);
 const emo=line?line.emo:exl?exl.emo:'의아';showEx(exl);const fname=showFace(emo,line);logEv('combo',{key:cx.key,line:line&&line.id,ex:exl&&exl.id,face:fname});
 if(res===1){S.sp++;S.sc=0;if(!bonus){S.me++;if(!S.firstLead)S.firstLead='me'}$('flash').classList.remove('go');void $('flash').offsetWidth;$('flash').classList.add('go');sfx('win')}
 else if(res===2){S.sc++;S.sp=0;S.lostRounds++;if(!bonus){S.cpu++;if(!S.firstLead)S.firstLead='cpu'}$('char').classList.add('shake');setTimeout(()=>$('char').classList.remove('shake'),450);sfx('lose')}
 hud();
 await sleep(500);if(t!==T)return;
 if(line)showLine(line);else if(Math.random()<.5)showNv(emo);
 clearBand();await pv;if(t!==T)return;rv.classList.remove('pop');S.phase='RESULT';
 if(res===0){idle();await sleep(250);if(t!==T)return;return round(bonus)}
 const need=S.mode==='sudden'?1:2;
 const willClear=!bonus&&S.me>=need,willFail=!bonus&&S.cpu>=need;
 await react(cx,emo,null);idle();if(t!==T)return;
 if(bonus){
  if(res===1){S.gallery.push({id:'bonus_s'+S.stage,name:S.stage+'단계 보너스 스틸'});await flashNote('보너스 컷 해금 · 갤러리에 저장')}
  return transition('normal');
 }
 if(willClear)return stageClear();
 if(willFail)return stageFail();
 round();
}
""" + h[b:]
rep("function choose(i,el){if(S.phase!=='INPUT'", "function choose(i,el){if(S.phase!=='INPUT'")
# 게임·단계 시작 때 차례를 처음으로
rep("used:new Set(),drawChain:0,firstLead:null,lostRounds:0,touchN:0,lastClinch:''});", "used:new Set(),drawChain:0,firstLead:null,lostRounds:0,touchN:0,lastClinch:'',turn:0});")
rep("S.stage++;S.me=0;S.cpu=0;S.firstLead=null;S.touchN=0;S.lastClinch='';S.mode=next;", "S.stage++;S.me=0;S.cpu=0;S.firstLead=null;S.touchN=0;S.lastClinch='';S.turn=0;S.drawChain=0;S.mode=next;")
# 이어하기는 캐릭터 1점에서 이용자 공격부터
rep("if(S.mode==='sudden'){S.me=0;S.cpu=1;S.mode='normal'}else S.cpu=1;", "if(S.mode==='sudden'){S.me=0;S.cpu=1;S.mode='normal'}else S.cpu=1;S.turn=0;S.drawChain=0;")
# 키보드: 왼쪽·오른쪽 화살표
rep("const i='123'.indexOf(e.key);if(i<0)return;",
    "let i='123'.indexOf(e.key);if(e.key==='ArrowLeft')i=0;if(e.key==='ArrowRight')i=1;if(i<0)return;")

# ── 화면 문구 ──
rep('<h1 class="disp">스피드 가위바위보</h1><p>캐릭터를 바꾸면 다른 게임이 됩니다</p>',
    '<h1 class="disp">참참참</h1><p>1화 그 일 이후, 같은 그녀와 다른 곳에서</p>')
rep('<ul class="rules"><li>한 단계는 3판 2선승, 모두 3단계입니다.</li><li>판마다 이길 확률은 1/2이고, 비기면 다시 합니다.</li>',
    '<ul class="rules"><li>내 공격: 세 번째 "참!"에 왼쪽·오른쪽을 가리킵니다. 캐릭터 고개가 같은 쪽이면 1점.</li><li>내 수비: 캐릭터가 가리키는 쪽을 피해 고개를 돌립니다. 같은 쪽이면 캐릭터 1점.</li><li>공격·수비는 판마다 바뀌고, 먼저 2점을 내면 단계 클리어. 모두 3단계입니다.</li><li>입력 제한은 1.2초, 판마다 점수가 날 확률은 1/2입니다.</li>')
rep('프로토타입 v1.2 · ', '참참참 프로토타입 v0.2 (2화 팩) · 1화 가위바위보를 같은 브라우저에서 해 봤으면 첫 대사가 그 기록을 기억합니다. 게임마다 링크를 따로 열면 지난 화 기록이 이어지지 않으니, 테스트 도구의 지난 화 기록 가정으로 첫 대사를 바꿔 보세요. ')
rep("<b>다음 만남 · 곧 공개</b><br>${esc(josa(PACK.name,'와','과'))}의 승부는 다른 게임에서 이어집니다.",
    "<b>3화 · 타이밍 탭 예고</b><br>${esc(josa(PACK.name,'와','과'))}의 이야기는 3화에서 이어집니다.")
rep('단축키: 1·2·3 선택', '단축키: ←·→ 또는 1·2 선택')

# ── 대사 데이터: 2화 팩만 ──

# ── v0.2 (12/29): 지난 화 기록 가정, 테스트 도구 문구 ──
rep("if(!m.games){const p=", "if(S.prevEp!=='auto')c.push({none:'m.ep1_none',lost:'m.ep1_lost',won:'m.ep1_won',perfect:'m.ep1_perfect',saga:'m.saga_all'}[S.prevEp]);\n if(!m.games){const p=")
rep("hour:'auto'}", "hour:'auto',prevEp:'auto'}")
rep("<span>접속 시각 가정</span>", "<span>지난 화 기록 가정 (첫 대사)</span>${seg('prevEp',[['auto','실제'],['none','안 함'],['lost','중도 종료'],['won','완주'],['perfect','무패 완주']])}<span>접속 시각 가정</span>")
rep("[['auto','무작위'],['win','승'],['lose','패'],['draw','비김']]", "[['auto','무작위'],['win','내 점수'],['lose','상대 점수'],['draw','피함']]")
rep("실제 판정은 서버가 1/3씩 균등하게 정합니다.", "실제 판정은 서버가 정하고, 판마다 점수가 날 확률은 1/2입니다.")
rep("font-size:clamp(34px,11vw,48px);box-shadow", "font-size:clamp(24px,7.4vw,34px);white-space:nowrap;box-shadow")
# 화면을 왼쪽·오른쪽으로 밀어서도 고름 (40px 이상)
rep("$('bPause').onclick=pause;", """let swX=null;$('char').style.touchAction='none';
$('char').addEventListener('pointerdown',e=>{swX=S.phase==='INPUT'?e.clientX:null});
addEventListener('pointerup',e=>{if(swX==null)return;const dx=e.clientX-swX;swX=null;if(Math.abs(dx)>=40)choose(dx<0?0:1,$('bandRow').children[dx<0?0:1])});
$('bPause').onclick=pause;""")

rows = [r for r in csv.DictReader(open(R + '/dialogue-db/lines.csv', encoding='utf-8-sig')) if r['팩ID'] in EP2]
L = [[r['대사ID'], r['상황 키'], int(r['단계']), KIND[r['종류']], r['대사'], r['감정'], r['희귀도'], int(r['가중치']), r['음성'], r['팩ID']] for r in rows]
talks = {}
for t in csv.DictReader(open(R + '/dialogue-db/stage_talk.csv', encoding='utf-8-sig')):
    if t['팩ID'] not in EP2: continue
    talks.setdefault(t['팩ID'], {}).setdefault(t['단계'], []).append({'id': t['대화ID'], 'q': t['캐릭터 질문'],
        'c': [[t['선택1 문구'], t['선택1 반응'], 'proceed'], [t['선택2 문구'], t['선택2 반응'], 'rematch_bonus'], [t['선택3 문구'], t['선택3 반응'], 'sudden_death']]})
out = []
for line in h.split('\n'):
    if line.startswith('let LINES='):
        line = ('let LINES=' + json.dumps(L, ensure_ascii=False, separators=(',', ':')) +
                '.map(r=>({id:r[0],key:r[1],stage:r[2],kind:r[3],text:r[4],emo:r[5],rar:r[6],w:r[7],voice:r[8],pack:r[9]}));')
    elif line.startswith('let TALKS='):
        line = 'let TALKS=' + json.dumps(talks, ensure_ascii=False, separators=(',', ':')) + ';'
    elif line.startswith('// 대사·연출 DB v1.2'):
        line = '// 대사·연출 DB (dialogue-db에서 생성, 참참참 2화 팩 3종). tools/build_cham.py가 index.html을 틀로 만든 파일이므로 직접 고치지 말 것'
    out.append(line)
open(DST, 'w', encoding='utf-8').write('\n'.join(out))
print('참참참 프로토타입: 대사', len(L), '단계 대화', sum(len(v) for d in talks.values() for v in d.values()))
