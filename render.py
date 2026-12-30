import os
root=os.path.dirname(os.path.abspath(__file__))
exec(open(root+'/model.py').read())
s.frame_set(1)
rig.animation_data_clear()
mouth.data.shape_keys.animation_data_clear()
for k in mouth.data.shape_keys.key_blocks[1:]:k.value=0
s.render.resolution_x=s.render.resolution_y=256
s.render.film_transparent=True
s.render.use_persistent_data=True
s.cycles.samples=7
s.cycles.max_bounces=2
b.data.objects['Plane'].hide_render=True
def shot(name):
 s.render.filepath=root+'/frames/'+name+'.png'
 b.ops.render.render(write_still=True)
def rotate(name,q):
 a=rig.pose.bones[name];R=a.bone.matrix_local.to_quaternion()
 a.rotation_mode='QUATERNION';a.rotation_quaternion=R.inverted()@q@R
def angle(axis,v):return Quaternion(axis,radians(v))
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
heads=[];bodies=[]
for o in s.objects:
 if o.type=='MESH' and o.parent==rig:
  (heads if o.name.startswith(('Crown','Eye','Gaze','Lid','Beak')) else bodies).append(o)
for a in rig.pose.bones:a.matrix_basis.identity()
for d,k in sides:
 rotate('Lid'+k,Vector((0,-1,0)).rotation_difference(angle(Z,d*33)@Vector((0,sin(radians(63)),cos(radians(63))))))
 rotate('Wing'+k,angle(Y,d*13));rotate('Tip'+k,angle(Y,d*13))
import sys
update="--update" in sys.argv
for o in bodies:o.hide_render=True
for i in range(0 if update else 5):
 for j in range(7):
  yaw=i*13;pitch=(j-3)*10
  q=angle(Z,yaw)@angle(X,pitch)
  rotate('Head',q)
  pivot=Vector((0,0,.38))
  rig.pose.bones['Head'].location=rig.pose.bones['Head'].bone.matrix_local.to_quaternion().inverted()@(pivot-q@pivot)
  for d,k in sides:rotate('Gaze'+k,angle(Z,d*17+i*4)@angle(X,(j-3)*5))
  shot('face%d%d'%(i,j))
for o in heads:o.hide_render=True
for o in bodies:o.hide_render=False
if not update:shot('resting')
for i in range(0 if update else 8):
 t=sin(i*pi/4)
 rig.rotation_euler.z=radians(74)
 rotate('Body',angle(X,6)@angle(Y,4*t))
 for d,k in sides:
  rotate('Leg'+k,angle(X,-6-d*t*33))
  rotate('Foot'+k,angle(X,d*t*23))
  a=rig.pose.bones['Leg'+k]
  a.location=a.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,max(0,d*cos(i*pi/4))*.18))
  rotate('Wing'+k,angle(X,d*t*26)@angle(Y,d*18))
 rig.location.z=.035*abs(t)
 shot('walk%d'%i)
rig.location.z=rig.rotation_euler.z=0
for a in rig.pose.bones:a.matrix_basis.identity()
for o in bodies:o.hide_render=o.name.startswith('Paddle')
snow=mat('Porcelain',(.95,.96,1));blue=mat('Sky blue',(.018,.24,.88));green=mat('Jade',(.01,.69,.15));metal=mat('Aluminium',(.48,.54,.65));graphite=mat('Keys',(.04,.05,.08));wood=mat('Wood',(.95,.56,.25))
def box(p,size,m,bevel=.04,tilt=0):
 b.ops.mesh.primitive_cube_add(size=1,location=p)
 o=b.context.object;o.dimensions=size;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.rotation_euler.x=tilt;o.data.materials.append(m)
 a=o.modifiers.new('Edge','BEVEL');a.width=bevel;a.segments=4
 return o
def rod(p,q,r,m,end=None):
 v=Vector(q)-Vector(p)
 b.ops.mesh.primitive_cone_add(vertices=40,radius1=r,radius2=r if end is None else end,depth=v.length,location=Vector(p)+v*.5)
 o=b.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
 if end==None:
  a=o.modifiers.new('Edge','BEVEL');a.width=min(.034,r*.24);a.segments=3
def oval(p,size,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,location=p)
 o=b.context.object;o.scale=size;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def arm(d,elbow,hand):
 a=Vector((d*.49,0,2.71));c=Vector(elbow);e=Vector(hand)
 pts=[a,a.lerp(c,.55),a.lerp(c,.88),c,c.lerp(e,.17),c.lerp(e,.69),e]
 curve=b.data.curves.new('Arm','CURVE');curve.dimensions='3D';curve.bevel_depth=.19;curve.bevel_resolution=5;curve.use_fill_caps=True
 line=curve.splines.new('BEZIER');line.bezier_points.add(len(pts)-1)
 for p,v,r in zip(line.bezier_points,pts,[1.18,1.08,.92,.9,.88,.85,.73]):
  p.co=v;p.radius=r;p.handle_left_type=p.handle_right_type='AUTO'
 ob=b.data.objects.new('Arm',curve);s.collection.objects.link(ob);curve.materials.append(black)
 oval(e,(.174,.175,.16),black)
