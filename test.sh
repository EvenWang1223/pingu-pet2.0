set -eu
cd "$(dirname "$0")"
python3 check_sound.py
sed -E 's/extern H \(\*(.*)\)\(\);/H (*\1)()=noop;/' out/api.h >out/mocks.h
printf '.section .rodata\n.global sprites\nsprites: .incbin "out/images"\n.section .note.GNU-stack,"",@progbits\n' >out/sprites.s
gcc -std=gnu11 -fshort-wchar -fno-strict-aliasing -Iout -O2 test.c out/sprites.s -l:libcairo.so.2 -o out/test
out/test
