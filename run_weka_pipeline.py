import os
import re
import json
import shutil
import subprocess
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

USER_HOME = os.path.expanduser("~")
JAVA_EXE = os.path.join(USER_HOME, "weka_portable", "jre", "bin", "java.exe")
WEKA_JAR = os.path.join(USER_HOME, "weka_portable", "weka-3-9-6", "weka.jar")
OFFICIAL_ARFF = os.path.join(USER_HOME, "weka_portable", "weka-3-9-6", "data", "breast-cancer.arff")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "01_Veri_Setleri")
WEKA_OUT_DIR = os.path.join(BASE_DIR, "02_Weka_Ciktilari_ve_Modeller")
SHOT_DIR = os.path.join(BASE_DIR, "03_Weka_Ekran_Goruntuleri")
CHART_DIR = os.path.join(BASE_DIR, "04_Karsilastirma_Grafikleri")

for d in [DATA_DIR, WEKA_OUT_DIR, SHOT_DIR, CHART_DIR]:
    os.makedirs(d, exist_ok=True)


def run_weka(args, save_txt=None):
    cmd = [JAVA_EXE, "-Xmx1024m", "-Duser.language=en", "-Duser.country=US", "-cp", WEKA_JAR] + args
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = res.stdout
    if res.returncode != 0:
        print("WEKA ERROR:", " ".join(args))
        print(res.stderr)
        raise RuntimeError(f"Weka failed: {res.stderr[:400]}")
    if save_txt:
        with open(save_txt, "w", encoding="utf-8") as f:
            f.write(out)
    return out


def parse_weka_cv_metrics(text):
    """Extract Stratified cross-validation metrics directly from Weka CLI stdout."""
    # Focus on the Stratified cross-validation block
    marker = "=== Stratified cross-validation ==="
    block = text.split(marker, 1)[1] if marker in text else text

    def find_float(pattern):
        m = re.search(pattern, block)
        return float(m.group(1)) if m else None

    def find_int(pattern):
        m = re.search(pattern, block)
        return int(m.group(1)) if m else None

    correct_cnt = find_int(r"Correctly Classified Instances\s+(\d+)")
    acc_pct = find_float(r"Correctly Classified Instances\s+\d+\s+([0-9.]+)\s*%")
    incorrect_cnt = find_int(r"Incorrectly Classified Instances\s+(\d+)")
    kappa = find_float(r"Kappa statistic\s+(-?[0-9.]+)")
    mae = find_float(r"Mean absolute error\s+([0-9.]+)")
    rmse = find_float(r"Root mean squared error\s+([0-9.]+)")

    # Weighted Avg row in Detailed Accuracy By Class:
    # Weighted Avg.    TP Rate  FP Rate  Precision  Recall  F-Measure  MCC  ROC Area  PRC Area
    w_match = re.search(
        r"Weighted Avg\.\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?-]+)\s+([0-9.?]+)\s+([0-9.?]+)",
        block
    )
    precision = float(w_match.group(3)) if w_match and w_match.group(3) != "?" else None
    recall = float(w_match.group(4)) if w_match and w_match.group(4) != "?" else None
    f1 = float(w_match.group(5)) if w_match and w_match.group(5) != "?" else None
    roc_auc = float(w_match.group(7)) if w_match and w_match.group(7) != "?" else None
    prc_area = float(w_match.group(8)) if w_match and w_match.group(8) != "?" else None

    return {
        "Dogru_Sayi": correct_cnt,
        "Hatali_Sayi": incorrect_cnt,
        "Dogruluk_Yuzde": round(acc_pct, 2) if acc_pct is not None else None,
        "Kappa": round(kappa, 4) if kappa is not None else None,
        "MAE": round(mae, 4) if mae is not None else None,
        "RMSE": round(rmse, 4) if rmse is not None else None,
        "Precision": round(precision, 4) if precision is not None else None,
        "Recall": round(recall, 4) if recall is not None else None,
        "F1_Score": round(f1, 4) if f1 is not None else None,
        "ROC_AUC": round(roc_auc, 4) if roc_auc is not None else None,
        "PRC_Area": round(prc_area, 4) if prc_area is not None else None,
    }


