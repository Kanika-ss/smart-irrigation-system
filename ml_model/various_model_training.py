import os
import pickle
import json
import warnings
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_curve, roc_auc_score


# Suppress warnings
warnings.filterwarnings("ignore")

# ===============================
# 1. Load Dataset
# ===============================

file_path = "ml_model/smart_irrigation_dataset_with_weather.csv"
df = pd.read_csv(file_path).dropna()

# ===============================
# 2. Encode Categorical Features
# ===============================

df = pd.get_dummies(df, columns=["Crop", "Weather"])

# ===============================
# 3. Feature Scaling
# ===============================

scaler = StandardScaler()
numerical_features = ["SoilMoisture", "Temperature", "Humidity"]
df[numerical_features] = scaler.fit_transform(df[numerical_features])

# ===============================
# 4. Split Data
# ===============================

X = df.drop(columns=["Prediction"])
y = df["Prediction"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ===============================
# 5. Define Models
# ===============================

models = {
    "RandomForest": RandomForestClassifier(random_state=42),
    "XGBoost": XGBClassifier(eval_metric="logloss"),
    "LogisticRegression": LogisticRegression(max_iter=1000),
    "NeuralNetwork": MLPClassifier(hidden_layer_sizes=(64, 64), max_iter=500)
}

# ===============================
# 6. Define Hyperparameter Search Spaces
# ===============================

param_spaces = {
    "RandomForest": {
        "n_estimators": [100, 200, 300],
        "max_depth": [10, 20, None],
        "min_samples_split": [2, 5],
        "min_samples_leaf": [1, 2],
        "max_features": ["sqrt", "log2"],
        "bootstrap": [True, False]
    },
    "XGBoost": {
        "learning_rate": [0.01, 0.05, 0.1, 0.2],
        "max_depth": [3, 5, 7],
        "n_estimators": [100, 200, 300],
        "subsample": [0.6, 0.8, 1.0],
        "colsample_bytree": [0.6, 0.8, 1.0]
    },
    "LogisticRegression": {
        "C": [0.01, 0.1, 1, 10],
        "solver": ["lbfgs", "saga"],
        "penalty": ["l2"]
    },
    "NeuralNetwork": {
        "hidden_layer_sizes": [(32, 32), (64, 64), (100,)],
        "activation": ["relu", "tanh"],
        "solver": ["adam", "sgd"],
        "alpha": [0.0001, 0.001, 0.01],
        "max_iter": [1000, 2000],
        "learning_rate_init": [0.001, 0.01],
        "early_stopping": [True],
        "n_iter_no_change": [10]
    }
}

# ===============================
# 7. Train, Tune, and Evaluate Models
# ===============================

best_model = None
best_score = 0
best_model_name = ""
final_results = {}

for name, model in models.items():
    print(f"\n🔵 Tuning {name}...")
    
    search = RandomizedSearchCV(
        estimator=model,
        param_distributions=param_spaces[name],
        n_iter=20,
        cv=5,
        scoring="accuracy",
        verbose=0,
        random_state=42,
        n_jobs=-1
    )
    search.fit(X_train, y_train)
    
    tuned_model = search.best_estimator_
    y_pred = tuned_model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    
    final_results[name] = {
        "accuracy": acc,
        "model": tuned_model,
        "classification_report": classification_report(y_test, y_pred),
        "confusion_matrix": confusion_matrix(y_test, y_pred)
    }
    
    print(f"✅ {name} Accuracy: {acc:.4f}")
    print("Best Parameters:", search.best_params_)
    
    if acc > best_score:
        best_score = acc
        best_model = tuned_model
        best_model_name = name

# ===============================
# 8. Ensemble Model - Stacking Classifier
# ===============================

print("\n🧩 Trying Stacking Classifier (Ensemble)...")

stacking_model = StackingClassifier(
    estimators=[
        ("rf", final_results["RandomForest"]["model"]),
        ("xgb", final_results["XGBoost"]["model"]),
        ("lr", final_results["LogisticRegression"]["model"])
    ],
    final_estimator=LogisticRegression(),
    n_jobs=-1
)

stacking_model.fit(X_train, y_train)
y_pred_stack = stacking_model.predict(X_test)
stack_acc = accuracy_score(y_test, y_pred_stack)

final_results["Stacking"] = {
    "accuracy": stack_acc,
    "model": stacking_model,
    "classification_report": classification_report(y_test, y_pred_stack),
    "confusion_matrix": confusion_matrix(y_test, y_pred_stack)
}

print(f"✅ Stacking Accuracy: {stack_acc:.4f}")

if stack_acc > best_score:
    best_model = stacking_model
    best_model_name = "Stacking Ensemble"
    best_score = stack_acc

# ===============================
# 9. Final Best Model Details
# ===============================

print("\n🏆 Final Best Model:", best_model_name)
print(f"✅ Final Best Accuracy: {best_score:.4f}")

print("\nClassification Report:\n", final_results[best_model_name]["classification_report"])
print("Confusion Matrix:\n", final_results[best_model_name]["confusion_matrix"],"\n")


# ===============================
# 10. Save Results and Artifacts
# ===============================

# Define directory paths
current_dir = os.path.dirname(os.path.abspath(__file__))
results_dir = os.path.join(current_dir, "results")
models_dir = os.path.join(current_dir, "models")

# Create directories if they don't exist
os.makedirs(results_dir, exist_ok=True)
os.makedirs(models_dir, exist_ok=True)



# Create a function to plot ROC curve for each model
def plot_roc_curve(y_test, y_pred_prob, model_name):
    fpr, tpr, thresholds = roc_curve(y_test, y_pred_prob)
    auc_score = roc_auc_score(y_test, y_pred_prob)
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='blue', label=f'{model_name} (AUC = {auc_score:.2f})')
    plt.plot([0, 1], [0, 1], color='gray', linestyle='--')  # Diagonal line (random classifier)
    plt.title(f"ROC Curve - {model_name}", fontsize=18)
    plt.xlabel("False Positive Rate", fontsize=14)
    plt.ylabel("True Positive Rate", fontsize=14)
    plt.legend(loc="lower right", fontsize=12)
    plt.tight_layout()

    # Save the ROC curve plot
    roc_curve_path = os.path.join(results_dir, f"roc_curve_{model_name}.png")
    plt.savefig(roc_curve_path)
    plt.show()

    print(f"📈 ROC curve for {model_name} saved to '{roc_curve_path}'.")
    

