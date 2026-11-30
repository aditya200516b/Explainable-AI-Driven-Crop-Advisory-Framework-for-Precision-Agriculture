import os
import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Model architecture
class ImageClassificationBase(nn.Module):
    pass

def conv_block(in_channels, out_channels, pool=False):
    layers = [
        nn.Conv2d(in_channels, out_channels, 3, padding=1),
        nn.BatchNorm2d(out_channels),
        nn.ReLU(inplace=True)
    ]
    if pool:
        layers.append(nn.MaxPool2d(2))
    return nn.Sequential(*layers)

class ResNet9(ImageClassificationBase):
    def __init__(self, in_channels, num_classes):
        super().__init__()
        self.conv1 = conv_block(in_channels, 64)
        self.conv2 = conv_block(64, 128, pool=True)
        self.res1 = nn.Sequential(
            conv_block(128, 128), conv_block(128, 128)
        )
        self.conv3 = conv_block(128, 256, pool=True)
        self.conv4 = conv_block(256, 512, pool=True)
        self.res2 = nn.Sequential(
            conv_block(512, 512), conv_block(512, 512)
        )
        self.classifier = nn.Sequential(
            nn.MaxPool2d(4),
            nn.Flatten(),
            nn.Dropout(0.2),
            nn.Linear(512, num_classes)
        )

    def forward(self, xb):
        out = self.conv1(xb)
        out = self.conv2(out)
        out = self.res1(out) + out
        out = self.conv3(out)
        out = self.conv4(out)
        out = self.res2(out) + out
        return self.classifier(out)

# Paths
MODEL_PATH = r"ml\models\plant-disease-model-complete.pth"
DATASET_PATH = os.path.join(
    os.path.expanduser("~"),
    "Downloads",
    "PlantVillage_Extracted",
    "PlantVillage-Dataset-master",
    "raw",
    "color"
)
OUTPUT_DIR = "evaluation_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Backend class order
classes = [
    "Apple Scab", "Apple Black Rot", "Apple Cedar Rust", "Apple Healthy",
    "Blueberry Healthy",
    "Cherry Powdery Mildew", "Cherry Healthy",
    "Corn Cercospora Leaf Spot / Gray Leaf Spot",
    "Corn Common Rust", "Corn Northern Leaf Blight", "Corn Healthy",
    "Grape Black Rot", "Grape Esca (Black Measles)",
    "Grape Leaf Blight (Isariopsis Leaf Spot)", "Grape Healthy",
    "Orange Haunglongbing (Citrus Greening)",
    "Peach Bacterial Spot", "Peach Healthy",
    "Pepper Bell Bacterial Spot", "Pepper Bell Healthy",
    "Potato Early Blight", "Potato Late Blight", "Potato Healthy",
    "Raspberry Healthy", "Soybean Healthy", "Squash Powdery Mildew",
    "Strawberry Leaf Scorch", "Strawberry Healthy",
    "Tomato Bacterial Spot", "Tomato Early Blight", "Tomato Late Blight",
    "Tomato Leaf Mold", "Tomato Septoria Leaf Spot",
    "Tomato Spider Mites", "Tomato Target Spot",
    "Tomato Yellow Leaf Curl Virus", "Tomato Mosaic Virus", "Tomato Healthy"
]

# Explicit PlantVillage folder-to-backend mapping
folder_to_label = {
    "Apple___Apple_scab": "Apple Scab",
    "Apple___Black_rot": "Apple Black Rot",
    "Apple___Cedar_apple_rust": "Apple Cedar Rust",
    "Apple___healthy": "Apple Healthy",
    "Blueberry___healthy": "Blueberry Healthy",
    "Cherry_(including_sour)___healthy": "Cherry Healthy",
    "Cherry_(including_sour)___Powdery_mildew": "Cherry Powdery Mildew",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "Corn Cercospora Leaf Spot / Gray Leaf Spot",
    "Corn_(maize)___Common_rust_": "Corn Common Rust",
    "Corn_(maize)___Northern_Leaf_Blight": "Corn Northern Leaf Blight",
    "Corn_(maize)___healthy": "Corn Healthy",
    "Grape___Black_rot": "Grape Black Rot",
    "Grape___Esca_(Black_Measles)": "Grape Esca (Black Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": "Grape Leaf Blight (Isariopsis Leaf Spot)",
    "Grape___healthy": "Grape Healthy",
    "Orange___Haunglongbing_(Citrus_greening)": "Orange Haunglongbing (Citrus Greening)",
    "Peach___Bacterial_spot": "Peach Bacterial Spot",
    "Peach___healthy": "Peach Healthy",
    "Pepper,_bell___Bacterial_spot": "Pepper Bell Bacterial Spot",
    "Pepper,_bell___healthy": "Pepper Bell Healthy",
    "Potato___Early_blight": "Potato Early Blight",
    "Potato___Late_blight": "Potato Late Blight",
    "Potato___healthy": "Potato Healthy",
    "Raspberry___healthy": "Raspberry Healthy",
    "Soybean___healthy": "Soybean Healthy",
    "Squash___Powdery_mildew": "Squash Powdery Mildew",
    "Strawberry___Leaf_scorch": "Strawberry Leaf Scorch",
    "Strawberry___healthy": "Strawberry Healthy",
    "Tomato___Bacterial_spot": "Tomato Bacterial Spot",
    "Tomato___Early_blight": "Tomato Early Blight",
    "Tomato___Late_blight": "Tomato Late Blight",
    "Tomato___Leaf_Mold": "Tomato Leaf Mold",
    "Tomato___Septoria_leaf_spot": "Tomato Septoria Leaf Spot",
    "Tomato___Spider_mites Two-spotted_spider_mite": "Tomato Spider Mites",
    "Tomato___Target_Spot": "Tomato Target Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "Tomato Yellow Leaf Curl Virus",
    "Tomato___Tomato_mosaic_virus": "Tomato Mosaic Virus",
    "Tomato___healthy": "Tomato Healthy"
}

