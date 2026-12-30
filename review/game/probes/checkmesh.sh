set -e
env -i PATH="$PATH" HOME="$PWD/home" LANG=C.UTF-8 blender --factory-startup --background --disable-autoexec --python-exit-code 1 --python bounds.py >blender.log 2>&1
env -i PATH="$PATH" HOME="$PWD/home" LANG=C.UTF-8 godot --headless --script "$PWD/check.gd" -- "$PWD/../../../game/Gate.glb" >godot.log 2>&1
grep RESULT blender.log godot.log
