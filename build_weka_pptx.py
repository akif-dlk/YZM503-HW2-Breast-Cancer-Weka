import os
import json
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEKA_OUT = os.path.join(BASE_DIR, "02_Weka_Ciktilari_ve_Modeller")
SHOT_DIR = os.path.join(BASE_DIR, "03_Weka_Ekran_Goruntuleri")
CHART_DIR = os.path.join(BASE_DIR, "04_Karsilastirma_Grafikleri")

with open(os.path.join(WEKA_OUT, "weka_sonuc_ozeti.json"), "r", encoding="utf-8") as f:
    SUMMARY = json.load(f)

df_pred = pd.read_csv(os.path.join(WEKA_OUT, "weka_tahmin_sonuclari_soru_isareti.csv"))

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

FONT = "Calibri"
BG_WHITE = RGBColor(255, 255, 255)
NAVY = RGBColor(26, 54, 93)
BLUE = RGBColor(37, 99, 235)
TEAL = RGBColor(13, 148, 136)
RED = RGBColor(220, 38, 38)
AMBER = RGBColor(217, 119, 6)
SLATE = RGBColor(71, 85, 105)
TEXT_MAIN = RGBColor(30, 41, 59)
TEXT_MUTED = RGBColor(100, 116, 139)
LINE_GRAY = RGBColor(203, 213, 225)
BOX_BG = RGBColor(248, 250, 252)
SOFT_BLUE = RGBColor(239, 246, 255)
SOFT_TEAL = RGBColor(240, 253, 250)

TOTAL_SLIDES = 11
slide_idx = 0


def new_slide(title_text, category_text=""):
    global slide_idx
    slide_idx += 1
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG_WHITE

    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    if category_text:
        cb = s.shapes.add_textbox(Inches(0.6), Inches(0.2), Inches(12.1), Inches(0.28))
        tf = cb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = category_text.upper()
        p.font.name = FONT
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = BLUE

    tb = s.shapes.add_textbox(Inches(0.6), Inches(0.48), Inches(12.1), Inches(0.58))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = FONT
    p.font.size = Pt(22.5)
    p.font.bold = True
    p.font.color.rgb = NAVY

    ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.1), Inches(12.133), Inches(0.02))
    ln.fill.solid()
    ln.fill.fore_color.rgb = LINE_GRAY
    ln.line.fill.background()

    ft = s.shapes.add_textbox(Inches(0.6), Inches(7.08), Inches(12.133), Inches(0.28))
    tf_f = ft.text_frame
    tf_f.margin_left = tf_f.margin_right = tf_f.margin_top = tf_f.margin_bottom = 0
    pf = tf_f.paragraphs[0]
    pf.text = f"YZM 503 Veri Madenciliği | Weka 3.9.6 Uygulaması | Prof. Dr. Adem Karahoca | breast_cancer.arff   —   Slayt {slide_idx}/{TOTAL_SLIDES}"
    pf.font.name = FONT
    pf.font.size = Pt(10)
    pf.font.color.rgb = TEXT_MUTED
    return s


