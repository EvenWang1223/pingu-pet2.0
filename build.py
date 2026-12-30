"""Cross-build x64 Windows GUI using GCC's Microsoft ABI and binutils."""
from pathlib import Path
from subprocess import check_call,check_output
from struct import pack,pack_into
from PIL import Image
import os
from check_sound import check_package,check_sound
os.chdir(Path(__file__).parent)
Path('out').mkdir(exist_ok=True)
def run(*args):check_call(args)
clip=check_sound(Path('noot.wav').read_bytes())
files=sorted(Path('frames').glob('*.png'))
assert len(files)==120
blob=bytearray(); defs=[];off=[]
for i,f in enumerate(files):
 im=Image.open(f).convert('RGBA');assert im.size==(256,256)
 defs.append('#define %s %d'%(f.stem.upper(),i));off.append(str(len(blob)))
 for y in range(256):
  row=[im.getpixel((x,y)) for x in range(256)]
  ix=[x for x,p in enumerate(row) if p[3]>5]
  a,b=(min(ix),max(ix)+1) if ix else (0,0)
  blob+=pack('<II',a,b-a)
  for r,g,c,t in row[a:b]:blob+=bytes([c*t//255,g*t//255,r*t//255,t])
defs.append("#define NOOT_OFFSET %d"%len(blob))
blob+=clip
Path('out/images').write_bytes(blob)
Path('out/frames.h').write_text('\n'.join(defs)+'\nextern const unsigned char sprites[];\nstatic const U offsets[]={'+','.join(off)+'};\n')
libs=[s.split() for s in Path('api.txt').read_text().splitlines() if s]
Path('out/api.h').write_text('\n'.join('extern H (*%s)();'%fn for lib in libs for fn in lib[1:]))
# All symbols are RVAs. References from code are RIP-relative.
with open('out/link.s','w') as f:
 def emit(*lines):print(*lines,file=f,sep='\n')
 emit('.section .rodata','.balign 8','.global sprites','sprites: .incbin "out/images"')
 emit('.section .idata,"aw"','.balign 8','.global imports','imports:')
 for lib,*names in libs:emit(f'.long lookup{lib},0,0,name{lib},table{lib}')
 emit('.zero 20','.balign 8')
 for tag in ['lookup','table']:
  emit('.global '+tag,tag+':')
  for lib,*names in libs:
   emit(tag+lib+':')
   for fn in names:
    if tag=='table':emit('.global '+fn,fn+':')
    emit('.quad str'+fn)
   emit('.quad 0')
 emit('.global tableEnd','tableEnd:')
 for lib,*names in libs:
  emit(f'name{lib}: .asciz "{lib}.dll"')
  for fn in names:emit('.balign 2','str'+fn+': .short 0',f'.asciz "{fn}"')
 emit('.section .note.GNU-stack,"",@progbits')
run('gcc','-std=gnu11','-mabi=ms','-mno-red-zone','-maccumulate-outgoing-args','-fshort-wchar','-fno-strict-aliasing','-Iout','-Wall','-Wframe-larger-than=3000','-O2','-ffreestanding','-fpie','-fno-stack-protector','-fno-asynchronous-unwind-tables','-fno-jump-tables','-c','pet.c','-o','out/pet.o')
run('as','out/link.s','-o','out/link.o')
Path('out/script').write_text('''SECTIONS {
 . = 0x1000; .text : { *(.text*) }
 . = ALIGN(4096); .rdata : { *(.rodata*) }
 . = ALIGN(4096); .data : { *(.data*) *(.idata) *(.bss*) }
 /DISCARD/ : { *(.comment) *(.note*) }
}''')
run('ld','-T','out/script','out/pet.o','out/link.o','-o','out/app')
syms={s.split()[2]:int(s.split()[0],16) for s in check_output(['nm','out/app']).decode().splitlines() if len(s.split())==3}
def align(n,k=4096):return (n+k-1)//k*k
parts=[];addr=4096
for sec,flags in [('.text',0x60000020),('.rdata',0x40000040),('.data',0xc0000040)]:
 run('objcopy','-O','binary','-j',sec,'out/app','out/'+sec)
 raw=Path('out/'+sec).read_bytes()
 parts.append((sec,addr,raw,flags));addr+=align(len(raw))
assert parts[2][1]<=syms['imports']<addr
# Standard icon resource: PNG plus group directory.
icon=Path('frames/idle.png').read_bytes()
res=bytearray(192)
for pos,entries in [(0,[(3,32),(14,56)]),(32,[(1,80)]),(56,[(1,104)]),(80,[(1033,128)]),(104,[(1033,144)])]:
 pack_into('<H',res,pos+14,len(entries))
 for j,(id,target) in enumerate(entries):pack_into('<II',res,pos+16+8*j,id,target|(0x80000000 if target<128 else 0))
pack_into('<II',res,128,addr+192,len(icon));pack_into('<II',res,144,addr+160,20)
pack_into('<HHHBBBBHHIH',res,160,0,1,1,0,0,0,0,1,32,len(icon),1)
res+=icon;parts.append(('.rsrc',addr,res,0x40000040));addr+=align(len(res))
parts.append(('.reloc',addr,pack('<IIHH',4096,12,0,0),0x42000040));addr+=4096
head=bytearray(1024);head[0:2]=b'MZ';head[60]=128
pack_into('<4sHHIIIHH',head,128,b'PE\0\0',0x8664,len(parts),0,0,0,240,0x22)
p=152
pack_into('<HBBIIIIIQII',head,p,0x20b,14,0,align(len(parts[0][2]),512),sum(align(len(q[2]),512) for q in parts[1:]),0,syms['start'],4096,0x140000000,4096,512)
pack_into('<HHHHHHIIIIHHQQQQII',head,p+40,6,0,1,0,6,0,0,addr,1024,0,2,0x160,1048576,4096,1048576,4096,0,16)
for idx,va,n in [(1,syms['imports'],20*(len(libs)+1)),(2,parts[3][1],len(res)),(5,parts[4][1],12),(12,syms['table'],syms['tableEnd']-syms['table'])]:pack_into('<II',head,p+112+8*idx,va,n)
for i,(name,rva,data,flags) in enumerate(parts):
 sz=align(len(data),512)
 pack_into('<8sIIIIIIHHI',head,p+240+40*i,name.encode(),len(data),rva,sz,len(head),0,0,0,0,flags)
 head+=data+bytes(sz-len(data))
check_package(head,clip)
Path('PinguSetup.exe').write_bytes(head)
