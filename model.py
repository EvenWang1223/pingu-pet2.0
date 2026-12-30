import bpy as b
from math import *
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
def mat(name,c):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
 t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs[0].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.68
 n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=95
 a=t.nodes.new('ShaderNodeBump');a.inputs['Strength'].default_value=.1;a.inputs['Distance'].default_value=.003
 t.links.new(n.outputs[0],a.inputs['Height']);t.links.new(a.outputs[0],p.inputs['Normal'])
 return m
black=mat('Charcoal',(.011,.011,.014));white=mat('Cream',(1,.86,.65));gold=mat('Honey',(1,.56,.008));red=mat('Cherry',(.78,.006,.018));orange=mat('Tangerine',(1,.146,.002));ink=mat('Ink',(.004,.003,.004))
b.ops.object.armature_add();rig=b.context.object;rig.name='Pingu-v4';rig.show_in_front=True;rig.data.display_type='STICK'
b.ops.object.mode_set(mode='EDIT');E=rig.data.edit_bones;E.remove(E[0])
def bone(name,h,t,parent=None):
 a=E.new(name);a.head=h;a.tail=t
 if parent:a.parent=E[parent]
 if name.startswith(('Wing','Tip')):a.align_roll(Vector((0,1,0)))
bone('Root',(0,0,0),(0,0,.35));bone('Body',(0,0,.55),(0,0,2.88),'Root');bone('Head',(0,0,2.88),(0,0,3.92),'Body')
sides=[(1,'.L'),(-1,'.R')]
for d,k in sides:
 for name in ['Gaze','Lid']:bone(name+k,(d*.324,-.49,3.477),(d*.324,-.69,3.477),'Head')
 bone('Wing'+k,(d*.52,0,2.76),(d*1.29,-.07,1.895),'Body');bone('Tip'+k,(d*1.29,-.07,1.895),(d*2.36,-.15,1.667),'Wing'+k)
 bone('Leg'+k,(d*.44,0,.78),(d*.464,0,.216),'Body');bone('Foot'+k,(d*.464,0,.216),(d*.74,-.87,.17),'Leg'+k)
b.ops.object.mode_set(mode='OBJECT')
def finish(o,m,w):
 o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 for v in o.data.vertices:
  for key,val in (w(v.co) if callable(w) else {w:1}).items():
   if val:(o.vertex_groups.get(key) or o.vertex_groups.new(name=key)).add([v.index],val,'REPLACE')
 o.parent=rig;o.modifiers.new('Pose','ARMATURE').object=rig
def loft(name,rows,m,w,belly=False):
 V=[];F=[];I=[]
 for j,(z,x,y,r,q,*args) in enumerate(rows):
  u=args[0] if args else 1
  angles=[-u+2*u*i/40 for i in range(40)]+[u]+[u+.177+(2*pi-2*u-.354)*i/66 for i in range(67)]
  N=len(angles)
  for i,a in enumerate(angles):
   X=x+r*sin(a)
   if belly and j<4:
    z0=[.289,.284,.344,.669][j]-[0,.086,.075,.015][j]*exp(-((abs(X)-.46)/.24)**2)
    V.append((X,y-q*cos(a),z0))
   elif name.startswith('Sole'):
    c=cos(a);v=-q*c;lat=r*sin(a)*(1+.39*c-.07*c*c)
    V.append((x+lat*.95-d*v*.31,y+v*.95+d*lat*.31,z))
   else:V.append((X,y-q*cos(a),z))
   if j:
    l=(j-1)*N+i;h=(j-1)*N+(i+1)%N;F.append((l,h,h+N,l+N));I.append((2 if j==10 and i<40 else 1 if i<40 else 2 if i in (40,N-1) else 0) if belly and j<=10 else 0)
 F.extend([tuple(reversed(range(N))),tuple(range(len(V)-N,len(V)))])
 mesh=b.data.meshes.new(name);mesh.from_pydata(V,[],F);mesh.update();o=b.data.objects.new(name,mesh);s.collection.objects.link(o);finish(o,m,w)
 if belly:
  mesh.materials.append(white);mesh.materials.append(gold)
  for f,i in zip(mesh.polygons,I):f.material_index=i
 a=o.modifiers.new('Smooth','SUBSURF');a.levels=2;a.render_levels=2
def egg(name,pos,scale,m,w,rot=0):
 b.ops.mesh.primitive_uv_sphere_add(segments=56,ring_count=36,location=pos);o=b.context.object;o.name=name;o.scale=scale;o.rotation_euler.z=rot;finish(o,m,w)
