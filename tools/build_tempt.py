#!/usr/bin/env python3
"""유혹 버티기 프로토타입(prototype/tempt.html)을 만든다.
스피드 가위바위보 프로토타입(prototype/index.html)을 틀로 쓰고, 판 진행만 '누르고 버티기'로 바꾼다.
대사 데이터는 dialogue-db의 CSV에서 4화 팩 3종만 넣는다.
사용: python3 tools/build_tempt.py   (저장소 루트에서. proto_data.py가 함께 실행함)"""
import csv, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = R + '/prototype/index.html'
DST = R + '/prototype/tempt.html'
EP4 = ['bff-visit-04', 'areum-room-04', 'lazy-move-04']
KIND = {'감탄사': 'x', '비언어': 'n', '대사': 'l', '기억 대사': 'm'}

h = open(SRC, encoding='utf-8').read()

def rep(old, new):
    global h
    if old not in h:
        raise SystemExit('틀에서 찾지 못함: ' + old[:60])
    h = h.replace(old, new, 1)

rep('<title>스피드 가위바위보 프로토타입</title>', '<title>유혹 버티기 프로토타입</title>')
h = re.sub(r'<meta name="claude:search" content="[^"]*">',
           '<meta name="claude:search" content="히어하트 작품 세 편의 캐릭터와 4화 유혹 버티기를 하는 모바일·PC 웹게임 프로토타입입니다. 그녀가 유혹하는 동안 참기 버튼을 누른 채 버팁니다.">', h, count=1)

i = h.find('const PACKS=['); j = h.find('];', i) + 2
h = h[:i] + """const PACKS=[
 {id:'bff-visit-04',prev:'bff-trip-03',prev1:'bff-home-02',work:'절친이 내남친 · 4화',name:'절친',place:'겨울밤, 이용자의 방',archetype:'장난',outfits:['롱패딩 + 미니 드레스','미니 드레스','3단계 의상(레이 화보 기준)'],colors:['#3b3f4a','#8a2f4a','#c98aa0'],room:['#2a2f3a','#0b0d12']},
 {id:'areum-room-04',prev:'areum-sing-03',prev1:'areum-mt-02',work:'공대 아름이의 학점 비결 · 4화',name:'아름',place:'방학 첫날 밤, 아름의 자취방',archetype:'승부욕',outfits:['실크 로브','레이스 슬립','3단계 의상(레이 화보 기준)'],colors:['#b9a7c9','#e8d9e4','#c98aa0'],room:['#2f2a3a','#100c16']},
 {id:'lazy-move-04',prev:'lazy-home-03',prev1:'lazy-onsen-02',work:'귀차니즘 여자친구 · 4화',name:'여자친구',place:'둘이 함께 살 새 집, 이사 첫날 밤',archetype:'나른',outfits:['멜빵 오버롤 + 크롭 탱크톱','크롭 탱크톱 + 속옷 하의','3단계 의상(레이 화보 기준)'],colors:['#5a7a9a','#e9e2d6','#c98aa0'],room:['#4a4036','#16120e']}];""" + h[j:]
rep("Object.assign(PACK,{idx:i,id:p.id,", "Object.assign(PACK,{idx:i,prev:p.prev,prev1:p.prev1,id:p.id,")

rep('"touch.more":["touch.poke"],"g.end_full":["g.end_win"]};',
    '"touch.more":["touch.poke"],"g.end_full":["g.end_win"],"tempt.gave_bait":["tempt.gave_release"],"tempt.gave_release":["tempt.gave_bait"],'
    '"tempt.held":["w.first"],"tempt.strip":["w.clinch"],"ex.tempt_held":["ex.w"],"ex.tempt_gave":["ex.l"],"w.match_point":["w.equalize"],"l.match_point":["l.equalize"],'
    '"m.ep3_perfect":["m.ep3_won"],"m.saga_all":["m.ep3_won"]};')

# 기억: 3화(·2화) 기록과 잇기
rep("if(!m.games)c.push('m.first_meet');",
    "if(!m.games){const p=MEMALL[PACK.prev],p1=MEMALL[PACK.prev1];c.push((p&&p.clears&&p1&&p1.clears)?'m.saga_all':(!p||!p.games)?'m.ep3_none':(p.last&&p.last.won&&p.last.perfect)?'m.ep3_perfect':p.clears?'m.ep3_won':'m.ep3_lost')}")

