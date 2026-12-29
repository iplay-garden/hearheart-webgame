#!/usr/bin/env python3
"""타이밍 탭 프로토타입(prototype/timingtap.html)을 만든다.
스피드 가위바위보 프로토타입(prototype/index.html)을 틀로 쓰고, 판 진행만 타이밍 탭으로 바꾼다.
대사 데이터는 dialogue-db의 CSV에서 3화 팩 3종만 넣는다.
사용: python3 tools/build_tap.py   (저장소 루트에서. proto_data.py가 함께 실행함)"""
import csv, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = R + '/prototype/index.html'
DST = R + '/prototype/timingtap.html'
EP3 = ['bff-trip-03', 'areum-sing-03', 'lazy-home-03']
KIND = {'감탄사': 'x', '비언어': 'n', '대사': 'l', '기억 대사': 'm'}

h = open(SRC, encoding='utf-8').read()

def rep(old, new):
    global h
    if old not in h:
        raise SystemExit('틀에서 찾지 못함: ' + old[:60])
    h = h.replace(old, new, 1)

rep('<title>스피드 가위바위보 프로토타입</title>', '<title>타이밍 탭 프로토타입</title>')
h = re.sub(r'<meta name="claude:search" content="[^"]*">',
           '<meta name="claude:search" content="히어하트 작품 세 편의 캐릭터와 3화 타이밍 탭을 하는 모바일·PC 웹게임 프로토타입입니다. 그녀가 포즈를 잡는 순간 링 위 표시가 목표 구역을 지날 때 탭합니다.">', h, count=1)

i = h.find('const PACKS=['); j = h.find('];', i) + 2
h = h[:i] + """const PACKS=[
 {id:'bff-trip-03',prev:'bff-home-02',prev1:'bff-motel-01',work:'절친이 내남친 · 3화',name:'절친',place:'둘이 처음 간 여행, 바닷가 펜션의 밤',archetype:'장난',outfits:['선드레스','수영복 + 린넨 셔츠','3단계 의상(레이 화보 기준)'],colors:['#e9d7b8','#5f8fb0','#c98aa0'],room:['#23324a','#0b1020']},
 {id:'areum-sing-03',prev:'areum-mt-02',prev1:'areum-lab-01',work:'공대 아름이의 학점 비결 · 3화',name:'아름',place:'시험 끝난 날 밤, 노래방 룸',archetype:'승부욕',outfits:['니트 원피스 + 코트','니트 원피스','3단계 의상(레이 화보 기준)'],colors:['#7a6a5a','#b98a9a','#c98aa0'],room:['#3a1f3f','#120a16']},
 {id:'lazy-home-03',prev:'lazy-onsen-02',prev1:'lazy-home-01',work:'귀차니즘 여자친구 · 3화',name:'여자친구',place:'여행에서 돌아온 다음 날 아침, 그녀의 원룸',archetype:'나른',outfits:['남자친구 셔츠 + 반바지','남자친구 셔츠만','3단계 의상(레이 화보 기준)'],colors:['#dfe6ee','#eef1f5','#c98aa0'],room:['#5a4a3a','#1a140f']}];""" + h[j:]
rep("Object.assign(PACK,{idx:i,id:p.id,", "Object.assign(PACK,{idx:i,prev:p.prev,prev1:p.prev1,id:p.id,")

rep('"touch.more":["touch.poke"],"g.end_full":["g.end_win"]};',
    '"touch.more":["touch.poke"],"g.end_full":["g.end_win"],"tap.good":["tap.perfect"],"tap.miss_early":["tap.miss_late"],"tap.miss_late":["tap.miss_early"],'
    '"tap.miss_none":["tap.miss_late"],"ex.tap_perfect":["ex.w"],"ex.tap_miss":["ex.l"],"w.match_point":["w.equalize"],"l.match_point":["l.equalize"],'
    '"m.ep2_perfect":["m.ep2_won"],"m.saga_all":["m.ep2_won"]};')

# 기억: 2화(·1화) 기록과 잇기
rep("if(!m.games)c.push('m.first_meet');",
    "if(!m.games){const p=MEMALL[PACK.prev],p1=MEMALL[PACK.prev1];c.push((p&&p.clears&&p1&&p1.clears)?'m.saga_all':(!p||!p.games)?'m.ep2_none':(p.last&&p.last.won&&p.last.perfect)?'m.ep2_perfect':p.clears?'m.ep2_won':'m.ep2_lost')}")

