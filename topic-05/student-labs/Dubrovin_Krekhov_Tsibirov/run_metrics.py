from pathlib import Path
import csv, hashlib, importlib.metadata as md, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parent
suite=root/'test_bowling.py'
rows=[]
failures=[]
for folder in sorted(root.glob('?_P?')):
    env=dict(os.environ)
    env['PYTHONPATH']=str(folder)+os.pathsep+env.get('PYTHONPATH','')
    env['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
    env['PYTHONDONTWRITEBYTECODE']='1'
    def run(module,*args):
        return subprocess.run([sys.executable,'-X','utf8','-m',module,*args],cwd=folder,
                              env=env,capture_output=True,encoding='utf-8',errors='replace',timeout=40)
    test=run('pytest','-q','-p','no:cacheprovider',str(suite),'--junitxml=tests.xml')
    (folder/'pytest.txt').write_text(test.stdout+test.stderr,encoding='utf-8')
    results=list(ET.parse(folder/'tests.xml').iter('testcase'))
    assert results and test.returncode in (0,1)
    bad=[t for t in results if t.find('failure') is not None or t.find('error') is not None]
    for case in bad:
        element=case.find('failure')
        if element is None:element=case.find('error')
        failures.append((folder.name,case.attrib['name'],element.attrib.get('message','')))
    cc=run('radon','cc','-j','bowling.py')
    (folder/'radon.json').write_text(cc.stdout,encoding='utf-8')
    blocks=json.loads(cc.stdout)['bowling.py']
    max_cc=max(item['complexity'] for item in blocks)
    lint=run('pylint','--persistent=no','bowling.py')
    log=lint.stdout+lint.stderr
    (folder/'pylint.txt').write_text(log,encoding='utf-8')
    score=re.search(r'rated at (-?\d+(?:\.\d+)?)/10',log)
    assert score, log
    rows.append((folder.name,len(results)-len(bad),len(results),max_cc,score[1]))
for name,cols,data in [('metrics.csv',['variant','passed','total','cc_max','pylint'],rows),('failures.csv',['variant','test','failure'],failures)]:
    with (root/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(data)
versions=[sys.version.split()[0]]+[f'{p} {md.version(p)}' for p in ['pytest','radon','pylint']]
(root/'environment.txt').write_text('\n'.join(versions)+f'\nSHA-256 test_bowling.py: {hashlib.sha256(suite.read_bytes()).hexdigest()}\n',encoding='utf-8')
print(*rows,sep='\n')

