from kit import *
m=rig(Model('t')); sk=Mat('#c89a74'); sh=Mat('#4a6a9a',kind='cloth'); pt=Mat('#3a3d4a',kind='cloth')
m.box('head',-4,24,-4,8,8,8,sk);m.box('body',-4,12,-2,8,12,4,sh);m.box('rarm',4,12,-2,4,12,4,sh);m.box('larm',-8,12,-2,4,12,4,sh);m.box('rleg',0,0,-2,4,12,4,pt);m.box('lleg',-4,0,-2,4,12,4,pt)
m.box('rarm',5,8,-3,2,2,2,Mat('#ff4040',glow=1))
m.box('head',-4,26,-4.3,3,2,1,Mat('#40ff80',glow=1))
m.pose(rarm=(-40,0,0),head=(0,20,0))
s=Scene(700,420); s.add(m,200,370,9); s.add(m,500,370,9,yaw=150); s.text('front: red=right hand',200,400,14); s.save('t.png')
