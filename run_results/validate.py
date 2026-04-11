from ultralytics import YOLO
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# --------------------------
# 1. Load model
# --------------------------
model = YOLO("weights.pt")   # adjust if weights file has another name

# --------------------------
# 2. Run validation
# --------------------------
metrics = model.val(
    data="project/data.yaml",
    split="val",          # use 'val' set as per YOLO convention
    imgsz=640,
    device="cpu"
)

# --------------------------
# 3. Print results
# --------------------------
print("\n📊 Evaluation Results:")
print(f"mAP@50:     {metrics.box.map50:.4f}")
print(f"mAP@50-95:  {metrics.box.map:.4f}")
print(f"Precision:  {metrics.box.mp:.4f}")
print(f"Recall:     {metrics.box.mr:.4f}")

# --------------------------
# 4. Confusion Matrix
# --------------------------
conf_matrix = np.array(metrics.confusion_matrix.matrix)
classes = list(metrics.names.values())

plt.figure(figsize=(10, 8))
sns.heatmap(conf_matrix, annot=True, fmt=".0f", cmap="Blues",
            xticklabels=classes, yticklabels=classes)
plt.xlabel("Predicted", fontsize=14)
plt.ylabel("True", fontsize=14)
plt.title("Confusion Matrix", fontsize=16)
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=300)
plt.close()

# --------------------------
# 5. Precision-Recall Curve
# --------------------------
if len(metrics.curves) > 0:
    pr_curve = np.array(metrics.curves[0])
    if pr_curve.ndim == 2 and pr_curve.shape[1] == 2:
        recall, precision = pr_curve[:, 0], pr_curve[:, 1]
        plt.figure(figsize=(8, 6))
        plt.plot(recall, precision, label="Precision-Recall", color="blue")
        plt.xlabel("Recall", fontsize=14)
        plt.ylabel("Precision", fontsize=14)
        plt.title("Precision-Recall Curve", fontsize=16)
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.7)
        plt.tight_layout()
        plt.savefig("precision_recall_curve.png", dpi=300)
        plt.close()

# --------------------------
# 6. F1-Score vs Confidence Curve
# --------------------------
if len(metrics.curves) > 1:
    f1_curve = np.array(metrics.curves[1])
    if f1_curve.ndim == 2 and f1_curve.shape[1] == 2:
        conf, f1 = f1_curve[:, 0], f1_curve[:, 1]
        plt.figure(figsize=(8, 6))
        plt.plot(conf, f1, marker="o", color="green", label="F1 vs Confidence")
        plt.xlabel("Confidence Threshold", fontsize=14)
        plt.ylabel("F1 Score", fontsize=14)
        plt.title("F1 Score vs Confidence Threshold", fontsize=16)
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.7)
        plt.tight_layout()
        plt.savefig("f1_curve.png", dpi=300)
        plt.close()

# --------------------------
# 7. Confidence vs Precision Curve
# --------------------------
if len(metrics.curves) > 2:
    cp_curve = np.array(metrics.curves[2])
    if cp_curve.ndim == 2 and cp_curve.shape[1] == 2:
        conf, precision = cp_curve[:, 0], cp_curve[:, 1]
        plt.figure(figsize=(8, 6))
        plt.plot(conf, precision, label="Conf vs Precision", color="orange")
        plt.xlabel("Confidence Threshold", fontsize=14)
        plt.ylabel("Precision", fontsize=14)
        plt.title("Confidence vs Precision", fontsize=16)
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.7)
        plt.tight_layout()
        plt.savefig("confidence_precision_curve.png", dpi=300)
        plt.close()

# --------------------------
# 8. mAP vs IoU Curve
# --------------------------
map_scores = np.array(metrics.box.maps)  # list of mAP values
ious = np.linspace(0.5, 0.95, len(map_scores))  # match length dynamically

plt.figure(figsize=(8, 6))
plt.plot(ious, map_scores, marker="o", color="purple")
plt.xlabel("IoU Threshold", fontsize=14)
plt.ylabel("mAP", fontsize=14)
plt.title("mAP vs IoU Threshold", fontsize=16)
plt.grid(True, linestyle="--", alpha=0.7)
plt.tight_layout()
plt.savefig("map_curve.png", dpi=300)
plt.close()


# --------------------------
# 9. Done
# --------------------------
print("\n✅ Evaluation complete. Plots saved as:")
print("- confusion_matrix.png")
print("- precision_recall_curve.png")
print("- f1_curve.png")
print("- confidence_precision_curve.png")
print("- map_curve.png")

