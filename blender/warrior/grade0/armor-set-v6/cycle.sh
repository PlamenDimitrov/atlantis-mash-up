B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; t=$1
"$B" -b --python build.py 2>&1 | grep -E "COUNT|BUILD|Error|File .*v6" || exit 1
bash go.sh $t & bash go.sh ${t}c close & bash go.sh ${t}w walk & bash go.sh ${t}L lod2 & wait
bash go.sh ${t}H holes & bash go.sh ${t}HW holes walk & bash go.sh ${t}LW lod2 walk & bash go.sh ${t}z zoom & "$B" -b --python verify.py 2>&1 | grep -E "CHECK|Error" & wait
python sheet.py ref $t renders/${t}_vs_ref.png; python sheet.py x ${t}c renders/${t}_close.png face faceside face34 chest back belt boot hand
python sheet.py x ${t}w renders/${t}_walk.png front side back 34 34b game; python sheet.py x ${t}L renders/${t}_lod2.png front side back 34
python sheet.py x ${t}HW renders/${t}_holes.png front side back 34; python sheet.py x ${t}LW renders/${t}_lod2walk.png front side back 34; python pix.py $t
python sheet.py x ${t}z renders/${t}_zoom.png sh_back sh_front sh_top ankle_back ankle_side nose collar lap