a = h.find('async function round(bonus=false){'); b = h.find('function choose(i,el)')
h = h[:a] + r"""// 유혹 버티기: 단계별 유혹 길이·미끼 확률 [제안]
const TEMPTCFG={1:{len:3000,bait:.30},2:{len:3500,bait:.40},3:{len:4000,bait:.50}};
// holdPid: '참기'를 누른 손가락. 판이 바뀌어 버튼이 새로 그려져도 같은 손가락이 떨어지면 바로 놓은 것으로 침
let holdPid=null,holding=false,holdOn=null,holdOff=null,baitFn=null;
function gaugeEl(){let g=$('gauge');if(g)return g;g=document.createElement('div');g.id='gauge';
 g.style.cssText='position:absolute;left:12%;right:12%;top:18%;height:10px;border-radius:6px;background:#ffffff22;display:none;box-shadow:0 2px 10px #0008';
 g.innerHTML='<div id="gfill" style="height:100%;width:0;background:linear-gradient(90deg,#ffd166,#ff4d6d);border-radius:6px"></div><div id="gtxt" class="disp" style="position:absolute;left:0;right:0;top:16px;text-align:center;font-size:15px;text-shadow:0 2px 6px #000"></div>';
 $('center').appendChild(g);return g}
function holdStart(){if(holding)return;holding=true;const b=$('bandRow').children[0];b&&b.classList.add('pressed');holdOn&&holdOn()}
function holdEnd(){holdPid=null;if(!holding)return;holding=false;const b=$('bandRow').children[0];b&&b.classList.remove('pressed');holdOff&&holdOff()}
function temptBand(baitOn){band([{t:'참기',s:'누른 채 유지 · Space',c:'acc'},{t:'다가가기',s:'미끼',c:'alt',off:!baitOn,f:()=>baitFn&&baitFn()}]);
 const hb=$('bandRow').children[0];hb.onclick=null;
 hb.onpointerdown=e=>{e.preventDefault();try{hb.setPointerCapture(e.pointerId)}catch(_){}holdPid=e.pointerId;holdStart()};
 hb.oncontextmenu=e=>e.preventDefault();hb.style.touchAction='none';hb.style.userSelect='none';
 // '참기'를 누른 채 다른 손가락으로 눌러도 되도록 click이 아니라 pointerdown으로 받음
 const bb=$('bandRow').children[1];bb.style.touchAction='none';bb.onpointerdown=()=>{if(!bb.disabled&&baitFn)baitFn()};
 if(holding)hb.classList.add('pressed')}
function setBait(on){const bb=$('bandRow').children[1];if(!bb)return;bb.disabled=!on;bb.classList.toggle('acc',on);bb.classList.toggle('alt',!on)}
for(const n of['pointerup','pointercancel'])addEventListener(n,e=>{if(e.pointerId===holdPid)holdEnd()});
document.addEventListener('visibilitychange',()=>{if(document.hidden)holdEnd()});
function ctx3(res,bonus){
 const win=res===1,side=win?'lose':'win',need=S.mode==='sudden'?1:3,me=S.me,cpu=S.cpu;
 if(bonus)return{key:win?'w.bonus':'l.bonus',side,ex:win?'ex.w.big':'ex.l',clinch:false,prob:1};
 if(S.mode==='sudden'){S.lastClinch=win?'w.sudden':'l.sudden';return{key:S.lastClinch,side,ex:win?'ex.w.big':'ex.l.big',clinch:true,prob:1}}
 let key,clinch=false;
 if(win){if(me+1>=need){clinch=true;key=cpu===0?'w.clinch_sweep':(S.firstLead==='me'?'w.clinch_close':'w.clinch_comeback')}
  else if(me+1===need-1&&cpu===need-1)key='w.match_point';else key=(me===0&&cpu===0)?'w.first':(me+1===cpu)?'w.equalize':'w.first'}
 else{if(cpu+1>=need){clinch=true;key=me===0?'l.clinch_sweep':(S.firstLead==='cpu'?'l.clinch_close':'l.clinch_comeback')}
  else if(cpu+1===need-1&&me===need-1)key='l.match_point';else key=(me===0&&cpu===0)?'l.first':(cpu+1===me)?'l.equalize':'l.first'}
 let flow=null;if(win){if(S.sc>=3)flow='f.break_cold';else if(S.sp+1>=3)flow='f.hot'}else{if(S.sp>=3)flow='f.break_hot';else if(S.sc+1>=3)flow='f.cold'}
 if(clinch)S.lastClinch=key;
 const big=clinch||(flow&&flow.startsWith('f.break'));
 return{key:clinch?key:(flow||key),side,ex:(win?'ex.w':'ex.l')+(big?'.big':''),clinch,prob:(clinch||flow)?1:.8};
}
async function round(bonus=false){
 const t=++T;S.phase='READY';S.bonus=bonus;hud();$('timer').style.visibility='hidden';
 const cf=TEMPTCFG[S.stage],L=cf.len,form='abc'[rnd(3)],g=gaugeEl();
 // 서버가 판마다 정해 보내는 값 (프로토타입은 여기서 뽑음): 미끼 유무와 시각
 const baitAt=Math.random()<cf.bait?Math.round(L*(1000+Math.random()*1200)/3000):null;
 temptBand(false);holdOn=holdOff=baitFn=null;
 if(Math.random()<.6)sayKey('tempt.ready');
 g.style.display='block';$('gfill').style.width='0';$('gtxt').textContent='참기를 누르면 시작';
 // 1.5초 안에 누르지 않으면 손을 뗀 상태로 시작 (= 바로 넘어감)
 const forced=S.force==='win'||S.force==='lose'||S.force==='draw';
 if(forced)holdStart();
 const firstWait=!S.warm; // 게임의 첫 판만 6초까지 기다림 (조작을 익힐 시간)
 const started=holding||await new Promise(res=>{holdOn=()=>res(true);setTimeout(()=>res(false),firstWait?6000:1500)});
 S.warm=true;holdOn=null;if(t!==T)return;
 S.phase='INPUT';let gave=null;
 if(!started)gave='release';
 else{
  const tn=`s${S.stage}_tempt_${form}`;play(tn,{dur:L});{const d=document.createElement('div');d.innerHTML=`<small>유혹 영상 ${esc(tn)}.mp4${baitAt!=null?' · 미끼 '+baitAt+'ms':''}</small>`;$('log').prepend(d)}
  $('char').classList.remove('cam-breath');$('char').style.setProperty('--camdur',(L*S.speed/1000)+'s');$('char').classList.add('cam-push');
  $('gtxt').textContent='버텨!';buzz(15);
  const t0=performance.now();let saidMid=false,baitShown=false;
  gave=await new Promise(res=>{
   holdOff=()=>res('release');baitFn=()=>{if(baitShown)res('bait')};
   const step=()=>{if(t!==T){res('abort');return}const e=performance.now()-t0;$('gfill').style.width=Math.min(100,e/L*100)+'%';
    if(!saidMid&&e>=L*.45){saidMid=true;if(Math.random()<.5)sayKey('tempt.during')}
    if(baitAt!=null&&!baitShown&&e>=baitAt){baitShown=true;setBait(true);sayKey('tempt.bait');buzz([20,40,20]);
     {const bn=`s${S.stage}_bait`;const d=document.createElement('div');d.innerHTML=`<small>미끼 영상 ${esc(bn)}.mp4</small>`;$('log').prepend(d)}
     if(S.force==='draw')setTimeout(()=>baitFn&&baitFn(),200);
     setTimeout(()=>{if(baitShown)setBait(false)},800)}
    if(S.force==='lose'&&e>=L*.5){holdEnd();return}
    if(e>=L){res(null);return}requestAnimationFrame(step)};requestAnimationFrame(step)});
  holdOff=baitFn=null;$('char').classList.remove('cam-push');if(gave==='abort'||t!==T)return;
 }
 setBait(false);if(forced)holdEnd();
 const res=gave?2:1;
 S.phase='JUDGING';[...$('bandRow').children].forEach(b=>{b.disabled=true});
 logEv('tempt_result',{stage:S.stage,bait:baitAt!=null,form,gaveBy:gave||'none'});
 S.phase='REVEAL';$('gtxt').textContent=res===1?'버텼다!':'넘어갔다…';
 $('flash').classList.remove('go');void $('flash').offsetWidth;$('flash').classList.add('go');sfx('reveal');buzz(res===1?[20,30,20]:120);
 const cx=ctx3(res,bonus);let key=cx.key;
 if(!cx.clinch&&!bonus){if(res===1&&Math.random()<.5)key='tempt.held';else if(res===2&&Math.random()<(gave==='bait'?.6:.5))key='tempt.gave_'+gave}
 const line=Math.random()<cx.prob?pick(key,S.stage):null;
 const exl=pick(cx.clinch?cx.ex:(res===1?'ex.tempt_held':'ex.tempt_gave'),S.stage,true);
 const emo=line?line.emo:exl?exl.emo:'의아';showEx(exl);const fname=showFace(emo,line);logEv('combo',{key,line:line&&line.id,ex:exl&&exl.id,face:fname});
 if(res===1){S.sp++;S.sc=0;if(!bonus){S.me++;if(!S.firstLead)S.firstLead='me'}sfx('win')}
 else{S.sc++;S.sp=0;S.lostRounds++;if(!bonus){S.cpu++;if(!S.firstLead)S.firstLead='cpu'}sfx('lose');
  // 넘어갔을 때는 카메라가 한 번 더 다가감
  $('char').style.setProperty('--camdur','0.6s');$('char').classList.add('cam-push');setTimeout(()=>$('char').classList.remove('cam-push'),700)}
 hud();await sleep(500);if(t!==T)return;g.style.display='none';
 if(line)showLine(line);else if(Math.random()<.5)showNv(emo);
 clearBand();S.phase='RESULT';
 const need=S.mode==='sudden'?1:3,willClear=!bonus&&S.me>=need,willFail=!bonus&&S.cpu>=need;
 if(cx.clinch||bonus)await react(cx,emo,null);
 else{const mn=`s${S.stage}_${res===1?'held':'gave'}_${'ab'[rnd(2)]}`;const d=document.createElement('div');d.innerHTML=`<small>${res===1?'버팀':'넘어감'} 영상 ${esc(mn)}.mp4</small>`;$('log').prepend(d);await play(mn,{dur:2000,skip:true,cls:res===1?'react-lose2':'react-win'})}
 idle();if(t!==T)return;
 if(bonus){if(res===1)await flashNote('보너스 컷 해금 · 갤러리에 저장');return transition('normal')}
 if(willClear)return stageClear();
 if(willFail)return stageFail();
 round();
}
""" + h[b:]
# 단계를 깨면 그녀가 스스로 벗기 직전 한마디 ("이래도 버틸 거야?")
rep(" await psleep(900);\n if(S.stage<3)stageTalk();else final();",
    " await psleep(900);\n if(S.stage<3){const sl=sayKey('tempt.strip');if(sl)await psleep(1600);stageTalk()}else final();")
