
import os
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# 1. Load dataset
DATA_PATH = "data/datasets/irrigation_prediction.csv"
OUTPUT_DIR = "evaluation_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Loading irrigation dataset...")
df = pd.read_csv(DATA_PATH)

# 2. Define features
num_cols = [
    "Soil_pH", "Soil_Moisture", "Organic_Carbon",
    "Electrical_Conductivity", "Temperature_C", "Humidity",
    "Rainfall_mm", "Sunlight_Hours", "Wind_Speed_kmh",
    "Field_Area_hectare", "Previous_Irrigation_mm"
]

cat_cols = [
    "Soil_Type", "Crop_Type", "Crop_Growth_Stage", "Season",
    "Irrigation_Type", "Water_Source", "Mulching_Used", "Region"
]

target = "Irrigation_Need"

X = df[num_cols + cat_cols].copy()
y = df[target].copy()

# 3. Split before fitting encoders
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 4. Encode categorical features
encoder = OrdinalEncoder(
    handle_unknown="use_encoded_value",
    unknown_value=-1
)

X_train_cat = encoder.fit_transform(X_train[cat_cols])
X_test_cat = encoder.transform(X_test[cat_cols])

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

# 5. Train a separate evaluation model
print("Training evaluation Random Forest...")

label_encoder = LabelEncoder()
y_train_encoded = label_encoder.fit_transform(y_train)
y_test_encoded = label_encoder.transform(y_test)

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train_processed, y_train_encoded)

# 6. Predict test data
print("Evaluating model...")
y_pred = model.predict(X_test_processed)

# 7. Calculate metrics
accuracy = accuracy_score(y_test_encoded, y_pred)
precision = precision_score(
    y_test_encoded, y_pred, average="macro", zero_division=0
)
recall = recall_score(
    y_test_encoded, y_pred, average="macro", zero_division=0
)
macro_f1 = f1_score(
    y_test_encoded, y_pred, average="macro", zero_division=0
)
weighted_f1 = f1_score(
    y_test_encoded, y_pred, average="weighted", zero_division=0
)

print("\n===== IRRIGATION MODEL EVALUATION =====")
print(f"Training records: {len(X_train)}")
print(f"Testing records: {len(X_test)}")
print(f"Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)")
print(f"Macro Precision: {precision:.4f}")
print(f"Macro Recall: {recall:.4f}")
print(f"Macro F1-score: {macro_f1:.4f}")
print(f"Weighted F1-score: {weighted_f1:.4f}")

print("\nClassification Report:")
report = classification_report(
    y_test_encoded,
    y_pred,
    labels=range(len(label_encoder.classes_)),
    target_names=label_encoder.classes_,
    zero_division=0
)
print(report)

# 8. Confusion matrix
cm = confusion_matrix(
    y_test_encoded,
    y_pred,
    labels=range(len(label_encoder.classes_))
)

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=label_encoder.classes_
)

disp.plot(cmap="Blues", values_format="d")
plt.title("Irrigation Prediction - Confusion Matrix")
plt.tight_layout()
plt.savefig(
    os.path.join(OUTPUT_DIR, "irrigation_confusion_matrix.png"),
    dpi=300
)
plt.close()

# 9. Save results
pd.DataFrame([{
    "Accuracy": accuracy,
    "Macro_Precision": precision,
    "Macro_Recall": recall,
    "Macro_F1": macro_f1,
    "Weighted_F1": weighted_f1,
    "Training_Records": len(X_train),
    "Testing_Records": len(X_test)
}]).to_csv(
    os.path.join(OUTPUT_DIR, "irrigation_metrics.csv"),
    index=False
)

with open(
    os.path.join(OUTPUT_DIR, "irrigation_classification_report.txt"),
    "w"
) as file:
    file.write(report)

print("\nEvaluation completed successfully!")
print("Results saved in:", OUTPUT_DIR)
