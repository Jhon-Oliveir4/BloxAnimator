import moderngl as gl, numpy as np, os,sys,subprocess as sp, math
from math import sin,cos,pi
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import json
estilo=json.loads((Path(__file__).resolve().parents[1]/"estilo.json").read_bytes())
tx=estilo["texto"]
paleta=estilo["identidade"]["paleta"]
fmt=estilo["formato"]
W=fmt["largura"] if len(sys.argv)==1 else 360
H=W*16//9
ctx=gl.create_standalone_context()
ctx.enable(gl.DEPTH_TEST)
v='''#version 330
in vec3 a,b; in vec4 i,j,k; in vec3 size,albedo; in float r;
uniform mat4 VP;
out vec3 P,N,C;
void main(){
 mat3 rot=mat3(i.xyz,j.xyz,k.xyz);
 N=rot*normalize(b);
 P=vec3(i.w,j.w,k.w)+rot*(a*(size*.5-r))+N*r;
 C=albedo;
 gl_Position=VP*vec4(P,1);
}'''
frag='''#version 330
in vec3 P,N,C; uniform mat4 light; uniform sampler2DShadow tex; uniform vec3 eye;
out vec4 outcol;
void main(){
 vec3 n=normalize(N), l=normalize(vec3(-5,9,4)),e=normalize(eye-P);
 vec3 s=(light*vec4(P+n*.014,1)).xyz*.5+.5;
 float shade=0.;
 for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)shade+=texture(tex,s+vec3(vec2(x,y)*.00083,-.00045))/9.;
 float diff=max(dot(n,l),0.);
 vec3 col=pow(C,vec3(2.2))*(vec3(.52,.49,.56)+n.y*.16+vec3(.93,.83,.64)*diff*shade);
 col+=vec3(1,.76,.39)*(.58*pow(max(0.,dot(n,normalize(vec3(4,3,-4)))),3.)*pow(1.-max(dot(n,e),0.),2.));
 col+=.06*pow(max(dot(normalize(l+e),n),0.),30.)*shade;
 if(P.y<.1)col*=1.-.46*exp(-dot(P.xz-vec2(0,1.25),P.xz-vec2(0,1.25))*1.65); col*=.77+.23*smoothstep(0.,.36,P.y);
 vec2 xy=gl_FragCoord.xy/vec2(WIDTH,HEIGHT)-.5;
 col*=1.06-.54*dot(xy,xy);
 outcol=vec4(pow(max(col,vec3(0)),vec3(.4545)),1);
}'''.replace('WIDTH',str(W)+'.').replace('HEIGHT',str(H)+'.')
main=ctx.program(vertex_shader=v,fragment_shader=frag)
depth=ctx.program(vertex_shader=v,fragment_shader='#version 330\n void main(){}')
def mesh():
 for d in range(3):
  for sign in (-1,1):
   g=[-1,-.5,0,-0.,.5,1]
   for u in range(5):
    for w in range(5):
     for h,m in [(0,0),(1,0),(1,1),(1,1),(0,1),(0,0)]:
      x,y=u+h,w+m
      yield np.roll([sign,1 if x>=3 else -1,1 if y>=3 else -1],d).tolist()+np.roll([sign,g[x],g[y]],d).tolist()
buf=ctx.buffer(np.array(list(mesh()),'f').tobytes())
inst=ctx.buffer(reserve=1024*76)
def vao(p):
 return ctx.vertex_array(p,[(buf,'3f 3f','a','b'),(inst,'4f 4f 4f 3f 3f 1f /i','i','j','k','size','albedo','r')],skip_errors=True)
va,vb=vao(main),vao(depth)
sm=ctx.depth_texture((2048,2048));sm.repeat_x=sm.repeat_y=False
sf=ctx.framebuffer(depth_attachment=sm)
fb=ctx.simple_framebuffer((W,H),samples=4)
out=ctx.simple_framebuffer((W,H))
def norm(v):return v/np.linalg.norm(v)
def view(eye,target):
 z=norm(np.array(eye)-target);x=norm(np.cross([0,1,0],z));y=np.cross(z,x)
 a=np.eye(4);a[:3,:3]=[x,y,z];a[:3,3]=-a[:3,:3]@eye
 return a
