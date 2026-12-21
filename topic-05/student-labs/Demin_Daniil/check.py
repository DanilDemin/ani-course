from pathlib import Path
import tempfile,subprocess,re,sys,shutil,json
from radon.complexity import cc_visit
def call(*args):
 return subprocess.run([sys.executable,'-m',*args],cwd=td,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=45).stdout
out=[]
for file in sorted(Path('answers').glob('*/bowling.py')):
 with tempfile.TemporaryDirectory() as td:
  ident=file.parent.name
  shutil.copyfile(file,Path(td)/'bowling.py')
  shutil.copyfile('bowling_test.py',Path(td)/'bowling_test.py')
  exact=call('pytest','-q','--tb=short')
  alias='class Game:' in file.read_text()
  if alias:
   with open(Path(td)/'bowling.py','a') as f:f.write('\nBowlingGame = Game\n')
  test=call('pytest','-q','--tb=short') if alias else exact
  shutil.copyfile(file,Path(td)/'bowling.py')
  lint=call('pylint','--persistent=no','bowling.py')
  Path('logs').mkdir(exist_ok=True)
  Path('logs',ident+'.txt').write_text(exact+('\nAlias test\n'+test if alias else '')+'\n'+lint,encoding='utf8')
  passed=int((re.findall(r'(\d+) passed',test) or [0])[0])
  cc=max(x.complexity for x in cc_visit(file.read_text(encoding='utf8')))
  score=re.search(r'rated at ([-.\d]+)/10',lint)[1]
  out.append([ident,'alias' if alias else 'ok',passed,round(100*passed/31,2),cc,score])
  print(out[-1],flush=True)
Path('metrics.json').write_text(json.dumps(out,indent=2))