def clean(old):
 for o in set(s.objects)-old:b.data.objects.remove(o,do_unlink=True)
base=set(s.objects)
s.cycles.samples=22
for name in (['work'] if update else ['study','work','fit']):
 if name!='fit':
  box((0,-1.27,1.58),(4.05,1.45,.25),snow,.105)
  for d,k in sides:box((1.62*d,-1.26,.75),(.29,.78,1.5),snow,.09)
 if name=='study':
  box((0,-1.37,1.79),(2.19,1.09,.14),blue,.055,.19)
  for d,k in sides:
   box((.51*d,-1.37,1.87),(.97,.94,.045),mat('Paper'+k,(.36,.72,1)),.019,.19)
   for j in range(4):box((.51*d,-1.65+j*.17,1.85+j*.033),(.74,.018,.012),blue,.005)
  arm(1,(1.24,-.42,2.06),(.93,-1.29,1.99))
 if name=='work':
  box((0,-1.32,1.76),(2.24,1.26,.11),metal)
  for i in range(10):
   for j in range(3):box((-.9+.2*i,-.98-.17*j,1.83),(.175,.145,.052),graphite,.015)
  # Rounded aluminium desktop with a separate keyboard and embossed mascot.
  lid=set(s.objects)
  shell=mat('Midnight blue',(.068,.135,.26))
  box((0,0,1.78),(.91,.66,.095),metal)
  box((0,0,2.21),(.35,.15,.9),metal)
  box((0,0,3.12),(2.22,.163,1.56),shell,.08)
  box((0,-.084,2.46),(2.1,.018,.17),metal,.008)
  oval((0,-.099,3.19),(.325,.05,.32),metal)
  for sign in [-1,1]:
   oval((sign*.144,-.147,3.25),(.075,.02,.084),ink)
   oval((sign*.144,-.165,3.26),(.028,.009,.032),snow)
  oval((0,-.16,3.105),(.122,.018,.068),graphite)
  for part in set(s.objects)-lid:
   part.location=Vector((1.56,-1.35,0))+angle(Z,43)@part.location
   part.rotation_euler.rotate(angle(Z,43))
 for i in range(8):
  old=set(s.objects);u=i*pi/4
  if name=='study':
   tip=Vector((-.51+.22*sin(u),-1.5+.1*sin(2*u),1.876+.019*sin(2*u)))
   v=Vector((-.48+.08*cos(u),-.14,1.13))
   rod(tip,tip+.13*v,.007,wood,.062);rod(tip+.13*v,tip+v,.064,green)
   rod(tip+.93*v,tip+v,.066,gold)
   arm(-1,(-1.28,-.48,2.03),tip+.4*v)
  if name=='work':
   for d,k in sides:arm(d,(d*1.17,-.48,2.22+d*.08*sin(u)),(d*.76,-1.13+.12*cos(u),2.1+d*.14*sin(u)))
  if name=='fit':
   h=3.06+1.11*(1-cos(i*pi/7))*.5
   rod((-2.32,0,h),(2.32,0,h),.082,metal)
   for d,k in sides:
    arm(d,(d*(1.52-.67*i/7),-.05,h-1.01),(d*1.07,0,h))
    for x,r in [(1.84,.52),(2.09,.44)]:rod((d*(x-.11),0,h),(d*(x+.11),0,h),r,red)
  shot(name+str(i));clean(old)
 clean(base)
for o in heads+bodies:o.hide_render=False
def reset():
 rig.location=(0,0,0);rig.scale=(1,1,1);rig.rotation_euler=(0,0,0)
 for a in rig.pose.bones:a.matrix_basis.identity()
 for d,k in sides:
  rotate('Lid'+k,Vector((0,-1,0)).rotation_difference(angle(Z,d*33)@Vector((0,.89,.45))))
  rotate('Gaze'+k,angle(Z,d*20))
  rotate('Wing'+k,angle(Y,d*18))
  rotate('Tip'+k,angle(Y,d*17))
 for k in mouth.data.shape_keys.key_blocks[1:]:k.value=0
s.cycles.samples=13
reset()
for horn in range(2):
 for i in range(8):
  t=sin(i*pi/4)
  rig.scale=(.92,)*3
  rig.location=(-.47,0,.06+.18*t*t)
  rig.rotation_euler.z=radians(70)
  rotate('Body',angle(X,21)@angle(Y,t*5))
  rotate('Head',angle(X,-16-10*horn))
  mouth.data.shape_keys.key_blocks['Trumpet'].value=horn
  for d,k in sides:
   rotate('Leg'+k,angle(X,-21-d*t*53))
   rotate('Foot'+k,angle(X,d*t*32))
   a=rig.pose.bones['Leg'+k]
   a.location=a.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,max(0,d*cos(i*pi/4))*.32))
   rotate('Wing'+k,angle(X,25+d*t*33)@angle(Y,d*15))
  shot(('honk' if horn else 'dash')+str(i))
