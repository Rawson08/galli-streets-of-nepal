"""Which boards of the street survey get a made-up name of the same trade instead, chosen by what is written on them. Run by bake_shop_signs.py each time the sheet is made,
so the numbers always belong to the sheet. usage alone: python -X utf8 tools/bake_boards_made.py [build/boards.json]   -> src/boards_made.json {n: boards in the sheet, made: {name: [numbers]}}"""
import json,re,sys
# say only what is sold: no name could be read
TRADE={'ज्वेलर्स','मेडिकल','डेन्टल','औषधी पसल','इम्पोरियम','Jutta'}
# stand here a second time
AGAIN={'न्यू तुलसी श्रृंगार','गणपति मिष्ठान भण्डार'}
def made(boards,word):
    o={}
    for i,b in enumerate(boards):
        n=b[0] or b[1]
        if n in TRADE|AGAIN or not b[1] and b[0] in word:o.setdefault(n,[]).append(i)
    json.dump({'n':len(boards),'made':o},open('src/boards_made.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print(sum(map(len,o.values())),'of',len(boards),'boards get a made-up name')
if __name__=='__main__':
    t=open('tools/bake_shop_signs.py',encoding='utf8').read();made(json.load(open((sys.argv[1:] or ['build/boards.json'])[0],encoding='utf8')),set(eval('dict('+re.search(r'^WORD=dict\((.*)\)\s*$',t,re.M)[1]+')').values()))