a = h.find('async function round(bonus=false){'); b = h.find('function choose(i,el)')
h = h[:a] + r"""// 타이밍 탭: 단계별 링 한 바퀴·목표 구역·PERFECT 폭 [제안]
const TAPCFG={1:{lap:1600,zone:.18,perf:60},2:{lap:1300,zone:.15,perf:60},3:{lap:1000,zone:.13,perf:50}};
function ringEl(){let r=$('ring');if(r)return r;r=document.createElementNS('http://www.w3.org/2000/svg','svg');r.id='ring';r.setAttribute('viewBox','0 0 120 120');
 r.style.cssText='position:absolute;left:50%;top:60%;width:min(46vw,220px);transform:translate(-50%,-50%);display:none;filter:drop-shadow(0 4px 12px #000a)';
 r.innerHTML='<circle cx="60" cy="60" r="48" fill="none" stroke="#ffffff33" stroke-width="10"/><path id="rzone" fill="none" stroke="#ffd166" stroke-width="10" stroke-linecap="round"/><path id="rperf" fill="none" stroke="#ff4d6d" stroke-width="10"/><circle id="rdot" r="8" fill="#fff" cx="60" cy="12"/><text id="rtxt" x="60" y="66" text-anchor="middle" font-size="16" font-weight="900" fill="#fff"></text>';
 $('center').appendChild(r);return r}
function ringPt(e){return[60+48*Math.sin(e*2*Math.PI),60-48*Math.cos(e*2*Math.PI)]}
function arc(a0,a1){const[x0,y0]=ringPt(a0),[x1,y1]=ringPt(a1);return `M${x0.toFixed(2)} ${y0.toFixed(2)} A48 48 0 ${a1-a0>.5?1:0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`}
function tapBand(on){band([{t:'지금!',s:'Space · 1',c:'acc',off:!on,f:el=>choose(0,el)}])}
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
 const t=++T;S.phase='READY';S.bonus=bonus;hud();tapBand(false);$('timer').style.visibility='hidden';
 const cf=TAPCFG[S.stage],lap=cf.lap,pose='abc'[rnd(3)];
 if(Math.random()<.5)sayKey('tap.ready');
 await sleep(600);if(t!==T)return;
 const center=.35+Math.random()*.5,pf=cf.perf/lap; // 목표 구역 한가운데 (한 바퀴 중 위치, 서버가 정함)
 const r=ringEl();r.style.display='block';$('rzone').setAttribute('d',arc(center-cf.zone/2,center+cf.zone/2));$('rperf').setAttribute('d',arc(center-pf,center+pf));$('rtxt').textContent='';
 const pn=`s${S.stage}_pose_${pose}`;play(pn,{dur:lap});{const d=document.createElement('div');d.innerHTML=`<small>포즈 영상 ${esc(pn)}.mp4 · 정점 ${Math.round(center*lap)}ms</small>`;$('log').prepend(d)}
 S.phase='INPUT';tapBand(true);
 const t0=performance.now();let tapAt=null;
 await new Promise(res=>{resolvePick=()=>{tapAt=performance.now();res()};
  const step=()=>{if(t!==T){res();return}const e=(performance.now()-t0)/lap;if(e>=1){res();return}const[x,y]=ringPt(e);$('rdot').setAttribute('cx',x);$('rdot').setAttribute('cy',y);requestAnimationFrame(step)};requestAnimationFrame(step)});
 resolvePick=null;if(t!==T)return;
 let off=tapAt==null?null:(tapAt-t0)-center*lap;const half=cf.zone*lap/2;
 // 테스트 도구: 승 = PERFECT, 비김 = GOOD, 패 = 늦음
 if(S.force==='win')off=0;else if(S.force==='draw')off=half*.8;else if(S.force==='lose')off=half*1.6;
 const judge=off==null?'none':Math.abs(off)<=cf.perf?'perfect':Math.abs(off)<=half?'good':(off<0?'early':'late');
 const res=(judge==='perfect'||judge==='good')?1:2;
 S.phase='JUDGING';[...$('bandRow').children].forEach(b=>{b.disabled=true;b.classList.add('pressed')});
 logEv('tap_result',{stage:S.stage,pose,offsetMs:off==null?null:Math.round(off),judge});
 S.phase='REVEAL';$('rtxt').textContent=judge==='perfect'?'PERFECT':judge==='good'?'GOOD':'MISS';
 {const v=$(cur);if(!v.paused){v.pause();setTimeout(()=>v.play().catch(()=>{}),150)}}
 $('flash').classList.remove('go');void $('flash').offsetWidth;$('flash').classList.add('go');sfx('reveal');buzz(res===1?(judge==='perfect'?[20,30,20]:25):40);
 const cx=ctx3(res,bonus);let key=cx.key;
 if(!cx.clinch&&!bonus){if(res===1&&judge==='perfect'&&Math.random()<.5)key='tap.perfect';else if(res===1&&judge==='good'&&Math.random()<.3)key='tap.good';else if(res===2&&Math.random()<.5)key='tap.miss_'+(judge==='none'?'none':judge)}
 const line=Math.random()<cx.prob?pick(key,S.stage):null;
 const exl=pick(res===1?(judge==='perfect'&&!cx.clinch?'ex.tap_perfect':cx.ex):(cx.clinch?cx.ex:'ex.tap_miss'),S.stage,true);
 const emo=line?line.emo:exl?exl.emo:'의아';showEx(exl);const fname=showFace(emo,line);logEv('combo',{key,line:line&&line.id,ex:exl&&exl.id,face:fname});
 if(res===1){S.sp++;S.sc=0;if(!bonus){S.me++;if(!S.firstLead)S.firstLead='me'}sfx('win');
  const shot=`s${S.stage}_shot_${pose}${judge==='perfect'?'_p':''}`;S.gallery.push({id:shot,name:S.stage+'단계 포즈 '+pose.toUpperCase()+(judge==='perfect'?' · PERFECT 앵글':'')});
  const d=document.createElement('div');d.innerHTML=`<small>잡은 순간 스틸 ${esc(shot)}.png · 갤러리 저장</small>`;$('log').prepend(d)}
 else{S.sc++;S.sp=0;S.lostRounds++;if(!bonus){S.cpu++;if(!S.firstLead)S.firstLead='cpu'}$('char').classList.add('shake');setTimeout(()=>$('char').classList.remove('shake'),450);sfx('lose')}
 hud();await sleep(500);if(t!==T)return;r.style.display='none';
 if(line)showLine(line);else if(Math.random()<.5)showNv(emo);
 clearBand();S.phase='RESULT';
 const need=S.mode==='sudden'?1:3,willClear=!bonus&&S.me>=need,willFail=!bonus&&S.cpu>=need;
 if(cx.clinch||bonus)await react(cx,emo,null);
 else if(res===2){const mn=`s${S.stage}_miss_${'ab'[rnd(2)]}`;const d=document.createElement('div');d.innerHTML=`<small>놓침 영상 ${esc(mn)}.mp4</small>`;$('log').prepend(d);await play(mn,{dur:2000,skip:true,cls:'react-win'})}
 else await psleep(900);
 idle();if(t!==T)return;
 if(bonus){if(res===1)await flashNote('보너스 컷 해금 · 갤러리에 저장');return transition('normal')}
 if(willClear)return stageClear();
 if(willFail)return stageFail();
 round();
}
""" + h[b:]
rep("used:new Set(),drawChain:0,firstLead:null,lostRounds:0,touchN:0,lastClinch:''});", "used:new Set(),drawChain:0,firstLead:null,lostRounds:0,touchN:0,lastClinch:''});$('ring')&&($('ring').style.display='none');")
# 이어하기: 마지막 놓침 1회를 지우고 2번 놓친 상태에서 다시
rep("if(S.mode==='sudden'){S.me=0;S.cpu=1;S.mode='normal'}else S.cpu=1;", "if(S.mode==='sudden'){S.me=0;S.cpu=2;S.mode='normal'}else S.cpu=2;")
# 키보드: Space로 탭
rep("if(e.key===' '||e.key==='Enter'){if(skipFn){e.preventDefault();skipFn()}return}",
    "if(e.key===' '||e.key==='Enter'){e.preventDefault();if(skipFn){skipFn();return}if(S.phase==='INPUT'&&resolvePick){const b=$('bandRow').children[0];b&&b.click()}return}")