rep("used:new Set(),drawChain:0,firstLead:null,lostRounds:0,touchN:0,lastClinch:''});",
    "used:new Set(),drawChain:0,firstLead:null,lostRounds:0,touchN:0,lastClinch:''});$('gauge')&&($('gauge').style.display='none');")
# 이어하기: 마지막 넘어감 1회를 지우고 2번 넘어간 상태에서 다시 (3점 기준)
rep("if(S.mode==='sudden'){S.me=0;S.cpu=1;S.mode='normal'}else S.cpu=1;", "if(S.mode==='sudden'){S.me=0;S.cpu=2;S.mode='normal'}else S.cpu=2;")
# 키보드: Space를 누른 채 유지
rep("if(e.key===' '||e.key==='Enter'){if(skipFn){e.preventDefault();skipFn()}return}",
    "if(e.key===' '){e.preventDefault();if(skipFn&&!['READY','INPUT'].includes(S.phase)){skipFn();return}if(!e.repeat&&['READY','INPUT'].includes(S.phase))holdStart();return}\n if(e.key==='Enter'){if(skipFn){e.preventDefault();skipFn()}return}")
rep("addEventListener('keydown',e=>{", "addEventListener('keyup',e=>{if(e.key===' ')holdEnd()});\naddEventListener('blur',()=>holdEnd());\naddEventListener('keydown',e=>{")