def coatweights(p):
 t=max(0,min(1,(1.04-p.z)/.94))*min(1,abs(p.x)/.56)
 return {'Body':1-t,'Leg.L' if p.x>0 else 'Leg.R':t}
loft('Coat',[(z,0,0,r,r*.87,u) for z,r,u in [(.39,.04,1),(.4,.54,1.34),(.49,.725,1.24),(.71,.89,1.06),(1.1,.98,.99),(1.6,.97,.97),(2.06,.86,.93),(2.42,.74,.85),(2.65,.63,.67),(2.76,.54,.4),(2.82,.51,.025),(2.99,.33,.02),(3,.02,.02)]],black,coatweights,True)
loft('Crown',[(z,0,-.04,r,r*.93) for z,r in [(2.84, 0.03), (2.86, 0.28), (2.91, 0.407), (2.9875, 0.471875), (3.0375, 0.53125), (3.0875, 0.58125), (3.1375, 0.60625), (3.1875, 0.628125), (3.2375, 0.640625), (3.2875, 0.65), (3.3375, 0.65), (3.3875, 0.65), (3.4375, 0.64375), (3.4875, 0.63125), (3.5375, 0.615625), (3.5875, 0.596875), (3.6375, 0.565625), (3.6875, 0.534375), (3.7375, 0.490625), (3.7875, 0.4375), (3.8375, 0.36875), (3.8875, 0.275), (3.9375, 0.09375), (3.944, 0.014)]],black,'Head')
def surface(name,V,N,m,w,reverse=False):
 F=[]
 for i in range(len(V)-N):
  j=i+1 if (i+1)%N else i+1-N
  f=(i,j,j+N,i+N);F.append(f[::-1] if reverse else f)
 mesh=b.data.meshes.new(name);mesh.from_pydata(V,[],F);mesh.update();o=b.data.objects.new(name,mesh);s.collection.objects.link(o);finish(o,m,w);return o
N=80
def lips(opened):
 rows=[(.16,.105,.49),(.236,.147,.583),(.279,.176,.665),(.285,.176,.701),(.268,.15,.764),(.231,.106,.808),(.202,.058,.834),(.191,.026,.838),(.187,.009,.83),(.17,.004,.81),(.13,.003,.77),(.001,.001,.72)]
 if opened:rows=[(.16,.105,.49),(.207,.14,.593),(.222,.178,.68),(.248,.219,.786),(.272,.251,.875),(.271,.26,.924),(.253,.249,.96),(.222,.217,.967),(.199,.191,.946),(.184,.167,.893),(.153,.116,.779),(.001,.001,.705)]
 return [(r*cos(t),-y+.024*cos(t)**2,3.254+h*sin(t)-(.017 if opened else .006)*sin(t)**2) for r,h,y in rows for t in [2*pi*i/N for i in range(N)]]
mouth=surface('Beak',lips(False),N,red,'Head')
mouth.data.materials.append(mat('Interior',(.084,.001,.005)))
for p in mouth.data.polygons:p.material_index=int(p.index>=8*N)
mouth.shape_key_add(name='Basis');key=mouth.shape_key_add(name='MouthOpen')
for point,v in zip(key.data,lips(True)):point.co=v
for f,val in [(1,0),(7,.85),(12,0),(20,0),(26,.53),(30,0),(65,0),(72,.82),(78,0),(96,0)]:
 key.value=val;key.keyframe_insert('value',frame=f)
