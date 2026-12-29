#!/usr/bin/env python3
"""대사 DB(CSV)를 prototype/index.html 안의 LINES·TALKS 데이터로 다시 넣고, 참참참 프로토타입도 다시 만든다.
사용: python3 tools/proto_data.py   (저장소 루트에서)"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND = {'감탄사': 'x', '비언어': 'n', '대사': 'l', '기억 대사': 'm'}
EP2 = {'bff-home-02', 'areum-mt-02', 'lazy-onsen-02', 'bff-trip-03', 'areum-sing-03', 'lazy-home-03', 'bff-visit-04', 'areum-room-04', 'lazy-move-04'}  # 2·3·4화 팩은 각 게임 프로토타입에만 넣음
rows = [r for r in csv.DictReader(open(R + '/dialogue-db/lines.csv', encoding='utf-8-sig')) if r['팩ID'] and r['팩ID'] not in EP2]
L = [[r['대사ID'], r['상황 키'], int(r['단계']), KIND[r['종류']], r['대사'], r['감정'], r['희귀도'], int(r['가중치']), r['음성'], r['팩ID']] for r in rows]
talks = {}
for t in csv.DictReader(open(R + '/dialogue-db/stage_talk.csv', encoding='utf-8-sig')):
    if t['팩ID'] in EP2: continue
    talks.setdefault(t['팩ID'], {}).setdefault(t['단계'], []).append({'id': t['대화ID'], 'q': t['캐릭터 질문'],
        'c': [[t['선택1 문구'], t['선택1 반응'], 'proceed'], [t['선택2 문구'], t['선택2 반응'], 'rematch_bonus'], [t['선택3 문구'], t['선택3 반응'], 'sudden_death']]})
p = R + '/prototype/index.html'
out = []
for line in open(p, encoding='utf-8').read().split('\n'):
    if line.startswith('let LINES='):
        line = ('let LINES=' + json.dumps(L, ensure_ascii=False, separators=(',', ':')) +
                '.map(r=>({id:r[0],key:r[1],stage:r[2],kind:r[3],text:r[4],emo:r[5],rar:r[6],w:r[7],voice:r[8],pack:r[9]}));')
    elif line.startswith('let TALKS='):
        line = 'let TALKS=' + json.dumps(talks, ensure_ascii=False, separators=(',', ':')) + ';'
    out.append(line)
open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('대사', len(L), '단계 대화', sum(len(v) for d in talks.values() for v in d.values()))

import subprocess, sys
subprocess.run([sys.executable, R + '/tools/build_cham.py'], check=True)
subprocess.run([sys.executable, R + '/tools/build_tap.py'], check=True)
subprocess.run([sys.executable, R + '/tools/build_tempt.py'], check=True)
