set -eu
for i in $(seq -w 0 31); do
 montage out/demo?-$i.png -tile 4x1 -background '#dceaf5' -geometry 400x350+0+0 out/strip$i.png
 convert out/strip$i.png -crop 4x1@ +repage -gravity center -crop 260x292+0+9 +repage +append out/p$i.png
done
convert -delay 8 -loop 0 out/p??.png -dither None -colors 192 -layers Optimize Preview.gif
