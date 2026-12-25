# brotli through node's own zlib, for fontTools
import subprocess
MODE_GENERIC,MODE_TEXT,MODE_FONT=0,1,2;error=RuntimeError;__version__='1.1.0'
def _run(js,d):return subprocess.run(['node','-e',"const z=require('zlib'),b=require('fs').readFileSync(0);process.stdout.write("+js+")"],input=bytes(d),capture_output=True,check=True).stdout
def compress(d,mode=0,quality=11,lgwin=22,lgblock=0):return _run("z.brotliCompressSync(b,{params:{[z.constants.BROTLI_PARAM_MODE]:%d,[z.constants.BROTLI_PARAM_QUALITY]:11,[z.constants.BROTLI_PARAM_LGWIN]:22,[z.constants.BROTLI_PARAM_SIZE_HINT]:b.length}})"%mode,d)
def decompress(d):return _run("z.brotliDecompressSync(b)",d)
