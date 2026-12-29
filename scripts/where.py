# where.py : folders that differ from computer to computer. Set them in local.json (see local.example.json), never in the scripts.
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
_f=ROOT+'/local.json'; _c=json.load(open(_f,encoding='utf-8')) if os.path.exists(_f) else {}
AC=_c.get('ac','C:/Program Files (x86)/Steam/steamapps/common/assettocorsa').rstrip('/')
DESK=os.path.expanduser('~/Desktop').replace('\\','/')