light=np.diag([.145,.145,-.06,1])@view([5*-1,11,4],np.array([0,2,0]))
light[2,3]-=.67
def mat(m):return m.T.astype('f').tobytes()
main['light'].write(mat(light));depth['VP'].write(mat(light))
I=np.eye(4)
def pivot(p,x,y,z,rx=0,ry=0,rz=0):
 a,b,c,d,e,f=cos(rx),sin(rx),cos(ry),sin(ry),cos(rz),sin(rz)
 return p@np.array([[c*e,d*b*e-a*f,d*a*e+b*f,x],[c*f,d*b*f+a*e,d*a*f-b*e,y],[-d,c*b,c*a,z],[0,0,0,1]])
from functools import lru_cache
@lru_cache(None)
def rgb(c):return [v/255 for v in bytes.fromhex(c)]
def box(p,x,y,z,s,h,w,col,r=.045,rx=0,ry=0,rz=0):
 q=pivot(p,x,y,z,rx,ry,rz)
 objects.append([*q[:3,:3].T[0],q[0,3],*q[:3,:3].T[1],q[1,3],*q[:3,:3].T[2],q[2,3],s,h,w,*rgb(col),min(r,.499*min(s,h,w))])
def ease(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)))
 return u*u*(3-2*u)
def bump(t,a,w):return math.exp(-((t-a)/w)**2)
dark='24182a';hair='502431';cream=paleta['creme'];white='fffdf4';red=paleta['tomate'];gold=paleta['mostarda'];skin='ffbf82';blue='254666'
objects=[]
for i in range(-8,9):
 box(I,0,-.101,i*.72,20,.2,.719,['d18d5f','df9a6b','d99565'][i%3],.01)
box(I,0,6,-3.1,20,12,.2,paleta['parede'])
for i in range(-12,13):box(I,i*.67,1,-2.97,.645,2,.12,'347c89',.02)
for y in (.14,2.05,6.85):box(I,0,y,-2.86,20,.17,.24,cream)
base_count=len(objects)
for x in (-4.7,4.7):
 box(I,x,4,-2.9,2.9,3.7,.2,cream)
 box(I,x,4,-2.76,2.66,3.45,.1,'94eaff')
 for i in (-1,1):
  for k in range(3):box(I,x+i*(1.26+k*.15),4,-2.48,.26,4,.36,['ee7142','ff9852'][k%2],.12)
 box(I,x,4,-2.63,.1,3.6,.1,cream);box(I,x,4,-2.63,2.6,.1,.1,cream)
for x in (-1.5,1.5):
 box(I,x,4.55,-2.82,2.1,1.72,.17,'8c473c')
 box(I,x,4.55,-2.7,1.94,1.55,.12,cream)
 box(I,x,4.55,-2.62,1.68,1.29,.05,'ff9765')
 box(I,x+.36,4.75,-2.56,.52,.52,.08,'ffe880',.04)
 for j in range(2):box(I,x-.38+j*.55,4.32,-2.52+j*.06,.65,.65,.065,['24667b','48a892'][j],.02,rz=.785)
box(I,0,.02,1,6.6,.045,4.5,'206381')
box(I,0,.05,1,6.28,.025,4.2,'f5c285')
box(I,0,.065,1,6.14,.02,4,'388e99')
for i in range(-3,4):box(I,i*.79,.078,2.53,.39,.012,.39,'82c6bc',ry=.78)
for i in (-1,1):
 box(I,i*2,.29,-1,.29,.58,1.34,hair)
 box(I,i*2.46,1.11,-1,.46,1.35,1.97,'ac3851',.17)
 box(I,i*1.09,1.63,-1.78,2.16,1.62,.54,'e75c59',.18,rx=-.12)
 box(I,i*1.09,1,-.86,2.16,.47,1.57,'ff7966',.16)
 box(I,i*1.81,1.7,-.84,.8,.89,.45,['ffd652','ffb437'][0],.16,rz=-i*.24)
box(I,0,.66,-1,4.8,.55,1.9,'b63d52',.12)
for x in [-3.4,3.4]:
 box(I,x,.43,-1,.82,.86,.8,cream,.15)
 for j in range(-2,3):box(I,x+j*.17,1.24,-1+.18*sin(j*4),.29,1.6-abs(j)*.22,.23,['4bb977','22765b'][j%2],.12,rz=-j*.34)
