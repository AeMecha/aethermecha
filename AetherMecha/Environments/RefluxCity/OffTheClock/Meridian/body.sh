set -eu
PY=/home/jasonr/development/ComfyUI/.venv/bin/python
export PYTHONPATH=/tmp/condenser-slice
bash build.sh Workshop Delivery Supper
TAKES="WholeWorkshop WholeDelivery WholeSupper" bash editor.sh play.py
TAKES="Workshop Delivery Supper WholeWorkshop WholeDelivery WholeSupper" bash editor.sh bench_jobs.py
for job in WorkshopSwitch SupperBite WorkshopTool DeliveryWalk WorkshopKeys BodyTaste BodyWrench BodyPress BodyStride BodyPlayer;do
 python3 mrq.py "$job"
 case "$job" in Body*) ;; *) "$PY" proof.py "$job" & ;; esac
done
wait
"$PY" body.py