for name,rows,timing in [
 ('Pout',[(.16,.105,.49),(.234,.153,.59),(.245,.18,.67),(.218,.158,.752),(.203,.147,.84),(.212,.16,.907),(.194,.15,.945),(.148,.108,.96),(.105,.065,.943),(.092,.053,.89),(.08,.043,.78),(.001,.001,.705)],[(1,0),(12,0),(16,1),(20,.88),(25,0),(30,0),(34,1),(40,0),(55,0),(61,1),(65,0),(80,0),(86,1),(92,0),(96,0)]),
 ('Trumpet',[(.16,.105,.49),(.247,.176,.604),(.233,.184,.724),(.193,.171,.868),(.174,.17,1.17),(.18,.177,1.443),(.216,.207,1.625),(.198,.192,1.663),(.154,.15,1.648),(.133,.125,1.49),(.113,.105,1.007),(.001,.001,.706)],[(1,0),(34,0),(40,1),(44,.8),(48,1),(52,.83),(55,1),(61,0),(96,0)])]:
 k4=mouth.shape_key_add(name=name)
 for i,p in enumerate(k4.data):
  r,h,y=rows[i//N];t=2*pi*(i%N)/N
  p.co=(r*cos(t),-y-.026*sin(t),3.254+h*sin(t)-max(0,y-.73)*(.155 if name=='Trumpet' else .07))
 for f,v in timing:k4.value=v;k4.keyframe_insert('value',frame=f)
for block in mouth.data.shape_keys.animation_data.action.fcurves:
 for pt in block.keyframe_points:pt.interpolation='LINEAR'
for d,k in sides:
 C=Vector((d*.324,-.49,3.477))
 egg('Eye'+k,C,(.16,)*3,white,'Head')
 for name,r,ang,material in [('Gaze',.163,.495,ink),('Lid',.169,pi/2,black)]:
  V=[]
  for j in range(21):
   h=.0001+(ang-.0001)*j/20
   for i in range(56):
    t=2*pi*i/56;V.append(C+Vector((r*sin(h)*cos(t),-r*cos(h),r*sin(h)*sin(t))))
  obj=surface(name+' shell'+k,V,56,material,name+k,True)
 def footweight(p):
  t=min(1,max(0,(p.z-.22)/.16));return {'Leg'+k:t,'Foot'+k:1-t}
 loft('Sole'+k,[(z,d*x,y,r,q) for z,x,y,r,q in [(0,.58,-.406,.29,.49),(.004,.58,-.406,.389,.643),(.031,.58,-.406,.432,.704),(.112,.58,-.406,.439,.707),(.175,.58,-.406,.405,.68),(.202,.565,-.355,.347,.566),(.215,.502,-.15,.192,.298),(.226,.469,-.049,.094,.131),(.27,.464,-.012,.077,.089),(.53,.451,0,.079,.089),(.61,.45,0,.01,.01)]],orange,footweight)
 def weights(p):
  t=max(0,min(1,(abs(p.x)-.91)/.79));t=t*t*(3-2*t);b0=min(1,max(0,(.68-abs(p.x))/.31));return {'Body':b0,'Wing'+k:1-t-b0,'Tip'+k:t}
 path=[(.237,2.765,.045,.08),(.355,2.765,.14,.26),(.524,2.739,.167,.318),(.715,2.632,.161,.315),(.896,2.436,.137,.284),(1.068,2.145,.115,.236),(1.244,1.935,.096,.209),(1.452,1.827,.081,.227),(1.744,1.778,.078,.258),(2.014,1.791,.076,.255),(2.199,1.826,.073,.21),(2.298,1.863,.059,.143),(2.345,1.886,.035,.074),(2.36,1.892,.001,.001)]
 V=[]
 for i,(x,z,r,q) in enumerate(path):
  a,c=path[max(i-1,0)],path[min(i+1,len(path)-1)];dx=c[0]-a[0];dz=c[1]-a[1];L=hypot(dx,dz)
  for j in range(40):
   t=2*pi*j/40;V.append((d*(x-dz/L*r*cos(t)),q*sin(t)-.08*(x-.4),z+dx/L*r*cos(t)))
 o=surface('Paddle'+k,V,40,black,weights,d==1);a=o.modifiers.new('Smooth','SUBSURF');a.levels=2;a.render_levels=2
s.frame_end=120;s.render.fps=24
from mathutils import Quaternion
for f,name in [(1,'Look'),(28,'Glare'),(51,'Protest'),(67,'Brace'),(76,'Spread'),(96,'Pout'),(102,'Trumpet'),(110,'Blink')]:s.timeline_markers.new(name,frame=f)
def turn(name,q,f):
 a=rig.pose.bones[name];R=a.bone.matrix_local.to_quaternion()
 q=R.inverted()@q@R
 if a.rotation_quaternion.dot(q)<0:q.negate()
 a.rotation_quaternion=q;a.keyframe_insert('rotation_quaternion',frame=f)
def axis(v,ang):return Quaternion(v,radians(ang))
for d,k in sides:
 for f,x,z in [(1,0,-9),(9,0,-9),(12,17,9),(20,17,9),(24,-12,3),(30,6,1),(46,7,2),(49,-10,0),(55,-9,0),(58,8,1),(66,-14,-4),(74,-12,0),(90,-12,0),(95,0,2),(104,0,1),(115,0,1),(120,0,1)]:
  turn('Gaze'+k,axis((0,0,1),d*24+x)@axis((1,0,0),-z),f)
 for f,a,h in [(1,62,0),(17,62,0),(20,-90,0),(21,-90,0),(24,56,0),(28,4,27),(46,6,26),(54,2,30),(62,5,28),(68,1,32),(75,5,29),(93,5,29),(100,3,28),(106,5,29),(109,-90,0),(111,-90,0),(114,5,28),(120,4,27)]:
  n=axis((0,0,1),d*33)@axis((0,1,0),-d*h)@Vector((0,sin(radians(a)),cos(radians(a))))
  turn('Lid'+k,Vector((0,-1,0)).rotation_difference(n),f)
for f,yaw,nod,tilt,arm,tip,spread,lift in [
 (1,33,2,0,-14,-15,0,0),(16,33,-4,0,-14,-15,0,0),(22,20,10,0,-16,-13,0,0),(28,11,-4,3,-12,-17,0,0),(46,11,-4,3,-12,-17,0,0),(51,14,1,3,-10,-18,0,0),(57,10,-4,2,-12,-17,0,0),(63,13,1,1,-10,-18,0,0),(67,3,13,0,-16,-18,0,0),(70,-6,4,0,10,-21,.32,.086),(73,-12,-6,-3,41,-24,.91,.044),(76,-12,-3,-3,34,-20,1,0),(91,-12,-3,-3,34,-20,1,0),(96,-18,2,-3,34,-20,1,0),(101,-42,3,-4,37,-22,1,0),(105,-14,-7,-3,35,-21,1,0),(110,-38,-9,-6,36,-21,1,0),(115,-29,2,-4,34,-20,1,0),(120,-32,0,-4,34,-20,1,0)]:
 turn('Head',axis((0,0,1),yaw)@axis((1,0,0),nod)@axis((0,1,0),tilt),f)
 for d,k in sides:
  turn('Wing'+k,axis((0,1,0),-d*arm+spread*3),f)
  turn('Tip'+k,axis((0,1,0),-d*tip),f)
  L=rig.pose.bones['Leg'+k];L.location=L.bone.matrix_local.to_quaternion().inverted()@Vector((d*.69*spread,0,lift));L.keyframe_insert('location',frame=f)
  turn('Foot'+k,axis((0,0,1),d*spread*14),f)
mouth.data.shape_keys.animation_data_clear()
for name,seq in [('MouthOpen',[(1,.59),(17,.59),(24,0),(48,0),(51,.44),(55,0),(59,0),(62,.48),(65,0),(120,0)]),('Pout',[(1,0),(46,0),(49,.65),(51,.27),(55,0),(60,.54),(62,.22),(66,0),(92,0),(96,1),(101,0),(120,0)]),('Trumpet',[(1,0),(96,0),(101,1),(105,.86),(110,1),(114,.9),(120,1)])]:
 key=mouth.data.shape_keys.key_blocks[name]
 for f,v in seq:key.value=v;key.keyframe_insert('value',frame=f)
for act in [rig.animation_data.action,mouth.data.shape_keys.animation_data.action]:
 for fc in act.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
for o in s.objects:
 if o.type=='MESH':
  o.modifiers['Pose'].use_deform_preserve_volume=True
s.frame_set(1);rig.animation_data.action.name='AngryPout'
s.render.engine='CYCLES';s.cycles.samples=9;s.cycles.use_denoising=False;s.render.resolution_percentage=100;s.render.resolution_x=s.render.resolution_y=600
s.world=b.data.worlds.new('Sky');s.world.color=(.48,.55,.66)
def aim(o):o.rotation_euler=(Vector((0,0,1.98))-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-12,3.43));cam=b.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.8;aim(cam)
for loc,p in [((-4,-5,7),475),((5,-4,4),320),((2,3,6),315)]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=p;o.data.shape='DISK';o.data.size=4;aim(o);o.hide_set(True)
b.ops.mesh.primitive_plane_add(size=200);o=b.context.object;o.data.materials.append(mat('Ice',(.54,.73,.89)));o.hide_set(True);cam.hide_set(True)
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.shading.color_type='MATERIAL';v.overlay.show_overlays=False;v.region_3d.view_location=(0,0,2);v.region_3d.view_distance=6.4;v.region_3d.view_rotation=cam.rotation_euler.to_quaternion();v.region_3d.view_perspective='ORTHO'
