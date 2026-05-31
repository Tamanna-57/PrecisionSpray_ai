# ML — weed/crop detector

## 1. Get a dataset (YOLO format)

Fastest options (free):

- **Roboflow Universe** — search "weed crop detection", "sugar beet weed", "crop weed".
  Export as **YOLOv8** and unzip into `ml/dataset/`.
- **DeepWeeds**, **CropAndWeed**, **PhenoBench**, **Plant Seedlings** — convert to
  YOLO format if needed.

Target layout:

```
ml/dataset/
  images/train/*.jpg   images/val/*.jpg
  labels/train/*.txt   labels/val/*.txt
```

Copy `data.yaml.example` → `data.yaml` and fix `path` + class `names`.

## 2. Train (Colab / Kaggle GPU recommended)

```bash
pip install ultralytics wandb roboflow
python ml/train_yolo.py --data ml/data.yaml --model yolov8n.pt --epochs 50 --imgsz 640
```

`wandb login` first if you want experiment tracking (optional but looks great).

## 3. Wire the trained model into the API

```bash
mkdir -p ml/weights
cp runs/detect/precisionspray/weights/best.pt ml/weights/best.pt
export DETECTOR=yolo
export YOLO_WEIGHTS=ml/weights/best.pt
```

Until you do this, the API/app run with `MockDetector`, so everything is
demoable end-to-end before the model exists.
