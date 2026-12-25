"""Boards of docs/surveyed_boards.json: they come after all others in the sheet, so no other number changes, and are never replaced by a made-up name. bake_shop_signs.py calls add().
usage alone, with the list of boards the sheet was made from: python -X utf8 tools/surveyed_boards.py build/boards.json   -> src/realshops_data.json, src/surveyed.json, build/boards.json; then node tools/bake_shop_signs.mjs"""
import json,sys
# goods (old kind), picture in the shop (src/shopfronts.js)
SHOP={'cycle':(5,22),'beauty parlour':(13,13),'electrical':(5,19),'mobile':(2,2)}
def add(rows,boards):
    L=json.load(open('docs/surveyed_boards.json',encoding='utf8'))['boards'];o=[]
    for s in L:
        n=len(boards);boards.append((s['ne'],s['en'],s['bg'],s['fg'],'',''));g,k=SHOP[s['kind']];rows.append([round(s['x']*10),round(s['z']*10),s['facing'],round(s['w']*10),n,g,0,k]);o.append([n,s['ne'] or s['en']])
    json.dump(o,open('src/surveyed.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print(len(L),'surveyed boards from number',o[0][0])
if __name__=='__main__':
    B=[tuple(b) for b in json.load(open(sys.argv[1],encoding='utf8'))];R=json.load(open('src/realshops_data.json'));N={s['ne'] or s['en'] for s in json.load(open('docs/surveyed_boards.json',encoding='utf8'))['boards']}
    B=[b for b in B if (b[0] or b[1]) not in N];R=[r for r in R if r[4]<len(B)];assert max(r[4] for r in R)==len(B)-1,'this list does not belong to the sheet'
    add(R,B);json.dump(R,open('src/realshops_data.json','w'),separators=(',',':'));json.dump(B,open('build/boards.json','w',encoding='utf8'),ensure_ascii=False)
    m=json.load(open('src/boards_made.json',encoding='utf8'));m['n']=len(B);json.dump(m,open('src/boards_made.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
