import xml.etree.ElementTree as ET
import pathlib
base=pathlib.Path('q0347-reader-marks')
ns={'s':'http://www.w3.org/2000/svg'}
for key,sample,cut in [('funded-entry','debit [1,0] available [5,2]',False),('refused-read','debit [1,0] available [4,1]',True),('funded-absent','debit [0,0] available [0,0]',False)]:
 root=ET.parse(base/(key+'.svg')).getroot()
 C=1 if cut else 2
 last=[4,1] if cut else [0,0]
 text=[
 (20,28,'synthetic | declared E3 | linked-exact | 3 private lines'),
 (20,55,f'Start {key} • initial W/C [6, {C}] • final settled W/C {last}'),
 (20,82,'END stop: {"axis":"construction"}' if cut else 'END result: "⟨2⟩"'),
 (20,105,'Selected sample (not necessarily final): '+sample),
 (20,160,'W 0–6'),(150,242,'0'),(1100,242,'3'),
 (20,260,f'C 0–{C}'),(150,342,'0'),(1100,342,'3'),
 (20,365,'Step = settled balance after each private record line.'),
 (20,400,f'L1–1 W/C [5, {C}] entry d.entry #1 {{}}'),
 (35,416,'entry activation 1'),
 (20,434,f'L2–2 W/C [4, {C}] local d.read #1 {{}}'),
 (20,468,f"L3–3 W/C {last} tuple d.pair #1 "+("{'stop': 1}" if cut else "{'value': 1}")),
 (35,484,'stop construction; requested [4,2]; deficits [0,1]' if cut else 'value 1 formed'),
 (20,524,'No value death, live memory, call depth or unrecorded event inferred.')]
 actual=[(int(t.attrib['x']),int(t.attrib['y']),t.text) for t in root.findall('.//s:text',ns)]
 assert actual==text,(key,actual,text)
 x=['150.00','483.33','816.67','1150.00']
 w=['145.00','158.33','171.67','171.67' if cut else '225.00']
 c=['245.00','245.00','245.00','245.00' if cut else '325.00']
 paths=[]
 for y,color in [(w,'#134fa0'),(c,'#ad4300')]:
  for i in range(3):
   paths += [(f'M{x[i]},{y[i]} L{x[i+1]},{y[i]}',color),(f'M{x[i+1]},{y[i]} L{x[i+1]},{y[i+1]}',color)]
 actual=[(t.attrib['d'],t.attrib['stroke']) for t in root.findall('.//s:path',ns)]
 assert actual==paths,(key,actual,paths)
 titles=[t.text for t in root.findall('.//s:title',ns)]
 assert titles==[text[12][2],text[15][2]],titles
 assert len(root.findall('.//s:circle',ns))==0
 print(key,'PASS',len(text),'exact text positions/content',len(paths),'exact path/color',len(titles),'title fields per frozen expected')
