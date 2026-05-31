"""
Train the weed-vs-crop detector with Ultralytics YOLOv8.

Designed to run on a free GPU (Google Colab or Kaggle). Locally it works too if
you have a GPU + `pip install ultralytics`.

Quickstart (Colab/Kaggle)
-------------------------
    !pip install ultralytics roboflow
    # download a dataset in YOLO format (see ml/README.md), then:
    python ml/train_yolo.py --data ml/data.yaml --model yolov8n.pt --epochs 50 --imgsz 640

Output
------
    runs/detect/train/weights/best.pt   <- copy to ml/weights/best.pt and set
                                           DETECTOR=yolo, YOLO_WEIGHTS=ml/weights/best.pt
"""
from __future__ import annotations

import argparse


def main():
    ap = argparse.ArgumentParser(description="Train YOLOv8 weed/crop detector")
    ap.add_argument("--data", default="ml/data.yaml", help="dataset YAML (YOLO format)")
    ap.add_argument("--model", default="yolov8n.pt", help="base weights (n/s/m/l/x)")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--project", default="runs/detect")
    ap.add_argument("--name", default="precisionspray")
    args = ap.parse_args()

    from ultralytics import YOLO

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project=args.project,
        name=args.name,
        # Log to Weights & Biases automatically if `wandb` is installed & logged in.
    )

    metrics = model.val()
    print("\n=== Validation metrics ===")
    print(f"mAP50    : {metrics.box.map50:.4f}")
    print(f"mAP50-95 : {metrics.box.map:.4f}")
    print("\nBest weights saved under:", f"{args.project}/{args.name}/weights/best.pt")
    print("Copy it to ml/weights/best.pt and set DETECTOR=yolo to use it in the API.")


if __name__ == "__main__":
    main()