# For each model, predict probabilities (not just predictions) for ROC curve plotting
for name, result in final_results.items():
    model = result["model"]
    y_pred_prob = model.predict_proba(X_test)[:, 1]  # Probability for the positive class (class 1)
    plot_roc_curve(y_test, y_pred_prob, name)



# Save model performance to CSV
results_data = []
for name, result in final_results.items():
    results_data.append({
        "Model": name,
        "Accuracy": result["accuracy"],
        "Classification Report": result["classification_report"],
        "Confusion Matrix": result["confusion_matrix"].tolist()
    })

results_df = pd.DataFrame(results_data)
csv_path = os.path.join(results_dir, "model_performance.csv")
results_df.to_csv(csv_path, index=False)

# Save confusion matrix plot
best_cm = final_results[best_model_name]["confusion_matrix"]
plt.figure(figsize=(6, 6))
sns.heatmap(best_cm, annot=True, fmt="d", cmap="Blues", cbar=False, annot_kws={"size": 16})
plt.title(f"Confusion Matrix - {best_model_name}", fontsize=18)
plt.xlabel("Predicted", fontsize=14)
plt.ylabel("Actual", fontsize=14)
plt.xticks(ticks=np.arange(len(best_cm)), labels=np.unique(y), rotation=0)
plt.yticks(ticks=np.arange(len(best_cm)), labels=np.unique(y), rotation=0)
plt.tight_layout()

