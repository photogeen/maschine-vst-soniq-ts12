from pathlib import Path as P
import re,json
rows=[];defaults=[]
def add(key,name,lo=0,hi=100,default=0,opts=None):
 if opts:hi=len(opts)-1
 rows.append((key,name,lo,hi,opts or []));defaults.append((default-lo)/(hi-lo))
add('bank','BANK',0,2049);add('preset','PRESET',0,99);add('master','LEVEL dB',-24,6,-4)
add('random','RANDOM',opts=['Off','Roll'])
add('pitch','BEND',-8192,8191);add('mod','MOD',0,127);add('pressure','PRESSURE',0,127);add('pedal','DAMPER',opts=['Off','On'])
add('shift','TRANSPOSE',-24,24);add('vel','VELOCITY',1,150,100);add('switch1','PATCH 1',opts=['Off','On']);add('switch2','PATCH 2',opts=['Off','On'])
add('hp','LOW CUT',0,100);add('lp','HIGH CUT',0,100);add('pan','PAN',-100,100);add('width','WIDTH',0,150,100)
add('effects','FX MODE',opts=['ECO','Original'])
assert len(rows)==17
if __name__=='__main__':
 q=json.dumps
 P('src/bank.rs').write_text('const N:usize=17;static SPECS:[Spec;N]=[\n'+''.join('Spec{key:%s,name:%s,lo:%s.,hi:%s.,options:&%s},\n'%(q(k),q(n),l,h,q(o)) for k,n,l,h,o in rows)+'];\nconst DEFAULTS:[f64;N]='+str(defaults)+';\n')