room=objects[:]

objects=room[:base_count]
box(I,0,3,-2.44,4.19,6,.35,cream)
box(I,0,2.92,-2.22,3.77,5.8,.2,'963f39')
for xx in (-.85,.85):
 for yy in (1.52,4.25):
  box(I,xx,yy,-2.07,1.49,2.35,.14,'be6047',.065)
  box(I,xx,yy,-1.98,1.24,2.1,.08,'aa493c')
box(I,-1.52,2.5,-1.8,.32,.32,.39,gold,.15)
for j in (-1,1):
 box(I,2.65*j,.39,-1,.85,.8,.9,cream,.12)
 for i in range(-2,3):box(I,2.65*j+i*.17,1.36,-1,.33,1.7-abs(i)*.2,.29,'389869',.11,rz=-i*.35)
door=objects[:]

def person(t,mom=False):
 u=t-7 if mom else t
 talk=bump(u,1.32 if mom else .39,.15)
 shock=(bump(u,.39,.55) if mom else ease(3.47,3.65,u))
 sit=0 if mom else ease(3.69,4,u)
 jump=max(0,1-((u-.436)/.334)**2) if mom else 0
 hit=bump(u,.81 if mom else 4.03,.09)
 y=1.48-.21*sit+1.09*jump-.17*hit+.018*sin(t*5)-.16*bump(u,.085 if mom else 3.66,.08)
 base=pivot(I,0,y,.57-.93*sit,.08*sin(u*4)+.15*talk-.14*shock,.24*(1-sit),-.055*sin(4*u))
 top=red if mom else gold
 box(base,0,.65,0,1.47,1.48,.85,top,.13)
 box(base,0,1.27,.03,.65,.24,.92,cream,.1)
 for j in range(3):box(base,0,1-j*.29,.445,.1,.1,.07,cream,.04)
 for side in (-1,1):
  foot=pivot(I,.37*side,y,.57-.93*sit,-sit*1.41-jump*.45,0,side*.18*jump)
  box(foot,0,-.64,0,.68,1.32,.77,blue,.085)
  box(foot,0,-1.25,.02,.66,.3,.73,white,.06)
  box(foot,0,-1.34,.12,.71,.26,.98,red if mom else hair,.09)
  box(foot,0,-1.32,.4,.73,.28,.22,cream)
  point=(ease(-.05,.29,u)*(1-ease(.88,1.44,u)) if not mom else ease(.95,1.19,u)) if side==1 else 0
  lift=jump*2.13+shock*(.78+.22*sin(u*10))+.75*hit
  arm=pivot(base,side*.995,1.14,0,-.11-1.36*point-.41*shock,0,side*(.1+lift+.5*point))
  box(arm,0,-.23,0,.55,.72,.72,top,.11)
  box(arm,0,-.86,0,.5,.7,.61,skin,.095)
  box(arm,0,-1.19,0,.54,.43,.64,skin,.11)
  if point>.02:box(arm,.11,-1.32-point*.15,-.12,.24,.63*point,.23,skin,.085)
 head=pivot(base,0,2.06+.055*sin(u*7),.02,.24*(1-shock)-.18*shock+.09*sin(u*9),.26*(1-shock)+.15*sin(u*4),.11*sin(u*5)-.1*talk)
 box(head,0,0,0,1.61,1.46,1.31,skin,.27)
 box(head,0,.56,-.1,1.74,.55,1.46,hair,.19)
 for side in (-1,1):
  box(head,side*.78,.24,-.16,.22,.77,1.1,hair,.105)
  box(head,side*.81,-.095,0,.23,.37,.3,skin,.1)
  box(head,side*.52,-.24,.662,.3,.11,.044,'f3816a',.02)
 if mom:
  box(head,0,1,-.36,.86,.75,.85,hair,.32)
  box(head,0,.91,-.28,1.66,.084,.11,gold,rz=.35)
  box(head,-.93,.92-.33,-.28,.27,.11,.12,'ff6c86',rz=.35)
  box(head,-.27,.49,.59,1.01,.41,.32,hair,.14,rz=.27)
 else:
  for i in range(3):box(head,-.52+i*.42,.71,.38,.64,.38,.7,'63302d',.12,rz=-.23)
 blink=bump(u,1.27 if not mom else 1.86,.045)
 for s in [-1,1]:
  x=s*.33
  h=(.31+.24*shock)*(1-.92*blink)
  box(head,x,.005,.659,.32+.12*shock,h,.087,white,.04)
  box(head,x+.052*(1-shock),-.02,.708,.155,h*.81,.05,dark,.024)
  box(head,x+.05,.05,.741,.05,.05*(1-blink)+.001,.018,white)
  box(head,x,.217+.166*shock,.728,.42,.093,.082,hair,.04,rz=s*(.36-.51*shock))
  if not mom:box(head,.206*s,-.267,.775,.51,.162,.19,hair,.07,rz=-s*.19)
 box(head,0,-.46,.656,.33+.16*talk,.066+.22*talk+.17*shock,.08,dark,.039)
 if talk+shock>.4:box(head,0,-.51,.702,.18,.075,.026,'ff7884')
