# Model training

1. **Photos**: the 4 signs (right, left, no entry, stop) were printed and photographed from different angles, backgrounds and lighting conditions.
2. **Labelling** in Label Studio (conda environment, Python 3.12):
   ```bash
   conda create --name yolo-env1 python=3.12
   conda activate yolo-env1
   pip install label-studio
   label-studio start
   ```
   New project → *Object Detection with Bounding Boxes* → 4 labels → annotate every image → export as **YOLO with images**, renamed to `data.zip`.
3. **Training** on Google Colab (GPU) with `entrainement.ipynb`, starting from `yolo11s.pt`.
4. The best checkpoint (`runs/detect/train/weights/best.pt`) is renamed to `my_model.pt` and copied into [`../model/`](../model/).
