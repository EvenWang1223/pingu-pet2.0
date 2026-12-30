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
for o in bodies:o.hide_render=True
for i in range(5):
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
shot('resting')
for i in range(8):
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
for name in ['study','work','fit']:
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
  # Laptop angled to leave both hands visible
  lid=set(s.objects)
  box((.43,-1.91,2.285),(2.02,.098,1.11),metal,.047,.22)
  for d,k in sides:oval((.43+.068*d,-1.972,2.22),(.115,.035,.139),snow)
  oval((.495,-1.998,2.42),(.041,.025,.076),snow).rotation_euler.y=.62
  oval((.61,-1.996,2.254),(.046,.023,.05),metal)
  for part in set(s.objects)-lid:
   pivot=Vector((1.39,-1.37,1.8))
   part.location=pivot+angle(Z,61)@(part.location-Vector((.43,-1.91,1.8)))
   part.rotation_euler.rotate(angle(Z,61))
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