conf_matrix_path = os.path.join(results_dir, "confusion_matrix.png")
plt.savefig(conf_matrix_path)
plt.show()

print(f"\n📁 Results saved to '{results_dir}' folder.")

# Save the best model and scaler as a pickle file
scaler_path = os.path.join(models_dir, "scaler.pkl")
with open(scaler_path, "wb") as f:
    pickle.dump(scaler, f)

model_path = os.path.join(models_dir, "best_model.pkl")
with open(model_path, "wb") as f:
    pickle.dump(best_model, f)

print(f"💾 Best model ({best_model_name}) saved successfully at: {model_path}")

# Save feature categories (Crop and Weather columns)
crop_columns = [col for col in X.columns if col.startswith("Crop_")]
weather_columns = [col for col in X.columns if col.startswith("Weather_")]
categories = {
    "crop": crop_columns,
    "weather": weather_columns
}

categories_path = os.path.join(results_dir, "feature_categories.json")
with open(categories_path, "w") as f:
    json.dump(categories, f, indent=4)

print(f"📄 Feature categories saved successfully at: {categories_path}")


# # ===============================
# # 11. Correlation Matrix
# # ===============================

# # Calculate the correlation matrix
# correlation_matrix = df.corr()

# # Create a heatmap for the correlation matrix
# plt.figure(figsize=(12, 8))
# sns.heatmap(correlation_matrix, annot=True, fmt=".2f", cmap="coolwarm", cbar=True, annot_kws={"size": 12})
# plt.title("Correlation Matrix", fontsize=18)
# plt.tight_layout()

# # Save the correlation matrix plot
# correlation_matrix_path = os.path.join(results_dir, "correlation_matrix.png")
# plt.savefig(correlation_matrix_path)
# plt.show()

# print(f"\n📁 Correlation matrix saved to '{correlation_matrix_path}' folder.")





# ===============================
# 12. Visualize Metrics (Accuracy, Precision, Recall, F1-Score)
# ===============================
from sklearn.metrics import precision_score, recall_score, f1_score

# Prepare the data
metrics_data = []

for name, result in final_results.items():
    y_pred = result["model"].predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    
    metrics_data.append({
        "Model": name,
        "Accuracy": acc,
        "Precision": prec,
        "Recall": rec,
        "F1-Score": f1
    })

# Convert to DataFrame
metrics_df = pd.DataFrame(metrics_data)

# Find min and max scores to set y-limits dynamically
all_scores = metrics_df[["Accuracy", "Precision", "Recall", "F1-Score"]].values.flatten()
min_score = all_scores.min()
max_score = all_scores.max()

# Set tight limits: 0.02 margin on both sides
lower_limit = max(0, min_score - 0.01)
upper_limit = min(1.0, max_score + 0.01)

# Plot as Line Graph
plt.figure(figsize=(12, 8))

for metric in ["Accuracy", "Precision", "Recall", "F1-Score"]:
    plt.plot(metrics_df["Model"], metrics_df[metric], marker='o', label=metric, linewidth=2)

plt.title("Model Performance Metrics", fontsize=18)
plt.xlabel("Model", fontsize=14)
plt.ylabel("Score", fontsize=14)

# Super zoomed y-axis
plt.ylim(lower_limit, upper_limit)
plt.xticks(rotation=45, ha="right", fontsize=12)
plt.yticks(fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(fontsize=12)
plt.tight_layout()

# Save the plot
metrics_lineplot_zoomed_super_path = os.path.join(results_dir, "model_metrics_comparison_linegraph_super_zoomed.png")
plt.savefig(metrics_lineplot_zoomed_super_path)
plt.show()

print(f"📈 Super-zoomed model metrics comparison line graph saved at '{metrics_lineplot_zoomed_super_path}'.")
