
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)
import matplotlib.pyplot as plt

# Dataset path
DATA_PATH = "data/datasets/fertilizer_recommendation.csv"

# Output directory
OUTPUT_DIR = "evaluation_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", df.shape)

# Define features
num_cols = [
    'Soil_pH', 'Soil_Moisture', 'Organic_Carbon',
    'Electrical_Conductivity', 'Nitrogen_Level',
    'Phosphorus_Level', 'Potassium_Level',
    'Temperature', 'Humidity', 'Rainfall',
    'Fertilizer_Used_Last_Season', 'Yield_Last_Season'
]

cat_cols = [
    'Soil_Type', 'Crop_Type', 'Crop_Growth_Stage',
    'Season', 'Irrigation_Type', 'Previous_Crop', 'Region'
]

target_col = 'Recommended_Fertilizer'

# Separate inputs and target
X = df[num_cols + cat_cols].copy()
y = df[target_col].copy()

# Stratified 80:20 split
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# Fit encoders using training data only
ordinal_encoder = OrdinalEncoder(
    handle_unknown='use_encoded_value',
    unknown_value=-1
)

X_train_cat = ordinal_encoder.fit_transform(X_train[cat_cols])
X_test_cat = ordinal_encoder.transform(X_test[cat_cols])

X_train_processed = pd.concat(
    [
        X_train[num_cols].reset_index(drop=True),
        pd.DataFrame(X_train_cat, columns=cat_cols)
    ],
    axis=1
)

X_test_processed = pd.concat(
    [
        X_test[num_cols].reset_index(drop=True),
        pd.DataFrame(X_test_cat, columns=cat_cols)
    ],
    axis=1
)

# Encode target
label_encoder = LabelEncoder()
y_train_encoded = label_encoder.fit_transform(y_train)
y_test_encoded = label_encoder.transform(y_test)

# Train a separate Random Forest model
print("\nTraining Random Forest model...")

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train_processed, y_train_encoded)

# Predictions
y_pred = model.predict(X_test_processed)

# Calculate metrics
accuracy = accuracy_score(y_test_encoded, y_pred)
precision = precision_score(
    y_test_encoded, y_pred, average='macro', zero_division=0
)
recall = recall_score(
    y_test_encoded, y_pred, average='macro', zero_division=0
)
macro_f1 = f1_score(
    y_test_encoded, y_pred, average='macro', zero_division=0
)
weighted_f1 = f1_score(
    y_test_encoded, y_pred, average='weighted', zero_division=0
)

print("\n========== FERTILIZER EVALUATION ==========")
print(f"Accuracy:         {accuracy * 100:.2f}%")
print(f"Macro Precision:  {precision * 100:.2f}%")
print(f"Macro Recall:     {recall * 100:.2f}%")
print(f"Macro F1-score:   {macro_f1 * 100:.2f}%")
print(f"Weighted F1:      {weighted_f1 * 100:.2f}%")

# Classification report
report = classification_report(
    y_test_encoded,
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
    os.path.join(OUTPUT_DIR, 'fertilizer_metrics.csv'),
    index=False
)

# Save classification report
with open(
    os.path.join(OUTPUT_DIR, 'fertilizer_classification_report.txt'),
    'w'
) as f:
    f.write(report)

# Confusion matrix
cm = confusion_matrix(
    y_test_encoded,
    y_pred,
    labels=list(range(len(label_encoder.classes_)))
)

plt.figure(figsize=(10, 8))
plt.imshow(cm, interpolation='nearest', cmap='Blues')
plt.title('Fertilizer Recommendation - Confusion Matrix')
plt.colorbar()

classes = label_encoder.classes_
plt.xticks(range(len(classes)), classes, rotation=45, ha='right')
plt.yticks(range(len(classes)), classes)

plt.xlabel('Predicted Label')
plt.ylabel('Actual Label')

for i in range(len(classes)):
    for j in range(len(classes)):
        plt.text(j, i, str(cm[i, j]), ha='center', va='center')

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, 'fertilizer_confusion_matrix.png'),
    dpi=300
)

plt.close()

print("\nEvaluation completed successfully!")
print("Results saved in:", OUTPUT_DIR)
print("Existing fertilizer_model.pkl was not modified.")
