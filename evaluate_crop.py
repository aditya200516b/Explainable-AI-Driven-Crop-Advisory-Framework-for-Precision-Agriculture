
import os
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# Paths
DATA_PATH = "data/datasets/Crop Recommendation dataset.csv"
OUTPUT_DIR = "evaluation_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", df.shape)

# Features and target
features = [
    'N', 'P', 'K', 'temperature',
    'humidity', 'ph', 'rainfall'
]

X = df[features]
y = df['label']

# Encode crop labels
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# Stratified 80:20 split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y_encoded,
    test_size=0.20,
    random_state=42,
    stratify=y_encoded
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Crop classes:", len(label_encoder.classes_))

# Train separate Random Forest
print("\nTraining Random Forest model...")

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Evaluation metrics
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(
    y_test, y_pred, average='macro', zero_division=0
)
recall = recall_score(
    y_test, y_pred, average='macro', zero_division=0
)
macro_f1 = f1_score(
    y_test, y_pred, average='macro', zero_division=0
)
weighted_f1 = f1_score(
    y_test, y_pred, average='weighted', zero_division=0
)

print("\n========== CROP EVALUATION ==========")
print(f"Accuracy:         {accuracy * 100:.2f}%")
print(f"Macro Precision:  {precision * 100:.2f}%")
print(f"Macro Recall:     {recall * 100:.2f}%")
print(f"Macro F1-score:   {macro_f1 * 100:.2f}%")
print(f"Weighted F1:      {weighted_f1 * 100:.2f}%")

# Classification report
report = classification_report(
    y_test,
    y_pred,
    labels=list(range(len(label_encoder.classes_))),
    target_names=label_encoder.classes_,
    zero_division=0
)

print("\nCLASSIFICATION REPORT")
print(report)

# Save metrics
metrics = pd.DataFrame([{
    'Accuracy (%)': accuracy * 100,
    'Macro Precision (%)': precision * 100,
    'Macro Recall (%)': recall * 100,
    'Macro F1 (%)': macro_f1 * 100,
    'Weighted F1 (%)': weighted_f1 * 100,
    'Training Records': len(X_train),
    'Testing Records': len(X_test)
}])

metrics.to_csv(
    os.path.join(OUTPUT_DIR, 'crop_metrics.csv'),
    index=False
)

# Save classification report
with open(
    os.path.join(OUTPUT_DIR, 'crop_classification_report.txt'),
    'w'
) as f:
    f.write(report)

# Confusion matrix
cm = confusion_matrix(
    y_test,
    y_pred,
    labels=list(range(len(label_encoder.classes_)))
)

plt.figure(figsize=(14, 12))
plt.imshow(cm, interpolation='nearest', cmap='Blues')
plt.title('Crop Recommendation - Confusion Matrix')
plt.colorbar()

classes = label_encoder.classes_
plt.xticks(
    range(len(classes)), classes,
    rotation=90, fontsize=8
)
plt.yticks(
    range(len(classes)), classes,
    fontsize=8
)

plt.xlabel('Predicted Label')
plt.ylabel('Actual Label')

for i in range(len(classes)):
    for j in range(len(classes)):
        plt.text(
            j, i, str(cm[i, j]),
            ha='center', va='center', fontsize=6
        )

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, 'crop_confusion_matrix.png'),
    dpi=300
)

plt.close()

print("\nCrop evaluation completed successfully!")
print("Results saved in:", OUTPUT_DIR)
print("Original crop model was not modified.")