rep('<h1 class="disp">스피드 가위바위보</h1><p>캐릭터를 바꾸면 다른 게임이 됩니다</p>',
    '<h1 class="disp">타이밍 탭</h1><p>3화. 그녀가 "지금!" 하는 순간을 잡아요</p>')
rep('<ul class="rules"><li>한 단계는 3판 2선승, 모두 3단계입니다.</li><li>판마다 이길 확률은 1/2이고, 비기면 다시 합니다.</li>',
    '<ul class="rules"><li>링 위의 흰 점이 노란 구역을 지날 때 \'지금!\'이나 화면 아무 곳(PC는 Space)을 누릅니다. 빨간 한가운데면 PERFECT.</li><li>먼저 3번 잡으면 단계 클리어, 먼저 3번 놓치면 실패. 모두 3단계입니다.</li><li>단계가 오를수록 링이 빨라지고 구역이 좁아집니다. 잡은 순간은 스틸로 갤러리에 남습니다.</li>')
rep('프로토타입 v1.2 · ', '타이밍 탭 프로토타입 v0.2 (3화 팩, 대사 초안) · 2화 참참참을 같은 브라우저에서 해 봤으면 첫 대사가 그 기록을 기억합니다. 게임마다 링크를 따로 열면 지난 화 기록이 이어지지 않으니, 테스트 도구의 지난 화 기록 가정으로 첫 대사를 바꿔 보세요. ')
rep("<b>다음 만남 · 곧 공개</b><br>${esc(josa(PACK.name,'와','과'))}의 승부는 다른 게임에서 이어집니다.",
    "<b>4화 · 유혹 버티기 예고</b><br>다음엔 ${esc(josa(PACK.name,'가','이'))} 먼저 유혹합니다. 이번엔 당신이 참을 차례예요.")