def dog(t):
 bark=sum(bump(t,a,.1) for a in [2.76,5.86,6.51])
 shrug=ease(9.68,9.99,t)*(1-ease(10.41,10.84,t))
 cool=ease(10.03,10.23,t)
 tilt=.33*(ease(1.99,2.32,t)-ease(2.6,2.8,t))+.12*sin(t*4)+.19*shrug
 p=pivot(I,0,.074,1.25,0,-.11+.14*sin(2*t),0)
 fur=paleta['caramelo'];choc='733226';tan='ffd699'
 box(p,0,.65,0,1.56,1.21,1.31,fur,.45)
 box(p,0,.61,.51,1.03,.98,.42,tan,.2)
 box(p,0,1.09,0,1.62,.32,1.4,red,.14)
 box(p,0,.83,.737,.44,.44,.12,red,.055,rz=.785)
 box(p,0,.88,.817,.24,.24,.1,gold,.05)
 for s in (-1,1):
  box(p,s*.57,.18,.16,.6,.37,1.14,fur,.16)
  paw=pivot(p,s*.71,.79,.24,0,0,s*(.14+1.91*shrug+.35*bark))
  box(paw,0,-.3,.16,.4,.74,.52,fur,.17)
  box(paw,0,-.6,.3,.47,.38,.56,tan,.17)
 tail=pivot(p,.52,.52,-.45,0,0,-.83+.42*sin(16*t))
 box(tail,0,.58,0,.32,1.14,.34,fur,.15)
 box(tail,0,1.12,0,.32,.35,.34,cream,.13)
 h=pivot(p,0,1.91+.113*bark+.038*sin(6*t),.02+.16*bark,-.085-.2*bark+.12*cool,-.15*(1-cool),tilt)
 box(h,0,0,0,2.02,1.6,1.61,fur,.35)
 for s in [-1,1]:
  ear=pivot(h,s*.885,.52,.07,0,0,s*(.3+.105*sin(8*t)+.74*bark+.38*shrug))
  box(ear,0,-.42,0,.49,1.2,.89,choc,.22)
  eyeh=.47*(1-.93*bump(t,2.16,.052))
  box(h,s*.435,.105,.789,.366,eyeh,.125,dark,.06)
  box(h,s*.435-.065,.17,.856,.118,eyeh*.27,.025,white)
  box(h,s*.435+.046,.04,.856,.054,.06,.022,white)
  box(h,s*.465,.477+.11*sin(6*t+s),.752,.32,.091,.13,choc,.043,rz=.24*s)
  if cool>.001:
   yy=.11+1.43*(1-cool)
   box(h,s*.454,yy,.95,.86,.50,.14,'1c1731',.069)
   box(h,s*.454-.1,yy,1.025,.1,.4,.02,'467797',rz=-.43)
   box(h,0,yy+.11,.951,1.89,.075,.11,dark)
 box(h,0,-.42-.14*bark,.814,.82,.27+.31*bark,.34,dark,.13)
 box(h,0,-.52-.25*bark,.965,.35,.15+.13*bark,.17,'ff6772',.075)
 for s in (-1,1):box(h,s*.23,-.249,.868,.64,.438,.46,tan,.17)
 box(h,0,-.094,1.099,.42,.256,.26,dark,.11)
 box(h,-.064,-.041,1.225,.13,.053,.022,'9b8584')