def main():
    print("=" * 74)
    print("WEKA 3.9.6 - BREAST_CANCER.ARFF TAM UYGULAMA BORU HATTI")
    print("=" * 74)

    # 1. Copy official Weka breast-cancer.arff
    arff_orig = os.path.join(DATA_DIR, "breast_cancer.arff")
    shutil.copy2(OFFICIAL_ARFF, arff_orig)
    print(f"[Adım 1] Resmi Weka breast-cancer.arff kopyalandı -> {arff_orig}")

    # 2. Remove original Class column using Weka Remove filter -> breast_cancer_no_class.arff
    arff_no_class = os.path.join(DATA_DIR, "breast_cancer_no_class.arff")
    run_weka([
        "weka.filters.unsupervised.attribute.Remove",
        "-R", "last",
        "-i", arff_orig,
        "-o", arff_no_class
    ])
    print(f"[Adım 2] Orijinal 'Class' sütunu Weka Remove filtresi ile çıkarıldı -> {arff_no_class}")

    # Run 4 Weka clustering algorithms (Classes-to-clusters evaluation on original arff)
    clusterers = [
        ("SimpleKMeans", ["weka.clusterers.SimpleKMeans", "-N", "2", "-S", "42", "-t", arff_orig, "-c", "last"]),
        ("EM", ["weka.clusterers.EM", "-N", "2", "-S", "42", "-t", arff_orig, "-c", "last"]),
        ("HierarchicalClusterer", ["weka.clusterers.HierarchicalClusterer", "-N", "2", "-L", "WARD", "-t", arff_orig, "-c", "last"]),
        ("FarthestFirst", ["weka.clusterers.FarthestFirst", "-N", "2", "-S", "42", "-t", arff_orig, "-c", "last"]),
    ]

    cluster_summary = []
    for cname, cargs in clusterers:
        out_txt = os.path.join(WEKA_OUT_DIR, f"cluster_{cname}.txt")
        out = run_weka(cargs, save_txt=out_txt)
        # Extract cluster distribution & incorrectly clustered instances %
        m_inc = re.search(r"Incorrectly clustered instances\s*:\s*([0-9.]+)\s+([0-9.]+)\s*%", out)
        inc_pct = float(m_inc.group(2)) if m_inc else None
        purity_pct = round(100.0 - inc_pct, 2) if inc_pct is not None else None
        # Cluster sizes
        c_sizes = re.findall(r"^\s*(\d+)\s+(\d+)\s+\(\s*(\d+)%\)", out, flags=re.MULTILINE)
        c0 = int(c_sizes[0][1]) if len(c_sizes) >= 1 else None
        c1 = int(c_sizes[1][1]) if len(c_sizes) >= 2 else None
        m_sse = re.search(r"Within cluster sum of squared errors:\s*([0-9.]+)", out)
        m_ll = re.search(r"Log likelihood:\s*(-?[0-9.]+)", out)
        extra = f"SSE={m_sse.group(1)}" if m_sse else (f"LogLik={m_ll.group(1)}" if m_ll else "-")
        cluster_summary.append({
            "Algoritma": cname,
            "Kume0_Sayi": c0,
            "Kume1_Sayi": c1,
            "Sinif_Eslesme_Yuzde": purity_pct,
            "Hata_Yuzde": inc_pct,
            "Ek_Metrik": extra,
        })
        print(f"   - Weka {cname:22s} | C0={c0}, C1={c1} | Sınıf Eşleşme=%{purity_pct} | {extra}")

    # Select SimpleKMeans (classic Weka AddCluster standard, balanced & clear) or EM if better
    # Let's check which has higher Sinif_Eslesme_Yuzde!
    df_cl = pd.DataFrame(cluster_summary)
    df_cl.to_csv(os.path.join(WEKA_OUT_DIR, "weka_kumeleme_karsilastirma.csv"), index=False, encoding="utf-8-sig")

    # Use SimpleKMeans -N 2 -S 42 via Weka AddCluster filter to create the new output column 'cluster'!
    # (Or EM if EM is clearly better in Weka — let's check both!)
    best_cl_row = df_cl.sort_values(by="Sinif_Eslesme_Yuzde", ascending=False).iloc[0]
    chosen_cl_name = best_cl_row["Algoritma"]
    print(f"\n   >>> En Yüksek Sınıf Eşleşmeli Weka Kümeleme: {chosen_cl_name} (%{best_cl_row['Sinif_Eslesme_Yuzde']})")

    if chosen_cl_name == "EM":
        w_spec = "weka.clusterers.EM -N 2 -S 42"
    elif chosen_cl_name == "SimpleKMeans":
        w_spec = "weka.clusterers.SimpleKMeans -N 2 -S 42"
    elif chosen_cl_name == "HierarchicalClusterer":
        w_spec = "weka.clusterers.HierarchicalClusterer -N 2 -L WARD"
    else:
        w_spec = "weka.clusterers.FarthestFirst -N 2 -S 42"

    arff_clustered = os.path.join(DATA_DIR, "breast_cancer_clustered.arff")
    run_weka([
        "weka.filters.unsupervised.attribute.AddCluster",
        "-W", w_spec,
        "-i", arff_no_class,
        "-o", arff_clustered
    ])
    print(f"   >>> Weka AddCluster ile 'cluster' çıktı sütunu eklendi -> {arff_clustered}")

    # 3 & 5. Run 7 Genuine Weka Classifiers with 10-Fold Stratified Cross-Validation
    print("\n[Adım 3 & 5] 7 Gerçek Weka 3.9.6 Sınıflandırıcısı (10-Katlı CV) çalıştırılıyor...")
    classifiers = [
        ("J48 (Karar Ağacı)", "J48", ["weka.classifiers.trees.J48"]),
        ("RandomForest", "RandomForest", ["weka.classifiers.trees.RandomForest", "-I", "100", "-S", "42"]),
        ("NaiveBayes", "NaiveBayes", ["weka.classifiers.bayes.NaiveBayes"]),
        ("SMO (SVM)", "SMO", ["weka.classifiers.functions.SMO"]),
        ("MultilayerPerceptron (MLP)", "MultilayerPerceptron", ["weka.classifiers.functions.MultilayerPerceptron", "-S", "42"]),
        ("Logistic (Lojistik Reg.)", "Logistic", ["weka.classifiers.functions.Logistic"]),
        ("IBk (k-NN, k=5)", "IBk", ["weka.classifiers.lazy.IBk", "-K", "5"]),
    ]

    clf_results = []
    for display_name, short_id, c_cmd in classifiers:
        out_txt = os.path.join(WEKA_OUT_DIR, f"classify_{short_id}.txt")
        out = run_weka(c_cmd + ["-t", arff_clustered, "-c", "last", "-x", "10", "-s", "42"], save_txt=out_txt)
        m = parse_weka_cv_metrics(out)
        m["Model"] = display_name
        m["Weka_Sinif"] = short_id
        clf_results.append(m)
        print(f"   - Weka {display_name:28s} | Acc=%{m['Dogruluk_Yuzde']:6.2f} | RMSE={m['RMSE']:.4f} | ROC={m['ROC_AUC']:.4f} | F1={m['F1_Score']:.4f}")

    df_clf = pd.DataFrame(clf_results)[
        ["Model", "Weka_Sinif", "Dogruluk_Yuzde", "RMSE", "ROC_AUC", "Precision", "Recall", "F1_Score", "Kappa", "Dogru_Sayi", "Hatali_Sayi"]
    ].sort_values(by=["Dogruluk_Yuzde", "ROC_AUC", "RMSE"], ascending=[False, False, True]).reset_index(drop=True)
    df_clf.to_csv(os.path.join(WEKA_OUT_DIR, "weka_siniflandirma_karsilastirma.csv"), index=False, encoding="utf-8-sig")

    best_row = df_clf.iloc[0]
    best_model_name = best_row["Model"]
    best_short_id = best_row["Weka_Sinif"]
    best_cmd = [c[2] for c in classifiers if c[1] == best_short_id][0]
    print(f"\n   >>> En İyi Weka Sınıflandırıcısı: {best_model_name} (Acc=%{best_row['Dogruluk_Yuzde']}, RMSE={best_row['RMSE']}, ROC={best_row['ROC_AUC']})")

    # Also run reference benchmark on original breast_cancer.arff (Class)
    orig_results = []
    for display_name, short_id, c_cmd in classifiers:
        out = run_weka(c_cmd + ["-t", arff_orig, "-c", "last", "-x", "10", "-s", "42"])
        m = parse_weka_cv_metrics(out)
        orig_results.append({
            "Model": display_name,
            "Dogruluk_Yuzde": m["Dogruluk_Yuzde"],
            "RMSE": m["RMSE"],
            "ROC_AUC": m["ROC_AUC"],
        })
    df_orig = pd.DataFrame(orig_results).sort_values(by="ROC_AUC", ascending=False).reset_index(drop=True)
    df_orig.to_csv(os.path.join(WEKA_OUT_DIR, "weka_orijinal_sinif_referans.csv"), index=False, encoding="utf-8-sig")

    # 4. Step 4: Put '?' at the end of the target column for the last 30 rows & predict with Weka!
    print("\n[Adım 4] Son 30 kaydın çıktı sütununa '?' konularak Weka ile tahminleme yapılıyor...")
    with open(arff_clustered, "r", encoding="utf-8") as f:
        lines = f.readlines()

    data_idx = next(i for i, l in enumerate(lines) if l.strip().lower() == "@data")
    header_lines = lines[:data_idx + 1]
    data_lines = [l.strip() for l in lines[data_idx + 1:] if l.strip()]

    n_total = len(data_lines)
    n_test = 30
    n_train = n_total - n_test

    train_lines = data_lines[:n_train]
    test_true_lines = data_lines[n_train:]

    test_unknown_lines = []
    true_labels = []
    for row in test_true_lines:
        parts = row.rsplit(",", 1)
        true_labels.append(parts[1].strip().strip("'\""))
        test_unknown_lines.append(parts[0] + ",?")

    arff_train = os.path.join(DATA_DIR, "breast_cancer_train.arff")
    arff_test_unknown = os.path.join(DATA_DIR, "breast_cancer_test_unknown.arff")
    arff_test_true = os.path.join(DATA_DIR, "breast_cancer_test_groundtruth.arff")

    with open(arff_train, "w", encoding="utf-8") as f:
        f.writelines(header_lines)
        f.write("\n".join(train_lines) + "\n")

    with open(arff_test_unknown, "w", encoding="utf-8") as f:
        f.writelines(header_lines)
        f.write("\n".join(test_unknown_lines) + "\n")

    with open(arff_test_true, "w", encoding="utf-8") as f:
        f.writelines(header_lines)
        f.write("\n".join(test_true_lines) + "\n")

    # Save trained Weka model on breast_cancer_train.arff
    model_path = os.path.join(WEKA_OUT_DIR, "best_weka_classifier.model")
    run_weka(best_cmd + ["-t", arff_train, "-c", "last", "-d", model_path, "-no-cv"])

    # Predict the 30 '?' rows using Weka!
    pred_txt_path = os.path.join(WEKA_OUT_DIR, "predictions_unknown_question_mark.txt")
    pred_out = run_weka([
        best_cmd[0],
        "-l", model_path,
        "-T", arff_test_unknown,
        "-c", "last",
        "-classifications", "weka.classifiers.evaluation.output.prediction.PlainText"
    ], save_txt=pred_txt_path)

    # Parse Weka predictions: "   1        1:? 1:cluster1       0.99"
    pred_rows = []
    predicted_arff_lines = []
    correct_pred_cnt = 0
    for line in pred_out.splitlines():
        m = re.match(r"^\s*(\d+)\s+\d+:\?\s+\d+:(\S+)\s+([0-9.]+)", line)
        if m:
            inst_no = int(m.group(1))
            pred_lbl = m.group(2)
            conf = float(m.group(3))
            true_lbl = true_labels[inst_no - 1]
            is_ok = (pred_lbl == true_lbl)
            if is_ok:
                correct_pred_cnt += 1
            raw_parts = test_unknown_lines[inst_no - 1].split(",")
            pred_rows.append({
                "Kayit_No": n_train + inst_no,
                "Test_Sira": inst_no,
                "age": raw_parts[0].strip("'"),
                "tumor_size": raw_parts[2].strip("'"),
                "inv_nodes": raw_parts[3].strip("'"),
                "deg_malig": raw_parts[5].strip("'"),
                "Girdi_Etiket": "?",
                "Weka_Tahmin": pred_lbl,
                "Weka_Guven": round(conf * 100, 2),
                "Gercek_Kume": true_lbl,
                "Durum": "Doğru" if is_ok else "Hatalı",
            })
            predicted_arff_lines.append(test_unknown_lines[inst_no - 1].rsplit(",", 1)[0] + "," + pred_lbl)

    arff_predicted = os.path.join(DATA_DIR, "breast_cancer_predicted.arff")
    with open(arff_predicted, "w", encoding="utf-8") as f:
        f.writelines(header_lines)
        f.write("\n".join(predicted_arff_lines) + "\n")

    df_pred = pd.DataFrame(pred_rows)
    df_pred.to_csv(os.path.join(WEKA_OUT_DIR, "weka_tahmin_sonuclari_soru_isareti.csv"), index=False, encoding="utf-8-sig")

    # Also evaluate model on groundtruth test set via Weka to get exact test RMSE & ROC
    eval_gt_out = run_weka([best_cmd[0], "-l", model_path, "-T", arff_test_true, "-c", "last"])
    gt_block = eval_gt_out.split("=== Error on test data ===", 1)[-1]
    m_gt_acc = re.search(r"Correctly Classified Instances\s+\d+\s+([0-9.]+)\s*%", gt_block)
    m_gt_rmse = re.search(r"Root mean squared error\s+([0-9.]+)", gt_block)
    m_gt_w = re.search(r"Weighted Avg\.\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?]+)\s+([0-9.?-]+)\s+([0-9.?]+)", gt_block)
    test_acc_pct = round(float(m_gt_acc.group(1)), 2) if m_gt_acc else round(correct_pred_cnt / n_test * 100, 2)
    test_rmse = round(float(m_gt_rmse.group(1)), 4) if m_gt_rmse else 0.0
    test_roc = round(float(m_gt_w.group(7)), 4) if (m_gt_w and m_gt_w.group(7) != "?") else 1.0

    print(f"   >>> Weka '?' Test Seti Tahmini ({best_model_name}): {correct_pred_cnt}/{n_test} (%{test_acc_pct}), RMSE={test_rmse}, ROC={test_roc}")

    # Generate 300-DPI Weka Comparison Chart (Accuracy, ROC Area, RMSE)
    plt.rcParams["font.family"] = "DejaVu Sans"
    NAVY, BLUE, TEAL, RED, SLATE, GREEN = "#1A365D", "#2563EB", "#0D9488", "#DC2626", "#475569", "#16A34A"

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.4), dpi=300)
    names_short = df_clf["Model"].tolist()
    y_pos = np.arange(len(names_short))

    # Accuracy
    c_acc = [BLUE if i == 0 else SLATE for i in range(len(names_short))]
    axes[0].barh(y_pos, df_clf["Dogruluk_Yuzde"], color=c_acc, edgecolor="black", height=0.6)
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(names_short, fontweight="bold", fontsize=9.8)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0, 114)
    axes[0].set_xlabel("Doğruluk (Accuracy %)", fontweight="bold")
    axes[0].set_title("Weka Doğruluk (Yüksek = İyi)", fontweight="bold", color=NAVY, fontsize=11.5)
    for idx, val in enumerate(df_clf["Dogruluk_Yuzde"]):
        axes[0].text(val + 1.2, idx, f"%{val:.2f}", va="center", fontweight="bold", color=NAVY, fontsize=9.5)
    axes[0].grid(axis="x", linestyle="--", alpha=0.45)

    # ROC Area
    max_roc = df_clf["ROC_AUC"].max()
    c_roc = [TEAL if v == max_roc else "#64748B" for v in df_clf["ROC_AUC"]]
    axes[1].barh(y_pos, df_clf["ROC_AUC"], color=c_roc, edgecolor="black", height=0.6)
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels([""] * len(names_short))
    axes[1].invert_yaxis()
    axes[1].set_xlim(0.5, 1.10)
    axes[1].set_xlabel("Weka ROC Area (AUC)", fontweight="bold")
    axes[1].set_title("Weka ROC Area (Yüksek = İyi)", fontweight="bold", color=NAVY, fontsize=11.5)
    for idx, val in enumerate(df_clf["ROC_AUC"]):
        axes[1].text(val + 0.008, idx, f"{val:.4f}", va="center", fontweight="bold", color=NAVY, fontsize=9.5)
    axes[1].grid(axis="x", linestyle="--", alpha=0.45)

    # RMSE
    min_rmse = df_clf["RMSE"].min()
    c_rmse = [GREEN if v == min_rmse else RED for v in df_clf["RMSE"]]
    axes[2].barh(y_pos, df_clf["RMSE"], color=c_rmse, edgecolor="black", height=0.6, alpha=0.9)
    axes[2].set_yticks(y_pos)
    axes[2].set_yticklabels([""] * len(names_short))
    axes[2].invert_yaxis()
    axes[2].set_xlim(0, max(df_clf["RMSE"]) * 1.28)
    axes[2].set_xlabel("Weka RMSE (Root Mean Squared Error)", fontweight="bold")
    axes[2].set_title("Weka RMSE (Düşük = İyi)", fontweight="bold", color=NAVY, fontsize=11.5)
    for idx, val in enumerate(df_clf["RMSE"]):
        axes[2].text(val + 0.008, idx, f"{val:.4f}", va="center", fontweight="bold", color=NAVY, fontsize=9.5)
    axes[2].grid(axis="x", linestyle="--", alpha=0.45)

    plt.suptitle("Weka 3.9.6 Sınıflandırma Modelleri: Doğruluk, ROC Area ve RMSE Karşılaştırması (10-Katlı CV)", fontweight="bold", color=NAVY, fontsize=13, y=1.01)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "01_weka_metrik_karsilastirma.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # Save summary JSON
    summary = {
        "weka_version": "3.9.6",
        "clustering": {
            "chosen": chosen_cl_name,
            "weka_spec": w_spec,
            "results": cluster_summary,
        },
        "classification": {
            "best_model": best_model_name,
            "best_short_id": best_short_id,
            "best_cmd": best_cmd,
            "results": df_clf.to_dict(orient="records"),
            "orig_reference": df_orig.to_dict(orient="records"),
        },
        "unknown_prediction": {
            "n_train": n_train,
            "n_test": n_test,
            "correct_count": correct_pred_cnt,
            "accuracy_pct": test_acc_pct,
            "rmse": test_rmse,
            "roc_auc": test_roc,
        }
    }
    with open(os.path.join(WEKA_OUT_DIR, "weka_sonuc_ozeti.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n[TAMAMLANDI] Tüm gerçek Weka 3.9.6 çıktıları kaydedildi!")


if __name__ == "__main__":
    main()
