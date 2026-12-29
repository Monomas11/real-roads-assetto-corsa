# serverpack.py [start] : everything to run a server of the finished track -> out/server/pack (copy its contents into assettocorsa/server), with teleports, 24 places and cars every player has
import os,glob,shutil,sys,json
M='out/track/'; ROAD=json.load(open('road.json',encoding='utf-8')); NAME=ROAD['track']; S_=[x['id'] for x in ROAD['starts']]; LAY=sys.argv[1] if len(sys.argv)>1 else S_[0]; T='out/server/pack/'; C=T+NAME+'/'; ac=json.load(open('local.json'))['ac']
CARS=['abarth500','alfa_romeo_giulietta_qv','bmw_m3_e30','bmw_m3_e92','bmw_1m','lotus_elise_sc','lotus_exige_s','ferrari_458']      # all from the basic game
shutil.rmtree(T,ignore_errors=True); os.makedirs(C)
F=sorted(glob.glob(M+'models_*.ini')+glob.glob(M+'*/data/surfaces.ini')); assert len(F)==2*len(S_),F
for f in F: g=T+'content/tracks/'+NAME+'/'+os.path.relpath(f,M); os.makedirs(os.path.dirname(g),exist_ok=True); shutil.copyfile(f,g)
w=lambda p,s:open(p,'w',encoding='utf-8',newline='').write(s.replace('\n','\r\n'))
w(C+'server_cfg.ini','''[SERVER]
NAME=%s
CARS=%s
TRACK=%s
CONFIG_TRACK=%s
SUN_ANGLE=16
PASSWORD=
ADMIN_PASSWORD=change_me_please
UDP_PORT=9600
TCP_PORT=9600
HTTP_PORT=8081
MAX_CLIENTS=24
REGISTER_TO_LOBBY=0
PICKUP_MODE_ENABLED=1
LOOP_MODE=1
SLEEP_TIME=1
CLIENT_SEND_INTERVAL_HZ=18
NUM_THREADS=2
ABS_ALLOWED=1
TC_ALLOWED=1
STABILITY_ALLOWED=1
AUTOCLUTCH_ALLOWED=1
TYRE_BLANKETS_ALLOWED=1
ALLOWED_TYRES_OUT=-1
DAMAGE_MULTIPLIER=0
FUEL_RATE=100
TYRE_WEAR_RATE=0
LEGAL_TYRES=
WELCOME_MESSAGE=%s/welcome.txt

[PRACTICE]
NAME=Free drive
TIME=1440
IS_OPEN=1

[WEATHER_0]
GRAPHICS=3_clear
BASE_TEMPERATURE_AMBIENT=20
BASE_TEMPERATURE_ROAD=6
VARIATION_AMBIENT=0
VARIATION_ROAD=0
'''%(ROAD['title'],';'.join(CARS),NAME,LAY,NAME))
e=[]
for i in range(24):
    c=CARS[i%len(CARS)]; k=sorted(os.path.basename(x) for x in glob.glob(ac+'/content/cars/%s/skins/*'%c) if os.path.isdir(x)); e.append('[CAR_%d]\nMODEL=%s\nSKIN=%s/ACA3\nSPECTATOR_MODE=0\nDRIVERNAME=\nTEAM=\nGUID=\nBALLAST=0\nRESTRICTOR=0\n'%(i,c,k[(i//len(CARS))%len(k)]))
w(C+'entry_list.ini','\n'.join(e)); shutil.copyfile('out/server/welcome.txt',C+'welcome.txt'); shutil.copyfile('out/server/csp_extra_options.ini',C+'csp_extra_options.ini')
w(T+'start_%s.bat'%NAME,'@echo off\ncd /d "%~dp0"\nif not exist acServer.exe (echo Copy this pack into assettocorsa\\server first. & pause & exit /b)\npowershell -NoProfile -Command "$f=\'#N#/server_cfg.ini\'; $t=[IO.File]::ReadAllText($f); if($t.Contains(\'change_me_please\')){ $p=[guid]::NewGuid().ToString(\'N\').Substring(0,16); [IO.File]::WriteAllText($f,$t.Replace(\'change_me_please\',$p)); \'New admin password written into #N#/server_cfg.ini\' }"\n"%~dp0acServer.exe" -c #N#/server_cfg.ini -e #N#/entry_list.ini\npause\n'.replace('#N#',NAME))
w(C+'README.txt','''#T#, server for up to 24 players

1. Copy everything of this pack into  assettocorsa\\server  (acServer.exe is there).
2. The first start writes a random ADMIN_PASSWORD into  #N#\\server_cfg.ini . Set PASSWORD there if only friends shall join.
3. Players from outside: open the ports 9600 (TCP and UDP) and 8081 (TCP) in the router and send them to this computer. Allow acServer in the Windows firewall.
4. Start  start_#N#.bat .
5. Players join in Content Manager: Drive > Online > Direct/LAN, address = internet address of this computer, port 8081.
   For the public list set REGISTER_TO_LOBBY=1.

Every player needs the track folder  #N#  in content\\tracks, the same version, and Custom Shaders Patch 0.2.11 or newer.
Teleport: chat window, light bulb button; a place every 1.5 km. Both driving directions are allowed.
Other start: CONFIG_TRACK = #S#.
Other cars: change CARS in server_cfg.ini and MODEL/SKIN in entry_list.ini. Keep /ACA3 after the skin name, it allows teleporting.
For AssettoServer use csp_extra_options.ini instead of welcome.txt.
'''.replace('#N#',NAME).replace('#T#',ROAD['title']).replace('#S#',' or '.join(S_)))
print('server pack',sum(len(f) for _,_,f in os.walk(T)),'files, start',LAY)