rep('단축키: 1·2·3 선택', '단축키: Space 또는 1로 탭')


# ── v0.2 (12/29): 지난 화 기록 가정, 테스트 도구 문구 ──
rep("if(!m.games){const p=", "if(S.prevEp!=='auto')c.push({none:'m.ep2_none',lost:'m.ep2_lost',won:'m.ep2_won',perfect:'m.ep2_perfect',saga:'m.saga_all'}[S.prevEp]);\n if(!m.games){const p=")
rep("hour:'auto'}", "hour:'auto',prevEp:'auto'}")
rep("<span>접속 시각 가정</span>", "<span>지난 화 기록 가정 (첫 대사)</span>${seg('prevEp',[['auto','실제'],['none','안 함'],['lost','중도 종료'],['won','완주'],['perfect','무패 완주'],['saga','전 화 완주']])}<span>접속 시각 가정</span>")
rep("[['auto','무작위'],['win','승'],['lose','패'],['draw','비김']]", "[['auto','직접'],['win','PERFECT'],['draw','GOOD'],['lose','MISS']]")
rep("실제 판정은 서버가 1/3씩 균등하게 정합니다.", "실제 서비스에서는 누른 시각을 서버가 확인해 판정합니다.")
# 판정은 손을 뗄 때(click)가 아니라 닿는 순간(pointerdown)에 함. 화면 아무 곳이나 눌러도 됨
rep("$('bPause').onclick=pause;", """$('char').style.touchAction='none';
$('frame').addEventListener('pointerdown',e=>{if(S.phase!=='INPUT'||!resolvePick||$('ov').classList.contains('on')||e.target.closest('#hud'))return;choose(0,$('bandRow').children[0])});
$('bPause').onclick=pause;""")

rows = [r for r in csv.DictReader(open(R + '/dialogue-db/lines.csv', encoding='utf-8-sig')) if r['팩ID'] in EP3]
L = [[r['대사ID'], r['상황 키'], int(r['단계']), KIND[r['종류']], r['대사'], r['감정'], r['희귀도'], int(r['가중치']), r['음성'], r['팩ID']] for r in rows]
talks = {}
for t in csv.DictReader(open(R + '/dialogue-db/stage_talk.csv', encoding='utf-8-sig')):
    if t['팩ID'] not in EP3: continue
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
        line = '// 대사·연출 DB (dialogue-db에서 생성, 타이밍 탭 3화 팩 3종). tools/build_tap.py가 index.html을 틀로 만든 파일이므로 직접 고치지 말 것'
    out.append(line)
open(DST, 'w', encoding='utf-8').write('\n'.join(out))
print('타이밍 탭 프로토타입: 대사', len(L), '단계 대화', sum(len(v) for d in talks.values() for v in d.values()))