# Crescent eyes, curved smile
reset()
eyes=[o for o in heads if o.name.startswith(('Lid','Gaze','Eye'))]
for o in eyes:o.hide_render=True
def line(points,r,m):
 curve=b.data.curves.new('Arc','CURVE');curve.dimensions='3D';curve.bevel_depth=r;curve.bevel_resolution=4
 l=curve.splines.new('POLY');l.points.add(len(points)-1)
 for v,p in zip(l.points,points):v.co=(*p,1)
 ob=b.data.objects.new('Arc',curve);s.collection.objects.link(ob);curve.materials.append(m)
 return ob
for d,k in sides:
 pts=[]
 for j in range(-8,9):
  x=d*.314+j*.014;z=3.545-.086*(j/8)**2
  pts.append((x,-.046-.93*sqrt(.622**2-x*x),z))
 line(pts,.031,white)
for block in mouth.data.shape_keys.key_blocks:
 for v in block.data:v.co.z+=.11*(v.co.x/.28)**2-.035
mouth.data.shape_keys.key_blocks['MouthOpen'].value=.32
for i in range(1,6):
 for d,k in sides:
  rotate('Wing'+k,angle(Y,d*(15-i*11)))
  rotate('Tip'+k,angle(Y,d*(15-i*3)))
 shot('wave'+str(i))
clean(base)
for block in mouth.data.shape_keys.key_blocks:
 for v in block.data:v.co.z-=.11*(v.co.x/.28)**2-.035
reset()
for o in eyes:o.hide_render=False
def asleep():
 for d,k in sides:rotate('Lid'+k,Quaternion())
def sitting():
 for d,k in sides:
  rotate('Leg'+k,angle(X,-69))
  rotate('Foot'+k,angle(X,32))
  rotate('Wing'+k,angle(Y,d*29))
  rotate('Tip'+k,angle(Y,d*18))
sitting();asleep()
rig.scale=(1,.99,.78);rig.location.z=-.19
rotate('Body',angle(X,12));rotate('Head',angle(X,25)@angle(Y,11))
shot('doze')
reset()
# A gingham mattress, wooden rails, lavender pillow and turned-back duvet.
oak=mat('Oak',(.53,.215,.074));pillow=mat('Lilac',(.59,.41,.84))
rose=mat('Rose',(.76,.205,.23));pink=mat('Pink',(1,.57,.53));quilt=mat('Vanilla',(1,.88,.65))
box((0,.3,.49),(4.62,2.15,.39),oak,.12)
for d,k in sides:
 for y in [-.71,1.29]:box((d*2.19,y,.85 if d==1 else 1.27),(.26,.26,1.68 if d==1 else 2.54),oak,.117)
box((-2.2,.31,1.49),(.23,2.18,1.85),oak,.1)
box((2.19,.31,.99),(.21,2.1,.8),oak,.09)
box((0,.26,.92),(4.23,2.13,.53),rose,.19)
for j in range(3):
 for i in range(19):box(((i-9)*.217,-.81,.736+.163*j),(.215,.024,.162),[rose,pink,pink,snow][(i%2)*2+j%2],.007)
box((-1.59,.29,1.67),(1.12,1.92,1.43),pillow,.43).rotation_euler.y=-.4
for o in bodies:
 if o.name.startswith('Paddle'):o.hide_render=True
bed=set(s.objects)
for i in range(17):
 reset()
 jump=min(1,i/6);lay=max(0,(i-12)/4);yawn=max(0,1-abs(i-10)/3)
 if i>=8:asleep()
 rig.scale=(.71,)*3
 rig.rotation_euler.z=radians(28)
 rig.rotation_euler.y=radians(-7*jump-51*lay)
 rig.location=(-1.63+1.15*jump+1.02*lay, -1.44+1.63*jump, .22+.68*jump+1.34*sin(pi*jump)+.48*lay)
 rotate('Head',angle(X,-31*yawn+7*lay))
 mouth.data.shape_keys.key_blocks['MouthOpen'].value=min(1,1.6*yawn)
 arm(1,(1.12,-.64,2.25),(.45-.47*yawn,-.97,2.42+.91*yawn))
 arm(-1,(-1.1,-.54+.31*lay,2.13),(-.35,-.96+.57*lay,2.0))
 for ob in set(s.objects)-bed:ob.parent=rig
 edge=1.41-1.65*jump-.58*lay
 box(((edge+2.14)/2,.04,1.57),(2.14-edge,2.43,1.13),quilt,.38)
 box((edge+.13,.03,1.63),(.41,2.45,1.16),snow,.195)
 shot('bed%02d'%i);clean(bed)
