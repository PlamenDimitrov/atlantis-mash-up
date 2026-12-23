B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
t=$1; shift
"$B" -b warrior-leather-v6.blend --python render.py -- $t "$@" 2>&1 | grep -E "Error|line [0-9]" 