def add_card(s, x, y, w, h, title, big_val, sub_text, accent=BLUE, bg=BOX_BG):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = bg
    sh.line.color.rgb = LINE_GRAY
    top_strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.08))
    top_strip.fill.solid()
    top_strip.fill.fore_color.rgb = accent
    top_strip.line.fill.background()

    tb = s.shapes.add_textbox(Inches(x + 0.14), Inches(y + 0.14), Inches(w - 0.28), Inches(h - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = FONT
    p1.font.size = Pt(10.5)
    p1.font.bold = True
    p1.font.color.rgb = SLATE
    p2 = tf.add_paragraph()
    p2.text = big_val
    p2.font.name = FONT
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = accent
    p2.space_before = Pt(3)
    p3 = tf.add_paragraph()
    p3.text = sub_text
    p3.font.name = FONT
    p3.font.size = Pt(10)
    p3.font.color.rgb = TEXT_MUTED


def add_table(s, x, y, w, rows, widths, font_size=11.0, row_h=0.42, center_cols=None):
    if center_cols is None:
        center_cols = set()
    ts = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = ts.table
    for j, cw in enumerate(widths):
        tbl.columns[j].width = Inches(cw)
    for i, r in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(r):
            cell = tbl.cell(i, j)
            cell.text = str(val)
            cell.vertical_alignment = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (BG_WHITE if i % 2 == 1 else BOX_BG)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER if j in center_cols else PP_ALIGN.LEFT
                p.font.name = FONT
                p.font.size = Pt(font_size)
                p.font.bold = (i == 0 or j == 0)
                p.font.color.rgb = BG_WHITE if i == 0 else (NAVY if j == 0 else TEXT_MAIN)
    return tbl


def add_bullets(s, x, y, w, h, items, title=None, bg=BOX_BG, font_size=12.0):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = bg
    sh.line.color.rgb = LINE_GRAY
    tb = s.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.14), Inches(w - 0.36), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    first = True
    if title:
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.name = FONT
        pt.font.size = Pt(13.5)
        pt.font.bold = True
        pt.font.color.rgb = NAVY
        pt.space_after = Pt(6)
        first = False
    for bh, bb in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(6)
        r1 = p.add_run()
        r1.text = "• " + bh + " "
        r1.font.name = FONT
        r1.font.size = Pt(font_size)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        r2 = p.add_run()
        r2.text = bb
        r2.font.name = FONT
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = TEXT_MAIN


def build_deck():
    global slide_idx

    # SLAYT 1: KAPAK
    slide_idx += 1
    s1 = prs.slides.add_slide(BLANK)
    s1.background.fill.solid()
    s1.background.fill.fore_color.rgb = NAVY

    a1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    a1.fill.solid()
    a1.fill.fore_color.rgb = TEAL
    a1.line.fill.background()

    a2 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.28), Inches(0), Inches(0.08), Inches(7.5))
    a2.fill.solid()
    a2.fill.fore_color.rgb = BLUE
    a2.line.fill.background()

    t1 = s1.shapes.add_textbox(Inches(1.0), Inches(1.05), Inches(11.3), Inches(0.45))
    p = t1.text_frame.paragraphs[0]
    p.text = "YZM 503 İŞ ZEKASI VE ANALİTİĞİNDE YAPAY ZEKA  |  WEKA 3.9.6 UYGULAMA PROJESİ"
    p.font.name = FONT
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = RGBColor(147, 197, 253)

    t2 = s1.shapes.add_textbox(Inches(1.0), Inches(1.75), Inches(11.3), Inches(2.2))
    tf = t2.text_frame
    tf.word_wrap = True
    pm = tf.paragraphs[0]
    pm.text = "Weka 3.9.6 ile breast_cancer.arff Üzerinde\nKümeleme, Denetimli Sınıflandırma,\n'?' Tahminleme ve Model Karşılaştırması"
    pm.font.name = FONT
    pm.font.size = Pt(34)
    pm.font.bold = True
    pm.font.color.rgb = BG_WHITE

    dv = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(4.25), Inches(3.2), Inches(0.06))
    dv.fill.solid()
    dv.fill.fore_color.rgb = TEAL
    dv.line.fill.background()

    t3 = s1.shapes.add_textbox(Inches(1.0), Inches(4.55), Inches(11.3), Inches(0.7))
    ps = t3.text_frame.paragraphs[0]
    ps.text = "SimpleKMeans + AddCluster  •  7 Weka Sınıflandırıcısı (RMSE, ROC Area, Doğruluk)  •  Supplied Test Set ('?') Tahmini"
    ps.font.name = FONT
    ps.font.size = Pt(14.5)
    ps.font.color.rgb = RGBColor(226, 232, 240)

    box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(5.6), Inches(11.3), Inches(1.18))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(30, 64, 110)
    box.line.color.rgb = RGBColor(59, 130, 246)
    tf_b = box.text_frame
    tf_b.margin_left = Inches(0.3)
    tf_b.margin_top = Inches(0.2)
    pb1 = tf_b.paragraphs[0]
    pb1.text = "Hazırlayan: Akif Dalak   |   Ders Sorumlusu: Prof. Dr. Adem Karahoca"
    pb1.font.name = FONT
    pb1.font.size = Pt(15.5)
    pb1.font.bold = True
    pb1.font.color.rgb = BG_WHITE
    pb2 = tf_b.add_paragraph()
    pb2.text = "Yazılım: Weka 3.9.6 Explorer (OpenJDK 17)   |   Veri Seti: breast_cancer.arff (286 Kayıt, 9 Öznitelik + 1 Sınıf)"
    pb2.font.name = FONT
    pb2.font.size = Pt(12.5)
    pb2.font.color.rgb = RGBColor(203, 213, 225)
    pb2.space_before = Pt(6)

    # SLAYT 2: ADIM 1 — PREPROCESS (GERÇEK WEKA EKRAN GÖRÜNTÜSÜ)
    s2 = new_slide("Adım 1: Weka Explorer — breast_cancer.arff Veri Setinin Yüklenmesi", "Weka Preprocess Sekmesi")
    s2.shapes.add_picture(os.path.join(SHOT_DIR, "01_weka_preprocess_orijinal.png"), Inches(0.6), Inches(1.28), width=Inches(8.55))
    add_bullets(
        s2, 9.3, 1.28, 3.43, 5.55,
        [
            ("Veri Seti:", "Resmi Weka breast-cancer.arff (Ljubljana Onkoloji Enstitüsü)."),
            ("Boyut:", "286 hasta kaydı, 9 kategorik öznitelik + 1 orijinal 'Class' sütunu."),
            ("Eksik Değerler:", "node-caps (8 adet '?') ve breast-quad (1 adet '?')."),
            ("Orijinal Dağılım:", "201 no-recurrence-events (%70.3) ve 85 recurrence-events (%29.7)."),
            ("Sonraki Adım:", "Remove (-R last) filtresi ile 'Class' kaldırılarak kümelemeye geçildi."),
        ],
        title="Veri Seti Özeti", bg=SOFT_BLUE, font_size=11.5
    )

    # SLAYT 3: ADIM 2 — KÜMELEME KARŞILAŞTIRMASI VE SIMPLEKMEANS EKRANI
    s3 = new_slide("Adım 2: Weka Kümeleme Algoritmaları ve SimpleKMeans Çıktısı", "Weka Cluster Sekmesi")
    s3.shapes.add_picture(os.path.join(SHOT_DIR, "02_weka_cluster_SimpleKMeans.png"), Inches(0.6), Inches(1.28), width=Inches(7.75))

    cl_tbl = [["Weka Kümeleme", "C0 / C1", "Eşleşme"]]
    for r in SUMMARY["clustering"]["results"]:
        cl_tbl.append([r["Algoritma"], f"{r['Kume0_Sayi']}/{r['Kume1_Sayi']}", f"%{r['Sinif_Eslesme_Yuzde']:.1f}"])
    add_table(s3, 8.5, 1.28, 4.23, cl_tbl, [2.03, 1.15, 1.05], font_size=10.5, row_h=0.42, center_cols={1, 2})

    add_bullets(
        s3, 8.5, 3.55, 4.23, 3.25,
        [
            ("Seçilen Algoritma:", "SimpleKMeans (-N 2 -S 42) — %70.98 sınıf eşleşmesi, SSE = 1117.0."),
            ("cluster1 (n=226, %79):", "ge40, inv-nodes=0-2, node-caps=no, deg-malig=2 (Düşük Risk)."),
            ("cluster2 (n=60, %21):", "premeno, inv-nodes=3-5, node-caps=yes, deg-malig=3 (Yüksek Risk)."),
        ],
        title="Kümeleme Bulguları", bg=SOFT_TEAL, font_size=11.2
    )

    # SLAYT 4: ADIM 2 — ADDCLUSTER SONRASI PREPROCESS EKRANI
    s4 = new_slide("Adım 2: Weka AddCluster Filtresi ile 'cluster' Çıktı Sütunu Üretimi", "Yeni Çıktı Sütunu Doğrulaması")
    s4.shapes.add_picture(os.path.join(SHOT_DIR, "03_weka_preprocess_clustered.png"), Inches(0.6), Inches(1.28), width=Inches(8.55))
    add_bullets(
        s4, 9.3, 1.28, 3.43, 5.55,
        [
            ("Uygulanan Filtre:", "weka.filters.unsupervised.attribute.AddCluster"),
            ("Kümeleyici:", "SimpleKMeans -N 2 -S 42"),
            ("Oluşturulan Dosya:", "breast_cancer_clustered.arff"),
            ("Yeni Hedef Sütun:", "'cluster' (Nominal: cluster1 = 226, cluster2 = 60)."),
            ("Veri Sızıntısı Yok:", "Orijinal 'Class' sütunu kümeleme öncesinde tamamen çıkarılmıştır."),
        ],
        title="AddCluster İşlem Detayı", bg=BOX_BG, font_size=11.5
    )

    # SLAYT 5: ADIM 3 & 5 — 7 WEKA SINIFLANDIRICI TABLOSU
    s5 = new_slide("Adım 3 & 5: 7 Weka Sınıflandırıcısının RMSE, ROC ve Doğruluk Tablosu", "10-Katlı Katmanlı Çapraz Doğrulama (Weka 3.9.6)")
    clf_tbl = [["Weka Sınıflandırma Modeli", "Doğruluk (%)", "RMSE", "ROC Area", "F1-Skoru", "Kappa", "Doğru / Hata"]]
    for r in SUMMARY["classification"]["results"]:
        clf_tbl.append([
            r["Model"],
            f"%{r['Dogruluk_Yuzde']:.2f}",
            f"{r['RMSE']:.4f}",
            f"{r['ROC_AUC']:.3f}",
            f"{r['F1_Score']:.3f}",
            f"{r['Kappa']:.4f}",
            f"{r['Dogru_Sayi']} / {r['Hatali_Sayi']}",
        ])
    add_table(s5, 0.6, 1.32, 12.133, clf_tbl, [3.7, 1.5, 1.3, 1.4, 1.35, 1.4, 1.483], font_size=11.5, row_h=0.47, center_cols={1, 2, 3, 4, 5, 6})

    add_card(s5, 0.6, 5.3, 3.85, 1.45, "EN İYİ DOĞRULUK & RMSE", "%98.25 | 0.1322", "Weka SMO (SVM) — 281/286 Doğru", BLUE, SOFT_BLUE)
    add_card(s5, 4.74, 5.3, 3.85, 1.45, "EN YÜKSEK ROC AREA", "0.999 (AUC)", "Weka MultilayerPerceptron (%97.90)", TEAL, SOFT_TEAL)
    add_card(s5, 8.88, 5.3, 3.85, 1.45, "EN YÜKSEK RMSE HATASI", "0.3419 | %86.71", "Weka J48 (Karar Ağacı) — 38 Hata", RED, RGBColor(254, 242, 242))

    # SLAYT 6: ADIM 5 — GÖRSEL METRİK KARŞILAŞTIRMASI
    s6 = new_slide("Adım 5: Weka Sınıflandırma Modellerinin Görsel Performans Kıyaslaması", "Doğruluk, ROC Area ve RMSE Grafikleri")
    s6.shapes.add_picture(os.path.join(CHART_DIR, "01_weka_metrik_karsilastirma.png"), Inches(0.55), Inches(1.3), width=Inches(12.23))
    add_bullets(
        s6, 0.6, 5.42, 12.133, 1.42,
        [
            ("Doğrusal/Çekirdek Modellerin Üstünlüğü:", "SMO (%98.25), MLP (%97.90) ve Logistic (%96.50), SimpleKMeans'in çok boyutlu mesafe sınırını en düşük RMSE ile öğrenmiştir."),
            ("Orijinal 'Class' Referansı:", "Aynı 7 Weka modeli orijinal klinik 'Class' üzerinde %66.1–%74.5 doğruluk ve 0.432–0.518 RMSE vermiştir."),
        ],
        bg=BOX_BG, font_size=11.8
    )

    # SLAYT 7: WEKA EXPLORER — SMO (EN İYİ MODEL) EKRAN GÖRÜNTÜSÜ
    s7 = new_slide("Weka Explorer Classify: En Başarılı Model — SMO (SVM)", "Doğruluk %98.25 | RMSE 0.1322 | ROC Area 0.977")
    s7.shapes.add_picture(os.path.join(SHOT_DIR, "04_weka_classify_SMO.png"), Inches(0.6), Inches(1.26), width=Inches(8.75))
    add_bullets(
        s7, 9.5, 1.26, 3.23, 5.55,
        [
            ("Doğru / Hatalı:", "281 doğru (%98.25), yalnızca 5 hatalı gözlem (%1.75)."),
            ("RMSE:", "0.1322 (7 model içinde en düşük hata)."),
            ("ROC Area:", "0.977 | Kappa: 0.9476."),
            ("Karmaşıklık Matrisi:", "cluster1: 223 doğru / 3 hata; cluster2: 58 doğru / 2 hata."),
            ("Model Kaydı:", "best_weka_classifier.model olarak kaydedildi."),
        ],
        title="SMO Sonuç Özeti", bg=SOFT_BLUE, font_size=11.5
    )

    # SLAYT 8: WEKA EXPLORER — MLP VE GERÇEK WEKA ROC EĞRİSİ
    s8 = new_slide("Weka Explorer: MultilayerPerceptron ve Weka ROC Eğrisi (AUC = 0.999)", "ThresholdVisualizePanel Çıktısı")
    s8.shapes.add_picture(os.path.join(SHOT_DIR, "05_weka_classify_MLP.png"), Inches(0.55), Inches(1.3), width=Inches(6.55))
    s8.shapes.add_picture(os.path.join(SHOT_DIR, "07_weka_roc_curve_MLP.png"), Inches(7.25), Inches(1.3), width=Inches(5.55))
    add_bullets(
        s8, 0.55, 5.6, 12.23, 1.25,
        [
            ("Weka ROC Analizi:", "MultilayerPerceptron modeli 10-Katlı CV sonucunda 0.9990 ROC Area (Area under ROC) ile sol üst köşeye neredeyse tam oturan ideal bir ROC eğrisi üretmiştir."),
        ],
        bg=SOFT_TEAL, font_size=12
    )

    # SLAYT 9: WEKA TREEVISUALIZER — J48 KARAR AĞACI
    s9 = new_slide("Weka TreeVisualizer: J48 Karar Ağacı Yapısı", "Klinik Özniteliklerin Küme Ayrım Kuralları")
    s9.shapes.add_picture(os.path.join(SHOT_DIR, "08_weka_j48_tree.png"), Inches(0.6), Inches(1.26), width=Inches(8.95))
    add_bullets(
        s9, 9.7, 1.26, 3.03, 5.55,
        [
            ("Kök Düğüm:", "node-caps (lenf kapsül tutulumu) en belirleyici ilk bölünme özniteliğidir."),
            ("İkincil Kurallar:", "menopause, deg-malig (malignite derecesi) ve inv-nodes."),
            ("Ağaç Boyutu:", "24 yaprak, toplam 30 düğüm."),
            ("Performans:", "10-Katlı CV'de %86.71 doğruluk, 0.3419 RMSE, 0.727 ROC Area."),
        ],
        title="J48 Ağaç Yorumu", bg=BOX_BG, font_size=11.5
    )

    # SLAYT 10: ADIM 4 — '?' İLE TAHMİNLEME (GERÇEK WEKA ÇIKTISI)
    s10 = new_slide("Adım 4: Son Sütuna '?' Koyarak Weka ile Tahminleme (Supplied Test Set)", "30 Bilinmeyen Test Kaydında %96.67 Doğruluk")
    s10.shapes.add_picture(os.path.join(SHOT_DIR, "06_weka_predict_question_mark.png"), Inches(0.6), Inches(1.26), width=Inches(7.75))

    add_card(s10, 8.5, 1.26, 4.23, 1.32, "WEKA '?' TEST BAŞARIMI (SMO)", "29 / 30 (%96.67)", "RMSE: 0.1826  |  ROC Area: 0.944", TEAL, SOFT_TEAL)

    p_tbl = [["Kayıt", "Lenf", "Girdi", "Tahmin", "Gerçek", "Durum"]]
    for _, row in df_pred.head(8).iterrows():
        p_tbl.append([str(row["Kayit_No"]), str(row["inv_nodes"]), "?", str(row["Weka_Tahmin"]), str(row["Gercek_Kume"]), str(row["Durum"])])
    add_table(s10, 8.5, 2.75, 4.23, p_tbl, [0.65, 0.72, 0.52, 0.85, 0.85, 0.64], font_size=9.2, row_h=0.38, center_cols={0, 1, 2, 3, 4, 5})

    # SLAYT 11: SONUÇ VE KAPANIŞ
    s11 = new_slide("Sonuç, Değerlendirme ve Teslim Paketi Özeti", "Özet ve Kapanış")
    add_bullets(
        s11, 0.6, 1.35, 12.133, 3.7,
        [
            ("1. Veri Seti (breast_cancer.arff):", "Resmi Weka breast-cancer.arff (286 kayıt, 9 öznitelik) Preprocess sekmesinde incelenip orijinal 'Class' sütunu kaldırılmıştır."),
            ("2. Weka Kümeleme (SimpleKMeans + AddCluster):", "4 Weka kümeleyicisi içinde %70.98 sınıf eşleşmesiyle SimpleKMeans (k=2) seçilerek 'cluster' çıktı sütunu üretilmiştir."),
            ("3. Weka Sınıflandırma (10-Katlı CV):", "7 Weka modeli içinde SMO %98.25 doğruluk ve 0.1322 RMSE ile lider; MultilayerPerceptron 0.999 ROC Area ile en yüksek ayrıştırıcı olmuştur."),
            ("4. '?' Etiketli Tahminleme:", "Son 30 kaydın son sütununa '?' konularak oluşturulan test dosyasında SMO modeli 29/30 (%96.67) doğru tahmin üretmiştir."),
            ("5. Eksiksiz Proje Paketi:", "Sunum (.pptx), Rapor (.docx & .pdf), tüm .arff dosyaları, Weka .model ve .txt çıktıları ile 8 gerçek Weka ekran görüntüsü tek ZIP paketinde sunulmuştur."),
        ],
        title="Temel Proje Bulguları", bg=BOX_BG, font_size=13
    )

    th = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.35), Inches(12.133), Inches(1.35))
    th.fill.solid()
    th.fill.fore_color.rgb = NAVY
    th.line.fill.background()
    tf_th = th.text_frame
    tf_th.margin_top = Inches(0.22)
    pt1 = tf_th.paragraphs[0]
    pt1.alignment = PP_ALIGN.CENTER
    pt1.text = "Dinlediğiniz için Teşekkür Ederim"
    pt1.font.name = FONT
    pt1.font.size = Pt(22)
    pt1.font.bold = True
    pt1.font.color.rgb = BG_WHITE
    pt2 = tf_th.add_paragraph()
    pt2.alignment = PP_ALIGN.CENTER
    pt2.text = "Akif Dalak  |  YZM 503 İş Zekası ve Analitiğinde Yapay Zeka  |  Prof. Dr. Adem Karahoca"
    pt2.font.name = FONT
    pt2.font.size = Pt(13)
    pt2.font.color.rgb = RGBColor(147, 197, 253)
    pt2.space_before = Pt(6)

    out_pptx = os.path.join(BASE_DIR, "YZM503_Breast_Cancer_Weka_Sunum.pptx")
    prs.save(out_pptx)
    print("WEKA POWERPOINT SUNUMU OLUSTURULDU:", out_pptx)


if __name__ == "__main__":
    build_deck()
