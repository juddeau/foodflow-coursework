#!/usr/bin/env python3
"""Generate PlantUML SVG, normalize UML arrowheads, optionally export PNG.

Example: python3 render.py --jar /path/plantuml.jar
With librsvg: add --png-command 'rsvg-convert -o {output} {input}'
"""
from pathlib import Path
import argparse, os, re, math, shlex, subprocess
import xml.etree.ElementTree as ET
S='http://www.w3.org/2000/svg'
ET.register_namespace('',S)
ET.register_namespace('xlink','http://www.w3.org/1999/xlink')
def normalize(path):
 if path.stem.startswith('seq_'):return 0
 tree=ET.parse(path);n=0
 for e in tree.findall('.//{'+S+'}polygon'):
  if e.get('fill','').lower() not in ['#181818','#000000','black']:continue
  nums=re.findall(r'-?\d+(?:\.\d+)?',e.get('points',''));pts=[','.join(nums[i:i+2]) for i in range(0,len(nums),2)]
  if len(pts)==5 and pts[0]==pts[-1]:pts=[pts[1],pts[0],pts[3]]
  elif len(pts)==4:pts=pts[:3]
  elif len(pts)==3:
   xy=[tuple(map(float,p.split(','))) for p in pts];i,j=min([(0,1),(0,2),(1,2)],key=lambda ij:math.dist(xy[ij[0]],xy[ij[1]]));pts=[pts[i],pts[3-i-j],pts[j]]
  else:continue
  e.tag='{'+S+'}polyline';e.set('points',' '.join(pts));e.set('fill','none');e.set('stroke-linejoin','round');n+=1
 tree.write(path,encoding='UTF-8',xml_declaration=True)
 return n
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--jar',default=os.getenv('PLANTUML_JAR'));ap.add_argument('--png-command');args=ap.parse_args()
 if not args.jar:ap.error('Specify --jar or PLANTUML_JAR')
 root=Path(__file__).resolve().parent;files=sorted(root.glob('*.puml'))
 subprocess.run(['java','-Djava.awt.headless=true','-jar',str(Path(args.jar).resolve()),'-checkonly',*[str(p) for p in files]],check=True)
 subprocess.run(['java','-Djava.awt.headless=true','-jar',str(Path(args.jar).resolve()),'-tsvg',*[str(p) for p in files]],check=True)
 for p in files:
  svg=p.with_suffix('.svg');n=normalize(svg)
  if args.png_command:subprocess.run([s.format(input=str(svg),output=str(p.with_suffix('.png'))) for s in shlex.split(args.png_command)],check=True)
  print(p.name+': SVG, '+str(n)+' open arrowheads'+(', PNG' if args.png_command else ''))