# Validate folders and mapping
if not os.path.isdir(DATASET_PATH):
    raise FileNotFoundError("PlantVillage color dataset folder not found: " + DATASET_PATH)

folders = [
    name for name in os.listdir(DATASET_PATH)
    if os.path.isdir(os.path.join(DATASET_PATH, name))
]
missing = sorted(set(folders) - set(folder_to_label))
extra = sorted(set(folder_to_label) - set(folders))

if missing or extra:
    print("Unmapped dataset folders:", missing)
    print("Mapping folders not found:", extra)
    raise RuntimeError("Folder mapping validation failed.")

if len(classes) != 38:
    raise RuntimeError("Expected 38 backend labels.")

label_to_index = {name: i for i, name in enumerate(classes)}
folder_to_index = {
    folder: label_to_index[label]
    for folder, label in folder_to_label.items()
}

# Load model
print("Loading ResNet9 model...")
model = torch.load(
    MODEL_PATH,
    map_location="cpu",
    weights_only=False
)
model.eval()

if model.classifier[-1].out_features != 38:
    raise RuntimeError("Model does not have 38 output classes.")

transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor()
])

# Collect images
image_paths = []
true_labels = []

for folder in sorted(folders):
    folder_path = os.path.join(DATASET_PATH, folder)
    label_index = folder_to_index[folder]

    for filename in os.listdir(folder_path):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            image_paths.append(os.path.join(folder_path, filename))
            true_labels.append(label_index)

print("Total images:", len(image_paths))
print("Total categories:", len(folders))

# Predict in batches
predictions = []
batch_size = 32

print("Starting prediction. This may take some time...")

for start in range(0, len(image_paths), batch_size):
    batch_paths = image_paths[start:start + batch_size]
    tensors = []

    for path in batch_paths:
        with Image.open(path) as img:
            tensors.append(transform(img.convert("RGB")))

    batch = torch.stack(tensors)

    with torch.no_grad():
        outputs = model(batch)
        predicted = torch.argmax(outputs, dim=1)

    predictions.extend(predicted.tolist())

    done = min(start + batch_size, len(image_paths))
    if done % 1024 < batch_size or done == len(image_paths):
        print(f"Processed {done}/{len(image_paths)} images")

# Metrics
y_true = np.array(true_labels)
y_pred = np.array(predictions)

accuracy = accuracy_score(y_true, y_pred)
precision = precision_score(
    y_true, y_pred, average="macro", zero_division=0
)
recall = recall_score(
    y_true, y_pred, average="macro", zero_division=0
)
f1 = f1_score(
    y_true, y_pred, average="macro", zero_division=0
)
weighted_f1 = f1_score(
    y_true, y_pred, average="weighted", zero_division=0
)

print("\n===== DISEASE MODEL EVALUATION =====")
print(f"Accuracy: {accuracy * 100:.2f}%")
print(f"Macro Precision: {precision * 100:.2f}%")
print(f"Macro Recall: {recall * 100:.2f}%")
print(f"Macro F1-score: {f1 * 100:.2f}%")
print(f"Weighted F1-score: {weighted_f1 * 100:.2f}%")

report = classification_report(
    y_true,
    y_pred,
    labels=list(range(38)),
    target_names=classes,
    zero_division=0
)

with open(os.path.join(OUTPUT_DIR, "disease_classification_report.txt"), "w", encoding="utf-8") as f:
    f.write(report)

metrics = pd.DataFrame([{
    "Images": len(y_true),
    "Classes": len(classes),
    "Accuracy": accuracy,
    "Macro_Precision": precision,
    "Macro_Recall": recall,
    "Macro_F1": f1,
    "Weighted_F1": weighted_f1
}])
metrics.to_csv(
    os.path.join(OUTPUT_DIR, "disease_metrics.csv"),
    index=False
)

cm = confusion_matrix(y_true, y_pred, labels=list(range(38)))
plt.figure(figsize=(20, 18))
plt.imshow(cm, interpolation="nearest")
plt.title("Plant Disease Detection - Confusion Matrix")
plt.xlabel("Predicted Class")
plt.ylabel("Actual Class")
plt.xticks(range(38), classes, rotation=90, fontsize=7)
plt.yticks(range(38), classes, fontsize=7)
plt.colorbar()
plt.tight_layout()
plt.savefig(
    os.path.join(OUTPUT_DIR, "disease_confusion_matrix.png"),
    dpi=300
)
plt.close()

print("\nEvaluation files saved in:", OUTPUT_DIR)
print("NOTE: Class mapping is based on backend labels and four sample checks.")
print("Training dataset provenance is unknown; do not claim independent test accuracy.")
