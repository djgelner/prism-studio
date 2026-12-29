set -e
if [ "$#" -eq 0 ]; then set -- umbra zest nightpost bloom; fi
for film in "$@"; do
size=1280:720; time=8.63; opts=(-preset fast -crf 22)
case "$film" in umbra|zest|nightpost|bloom) ;; *) exit 2 ;; esac
if [ "$film" = "bloom" ]; then time=10.6; opts=(-preset slow -crf 21 -maxrate 1700k -bufsize 2600k); fi
if [ "$film" = "zest" ]; then size=720:1280; time=9.6; fi
if [ "$film" = "nightpost" ]; then time=10.35; fi
python3 toolchain.py ffmpeg -n -v error -i films/$film.mp4 -vf scale=$size "${opts[@]}" -threads 3 -c:a copy -movflags +faststart console/$film.mp4
python3 toolchain.py ffmpeg -n -v error -ss $time -i films/$film.mp4 -vf scale=$size -frames:v 1 -q:v 2 console/$film.jpg
python3 toolchain.py ffmpeg -n -v error -i films/$film.mp4 -map 0:a -c:a copy -f adts console/$film.aac
done
du -h console/*
