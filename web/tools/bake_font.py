"""Small lettering font for the interface: only the letters the game uses. Run again after adding Nepali text.
usage: python bake_font.py <YatraOne-Regular.ttf> <game folder>   (needs fonttools; without the brotli package tools/font/brotli.py does it through node)"""
import sys,glob,re,subprocess,os
try:import brotli
except ImportError:os.environ['PYTHONPATH']=os.path.join(os.path.dirname(os.path.abspath(__file__)),'font')
f,g=sys.argv[1:3];t=''
for p in glob.glob(g+'/src/**/*.js',recursive=True)+[g+'/public/index.html',g+'/public/data/places.json']:t+=open(p,encoding='utf8').read()
ne=''.join(chr(c) for c in[*range(0x900,0x964),*range(0x966,0x980),0x200c,0x200d])   # the whole Nepali alphabet: any text can come later
o=g+'/public/data/ui/yatra.woff2'
subprocess.check_call([sys.executable,'-m','fontTools.subset',f,'--unicodes=U+20-7E,U+2013,U+2019,U+2026','--text='+ne,'--layout-features=*','--flavor=woff2','--no-hinting','--output-file='+o])
print(len(ne),'Nepali letters',os.path.getsize(o),'bytes')
