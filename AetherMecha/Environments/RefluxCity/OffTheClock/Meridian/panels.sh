set -eu
bash build.sh Workshop Delivery
export TAKES="Study StudyDelivery"
bash editor.sh play.py
TAKES="Workshop Delivery $TAKES" bash editor.sh bench_jobs.py
python3 mrq.py FilmPad LabPad FilmDial LabDial FilmTest LabTest FilmKeys LabKeys