rep('<h1 class="disp">스피드 가위바위보</h1><p>캐릭터를 바꾸면 다른 게임이 됩니다</p>',
    '<h1 class="disp">유혹 버티기</h1><p>4화. 이번엔 그녀가 먼저 다가와요. 버텨 봐요</p>')
rep('<ul class="rules"><li>한 단계는 3판 2선승, 모두 3단계입니다.</li><li>판마다 이길 확률은 1/2이고, 비기면 다시 합니다.</li>',
    '<ul class="rules"><li>그녀가 유혹하는 동안 \'참기\'(PC는 Space)를 누른 채 버팁니다. 게이지가 다 차면 버틴 것, 중간에 손을 떼면 넘어간 것.</li><li>가끔 미끼와 함께 \'다가가기\'가 번쩍입니다. 누르면 넘어갑니다.</li><li>먼저 3번 버티면 단계 클리어(그녀가 스스로 한 겹 벗음), 먼저 3번 넘어가면 실패. 모두 3단계입니다.</li>')
rep('프로토타입 v1.2 · ', '유혹 버티기 프로토타입 v0.2 (4화 팩, 대사 초안) · 3화 타이밍 탭을 같은 브라우저에서 해 봤으면 첫 대사가 그 기록을 기억합니다. 게임마다 링크를 따로 열면 지난 화 기록이 이어지지 않으니, 테스트 도구의 지난 화 기록 가정으로 첫 대사를 바꿔 보세요. ')
rep('단축키: 1·2·3 선택', '단축키: Space를 누른 채 유지')


