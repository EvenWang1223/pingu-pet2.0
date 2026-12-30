set -eu
for i in $(seq -w 0 31); do
 montage out/demo?-$i.png -tile 4x1 -background '#dceaf5' -geometry 400x350+0+0 out/strip$i.png
 convert out/strip$i.png -crop 4x1@ +repage -gravity center -crop 260x292+0+9 +repage +append out/p$i.png
done
convert -delay 8 -loop 0 out/p??.png -dither None -colors 192 -layers Optimize Preview.gif
for i in $(seq -w 0 41); do
 n=$((1$i-100))
 k=$((n%10)); if [ "$k" -ge 5 ]; then k=$((9-k)); fi
 f=dash; if [ $((n%20)) -le 2 ] || { [ $((n%20)) -ge 5 ] && [ $((n%20)) -le 7 ]; }; then f=honk; fi
 montage frames/wave$((1+k)).png out/sit.png out/bed$i.png frames/$f$((n%8)).png -tile 4x1 -background '#dceaf5' -geometry 256x256+0+0 out/t$i.png
done
convert -delay 10 -loop 0 out/t??.png -dither None -colors 192 -layers Optimize Moments.gif