import cv2
@lru_cache(None)
def label(txt,color):
 f=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',tx['tamanho'])
 w=round(f.getlength(txt))+64
 im=Image.new('RGBA',(w,185))
 d=ImageDraw.Draw(im)
 for dy,fill in [(tx['sombra'],'#'+tx['borda']),(0,color)]:
  d.text((w//2,79+dy),txt,anchor='mm',font=f,fill=fill,stroke_width=tx['contorno'],stroke_fill='#'+tx['borda'])
 return np.array(im)
def frame(t):
 global objects
 objects=room[:]
 if t<1.8:
  person(t);eye=(2.05,2.95,7.05-.64*ease(0,.7,t));target=(.19,2.44,.43);height=6.15
 elif t<3.3:
  dog(t);eye=(-.54,1.36,6.08);target=(0,1.69,1.46);height=5.9-.71*ease(1.8,2.76,t)-.45*bump(t,2.78,.1)
 elif t<5.4:
  person(t);fall=ease(3.77,4.11,t);eye=(-.57,2.94,6.55);target=(0,3.2-.82*fall+.09*bump(t,4,.05),.2);height=4.65+1.86*fall-.34*ease(4.3,5.4,t)
 elif t<7 or t>=9.4:
  dog(t);eye=(.51,1.24,6.29);target=(0,1.66,1.4);height=(5.6-.43*ease(5.72,5.89,t)-.43*ease(6.33,6.5,t)) if t<7 else 5.64+.61*ease(9.41,10.01,t)-1.35*ease(10.14,10.32,t)
 else:
  objects=door[:];person(t,True);eye=(1.3,2.84,7.41);target=(.04,2.73+.55*bump(t,7.45,.22),.28);height=6.95-1.95*ease(7.81,8.23,t)
 dist=np.linalg.norm(np.array(eye)-target)
 f=2*dist/height
 proj=np.array([[f*H/W,0,0,0],[0,f,0,0],[0,0,-1.004,-.2004],[0,0,-1,0]])
 main['VP'].write(mat(proj@view(eye,np.array(target))));main['eye'].value=eye
 inst.write(np.array(objects,'f').tobytes())
 sf.use();sf.clear();vb.render(instances=len(objects))
 fb.use();fb.clear(.42,.67,.77);sm.use();va.render(instances=len(objects))
 ctx.copy_framebuffer(out,fb)
 pic=np.frombuffer(out.read(components=3,alignment=1),np.uint8).reshape(H,W,3)[::-1].copy()
 for start,end,txt,cy,c in [(0,1.46,'SENTA!',.735,'#'+tx['cor']),(2.68,3.21,'AU!',.732,'white'),(5.8,6.33,'AU!',.74,'white'),(6.45,6.94,'AU! AU!',.74,'#'+tx['cor']),(8.18,9.26,'SENTA!',.736,'#'+tx['cor']),(10.19,11.2,'NEM.',.74,'#'+tx['cor'])]:
  if start<=t<end:
   k=W/1080*(1+.19*bump(t-start,.085,.055)-.41*bump(t-start,0,.035))
   im=cv2.resize(label(txt,c),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
   h,w=im.shape[:2];x=(W-w)//2;y=int(cy*H)-h//2
   roi=pic[y:y+h,x:x+w];alpha=im[:,:,3:]/255.
   roi[:]=roi*(1-alpha)+im[:,:,:3]*alpha
 return pic
if __name__=='__main__' and W==360:
 Image.fromarray(np.vstack([np.hstack([frame(t) for t in row]) for row in [[.37,2.3,2.76,3.6],[4.36,7.45,8.35,10.35]]])).resize((1008,896)).save('prova.jpg',quality=95)
elif __name__=='__main__':
 proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','16','video.mp4'],stdin=sp.PIPE)
 for idx in range(672):
  proc.stdin.write(frame(idx/60).tobytes())
  if idx%120==0:print(idx,flush=True)
 proc.stdin.close();sys.exit(proc.wait())
