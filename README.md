# YZM 503 — Breast Cancer (`breast_cancer.arff`) Weka 3.9.6 Veri Madenciliği Projesi

**Ders:** YZM 503 İş Zekası ve Analitiğinde Yapay Zeka (Veri Madenciliği ve Bilgi Keşfi)  
**Ders Sorumlusu:** Prof. Dr. Adem Karahoca  
**Hazırlayan:** Akif Dalak  
**Araç:** Weka 3.9.6 (University of Waikato — Explorer & CLI, OpenJDK 17)

---

## Proje Kapsamı (6 Adım)

1. **Veri Seti Seçimi:** Resmi Weka `breast-cancer.arff` (Ljubljana Onkoloji Enstitüsü — 286 kayıt, 9 kategorik öznitelik + 1 orijinal sınıf).
2. **Kümeleme ile Çıktı Sütunu Oluşturma:** Orijinal `Class` sütunu `Remove (-R last)` filtresi ile çıkarıldı; 4 Weka kümeleme algoritması (`SimpleKMeans`, `EM`, `HierarchicalClusterer`, `FarthestFirst`) kıyaslandı ve en yüksek sınıf eşleşmesini (%70.98) veren **`SimpleKMeans (-N 2 -S 42)`** ile `AddCluster` filtresi kullanılarak `cluster` (`cluster1`: 226, `cluster2`: 60) çıktı sütunu üretildi.
3. **Denetimli Sınıflandırma:** `cluster` sütunu hedef alınarak 7 farklı Weka sınıflandırıcısı **10-Katlı Katmanlı Çapraz Doğrulama (10-Fold Stratified CV)** ile eğitildi.
4. **`?` Etiketli Tahminleme:** Son 30 kaydın çıktı sütununa `?` konularak oluşturulan `breast_cancer_test_unknown.arff` dosyası, ilk 256 kayıtla eğitilen en iyi Weka modeli (**SMO — `best_weka_classifier.model`**) ile tahmin edildi (**29/30 — %96.67 doğruluk, RMSE = 0.1826, ROC Area = 0.944**).
5. **RMSE, ROC Area ve Doğruluk Karşılaştırması:** Tüm 7 Weka modeli kapsamlı olarak kıyaslandı.
6. **Rapor ve Sunum:** Gerçek Weka 3.9.6 Explorer ekran görüntüleri ile desteklenmiş `.pptx`, `.docx` ve `.pdf` teslim dosyaları üretildi.

---

## Weka 3.9.6 Sınıflandırma Karşılaştırması (10-Katlı CV)

| Weka Sınıflandırma Modeli | Doğruluk (%) | RMSE | ROC Area | F1-Skoru | Kappa | Doğru / Hata |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **SMO (SVM)** | **%98.25** | **0.1322** | 0.977 | **0.983** | **0.9476** | 281 / 5 |
| **MultilayerPerceptron (MLP)** | %97.90 | 0.1372 | **0.999** | 0.979 | 0.9367 | 280 / 6 |
| **Logistic** | %96.50 | 0.1857 | 0.989 | 0.965 | 0.8958 | 276 / 10 |
| **NaiveBayes** | %90.91 | 0.2591 | 0.952 | 0.905 | 0.7041 | 260 / 26 |
| **RandomForest** | %89.86 | 0.2699 | 0.949 | 0.891 | 0.6539 | 257 / 29 |
| **IBk (k-NN, k=5)** | %88.46 | 0.2809 | 0.952 | 0.868 | 0.5705 | 253 / 33 |
| **J48 (Karar Ağacı)** | %86.71 | 0.3419 | 0.727 | 0.860 | 0.5617 | 248 / 38 |

![Weka Metrik Karşılaştırması](04_Karsilastirma_Grafikleri/01_weka_metrik_karsilastirma.png)

---

## Weka Explorer Ekran Görüntüleri

### Kümeleme (`SimpleKMeans -N 2 -S 42`)
![Weka SimpleKMeans](03_Weka_Ekran_Goruntuleri/02_weka_cluster_SimpleKMeans.png)

### En Başarılı Sınıflandırıcı (`SMO`) ve `?` Tahminleri
![Weka SMO](03_Weka_Ekran_Goruntuleri/04_weka_classify_SMO.png)
![Weka Question Mark Predictions](03_Weka_Ekran_Goruntuleri/06_weka_predict_question_mark.png)

---

## Klasör Yapısı

```text
YZM503_Breast_Cancer_Weka_Projesi/
├── YZM503_Breast_Cancer_Weka_Sunum.pptx     # 11 Slayt PowerPoint Sunumu
├── YZM503_Breast_Cancer_Weka_Raporu.docx    # Akademik Proje Raporu (Word)
├── YZM503_Breast_Cancer_Weka_Raporu.pdf     # Akademik Proje Raporu (PDF)
├── 01_Veri_Setleri/                         # Orijinal, kümelenmiş, train, '?' test ve tahmin ARFF dosyaları
├── 02_Weka_Ciktilari_ve_Modeller/           # Ham Weka .txt çıktıları, CSV özetleri ve best_weka_classifier.model
├── 03_Weka_Ekran_Goruntuleri/               # 8 adet gerçek Weka 3.9.6 Explorer GUI ekran görüntüsü
├── 04_Karsilastirma_Grafikleri/             # 300 DPI Doğruluk / ROC Area / RMSE karşılaştırma grafiği
├── run_weka_pipeline.py                     # Weka 3.9.6 CLI tam otomasyon boru hattı
├── WekaGuiCapture.java                      # Gerçek Weka Explorer ekran görüntüsü yakalama aracı
├── build_weka_word_report.py                # Word raporu üreticisi
└── build_weka_pptx.py                       # PowerPoint sunumu üreticisi
```