# ── v0.2 (12/29): 지난 화 기록 가정, 테스트 도구 문구 ──
rep("if(!m.games){const p=", "if(S.prevEp!=='auto')c.push({none:'m.ep3_none',lost:'m.ep3_lost',won:'m.ep3_won',perfect:'m.ep3_perfect',saga:'m.saga_all'}[S.prevEp]);\n if(!m.games){const p=")
rep("hour:'auto'}", "hour:'auto',prevEp:'auto'}")
rep("<span>접속 시각 가정</span>", "<span>지난 화 기록 가정 (첫 대사)</span>${seg('prevEp',[['auto','실제'],['none','안 함'],['lost','중도 종료'],['won','완주'],['perfect','무패 완주'],['saga','전 화 완주']])}<span>접속 시각 가정</span>")
rep("[['auto','무작위'],['win','승'],['lose','패'],['draw','비김']]", "[['auto','직접'],['win','버팀'],['lose','손 뗌'],['draw','미끼 누름']]")
rep("실제 판정은 서버가 1/3씩 균등하게 정합니다.", "실제 서비스에서는 미끼 시각을 서버가 정하고, 누른 시각과 뗀 시각을 서버가 확인합니다.")
rep("lostRounds:0,touchN:0,lastClinch:''});", "lostRounds:0,touchN:0,lastClinch:'',warm:false});")

rows = [r for r in csv.DictReader(open(R + '/dialogue-db/lines.csv', encoding='utf-8-sig')) if r['팩ID'] in EP4]
L = [[r['대사ID'], r['상황 키'], int(r['단계']), KIND[r['종류']], r['대사'], r['감정'], r['희귀도'], int(r['가중치']), r['음성'], r['팩ID']] for r in rows]
talks = {}
for t in csv.DictReader(open(R + '/dialogue-db/stage_talk.csv', encoding='utf-8-sig')):
    if t['팩ID'] not in EP4: continue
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
        line = '// 대사·연출 DB (dialogue-db에서 생성, 유혹 버티기 4화 팩 3종). tools/build_tempt.py가 index.html을 틀로 만든 파일이므로 직접 고치지 말 것'
    out.append(line)
open(DST, 'w', encoding='utf-8').write('\n'.join(out))
print('유혹 버티기 프로토타입: 대사', len(L), '단계 대화', sum(len(v) for d in talks.values() for v in d.values()))
