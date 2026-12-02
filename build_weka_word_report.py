import os
import json
import pandas as pd
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEKA_OUT = os.path.join(BASE_DIR, "02_Weka_Ciktilari_ve_Modeller")
SHOT_DIR = os.path.join(BASE_DIR, "03_Weka_Ekran_Goruntuleri")
CHART_DIR = os.path.join(BASE_DIR, "04_Karsilastirma_Grafikleri")

with open(os.path.join(WEKA_OUT, "weka_sonuc_ozeti.json"), "r", encoding="utf-8") as f:
    SUMMARY = json.load(f)

df_pred = pd.read_csv(os.path.join(WEKA_OUT, "weka_tahmin_sonuclari_soru_isareti.csv"))

FONT_NAME = "Times New Roman"
NAVY_HEX = "1A365D"
LIGHT_BG_HEX = "F1F5F9"
BORDER_HEX = "CBD5E1"
CODE_BG_HEX = "F8FAFC"

NAVY = RGBColor(26, 54, 93)
BLUE = RGBColor(37, 99, 235)
DARK = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)
BLACK = RGBColor(0, 0, 0)


def set_cell_shading(cell, color_hex):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'))


def set_cell_margins(cell, top=75, bottom=75, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table):
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    ))


def add_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("YZM 503 Veri Madenciliği ve Bilgi Keşfi | Weka 3.9.6 Uygulama Raporu (breast_cancer.arff)   —   Sayfa ")
    r1.font.name = FONT_NAME
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = MUTED
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def add_h(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(5 if level == 1 else 4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.bold = True
    if level == 1:
        r.font.size = Pt(13.5)
        r.font.color.rgb = NAVY
        p._p.get_or_add_pPr().append(parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="3" w:color="{NAVY_HEX}"/></w:pBdr>'
        ))
    else:
        r.font.size = Pt(12)
        r.font.color.rgb = BLUE
    return p


def add_p(doc, text, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.18
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLACK
    return p


def add_bullet(doc, head, body):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r1 = p.add_run(head + " ")
    r1.font.name = FONT_NAME
    r1.font.size = Pt(11.5)
    r1.font.bold = True
    r1.font.color.rgb = NAVY
    r2 = p.add_run(body)
    r2.font.name = FONT_NAME
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = BLACK
    return p


def add_code(doc, title, code_text):
    pt = doc.add_paragraph()
    pt.paragraph_format.space_before = Pt(6)
    pt.paragraph_format.space_after = Pt(2)
    pt.paragraph_format.keep_with_next = True
    rt = pt.add_run(title)
    rt.font.name = FONT_NAME
    rt.font.size = Pt(10.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.2)
    set_cell_shading(cell, CODE_BG_HEX)
    set_cell_margins(cell, top=85, bottom=85, left=130, right=130)
    cell._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:color="{BORDER_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:color="{BORDER_HEX}"/>'
        f'<w:left w:val="single" w:sz="12" w:color="{NAVY_HEX}"/>'
        f'<w:right w:val="single" w:sz="4" w:color="{BORDER_HEX}"/>'
        f'</w:tcBorders>'
    ))
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_table(doc, headers, rows, widths, font_size=9.5, center_cols=None):
    if center_cols is None:
        center_cols = set()
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t)
    t.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]
        c.width = Cm(widths[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c, NAVY_HEX)
        set_cell_margins(c, top=75, bottom=75, left=85, right=85)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, row in enumerate(rows):
        bg = LIGHT_BG_HEX if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            c = t.rows[i + 1].cells[j]
            c.width = Cm(widths[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(c, bg)
            set_cell_margins(c, top=60, bottom=60, left=85, right=85)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.bold = (j == 0)
            r.font.color.rgb = NAVY if j == 0 else BLACK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return t


def add_fig(doc, img_path, caption, width_cm=15.6):
    if not os.path.exists(img_path):
        print("MISSING IMG:", img_path)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Cm(width_cm))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(0)
    pc.paragraph_format.space_after = Pt(8)
    rc = pc.add_run(caption)
    rc.font.name = FONT_NAME
    rc.font.size = Pt(10)
    rc.font.italic = True
    rc.font.color.rgb = MUTED


def build_report():
    doc = Document()
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.1)
        sec.bottom_margin = Cm(2.1)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.2)
        add_footer(sec)

    # KAPAK
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_after = Pt(4)
    r_top = p_top.add_run("YÜKSEK LİSANS PROJE RAPORU\nYZM 503 İŞ ZEKASI VE ANALİTİĞİNDE YAPAY ZEKA")
    r_top.font.name = FONT_NAME
    r_top.font.size = Pt(12)
    r_top.font.bold = True
    r_top.font.color.rgb = MUTED

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(6)
    r_t = p_title.add_run(
        "WEKA 3.9.6 İLE BREAST_CANCER.ARFF VERİ SETİNDE KÜMELEME,\n"
        "DENETİMLİ SINIFLANDIRMA, '?' TAHMİNLEME VE MODEL KARŞILAŞTIRMASI"
    )
    r_t.font.name = FONT_NAME
    r_t.font.size = Pt(14.5)
    r_t.font.bold = True
    r_t.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    r_s = p_sub.add_run("Weka Explorer Uygulaması, Gerçek Ekran Görüntüleri ve RMSE / ROC Area / Doğruluk Analizi")
    r_s.font.name = FONT_NAME
    r_s.font.size = Pt(11.5)
    r_s.font.italic = True
    r_s.font.color.rgb = DARK

    meta_rows = [
        ["Ders Kodu ve Adı", "YZM 503 İş Zekası ve Analitiğinde Yapay Zeka (Veri Madenciliği ve Bilgi Keşfi)"],
        ["Ders Sorumlusu", "Prof. Dr. Adem Karahoca"],
        ["Hazırlayan Öğrenci", "Akif Dalak"],
        ["Kullanılan Araç", "Weka 3.9.6 (University of Waikato — Explorer & CLI, OpenJDK 17)"],
        ["Veri Seti", "breast_cancer.arff (Resmi Weka veri seti — 286 kayıt, 9 öznitelik + 1 sınıf)"],
        ["Kümeleme Yöntemi", "SimpleKMeans (-N 2 -S 42) + AddCluster filtresi (EM, Hierarchical, FarthestFirst ile kıyaslandı)"],
        ["Sınıflandırma Modelleri", "SMO, MultilayerPerceptron, Logistic, NaiveBayes, RandomForest, IBk (k=5), J48 (10-Katlı CV)"],
        ["'?' Tahminleme Sonucu", "SMO (SVM) ile son 30 '?' kaydında 29/30 (%96.67) Doğruluk | RMSE = 0.1826 | ROC Area = 0.944"],
    ]
    add_table(doc, ["Proje Bilgisi", "Detay ve Uygulama Özeti"], meta_rows, [4.6, 12.0], font_size=9.8)

    # BÖLÜM 1
    add_h(doc, "1. GİRİŞ VE BREAST_CANCER.ARFF VERİ SETİ (ADIM 1)", 1)
    add_p(
        doc,
        "Bu çalışmada, ders yönergeleri doğrultusunda tüm veri madenciliği adımları doğrudan Weka 3.9.6 yazılımı üzerinde "
        "gerçekleştirilmiştir. Veri seti olarak Weka'nın resmi dağıtımında yer alan breast-cancer.arff (Ljubljana Onkoloji "
        "Enstitüsü — M. Zwitter & M. Soklic, 1988) seçilmiştir. Veri seti toplam 286 hasta kaydı, 9 kategorik klinik öznitelik "
        "(age, menopause, tumor-size, inv-nodes, node-caps, deg-malig, breast, breast-quad, irradiat) ve 1 orijinal hedef sınıf "
        "sütunundan ('Class': 201 no-recurrence-events [%70.28], 85 recurrence-events [%29.72]) oluşmaktadır. Veri setinde "
        "'node-caps' özniteliğinde 8 ve 'breast-quad' özniteliğinde 1 olmak üzere toplam 9 eksik değer ('?') bulunmaktadır."
    )
    add_fig(
        doc,
        os.path.join(SHOT_DIR, "01_weka_preprocess_orijinal.png"),
        "Şekil 1: Weka Explorer — Preprocess sekmesinde breast_cancer.arff veri setinin yüklenmesi (286 kayıt, 10 öznitelik)."
    )

    # BÖLÜM 2
    add_h(doc, "2. WEKA KÜMELEME ALGORİTMALARI İLE ÇIKTI SÜTUNU OLUŞTURMA (ADIM 2)", 1)
    add_p(
        doc,
        "Adım 2 kapsamında, gözetimsiz kümeleme ile yeni bir çıktı sütunu ('cluster') oluşturmak amacıyla öncelikle Weka'nın "
        "weka.filters.unsupervised.attribute.Remove (-R last) filtresi kullanılarak orijinal 'Class' sütunu veri setinden "
        "çıkarılmıştır (breast_cancer_no_class.arff). Ardından Weka'nın Cluster sekmesinde 4 farklı kümeleme algoritması "
        "(SimpleKMeans, EM, HierarchicalClusterer [Ward] ve FarthestFirst) k=2 parametresiyle çalıştırılarak kıyaslanmıştır:"
    )

    cl_rows = []
    for r in SUMMARY["clustering"]["results"]:
        cl_rows.append([
            f"weka.clusterers.{r['Algoritma']}",
            f"{r['Kume0_Sayi']} / {r['Kume1_Sayi']}",
            f"%{r['Sinif_Eslesme_Yuzde']:.2f}",
            f"%{r['Hata_Yuzde']:.2f}",
            str(r["Ek_Metrik"]),
        ])
    add_table(
        doc,
        ["Weka Kümeleme Algoritması (k=2)", "Küme0 / Küme1", "Sınıf Eşleşme", "Kümeleme Hatası", "Weka İçsel Metrik"],
        cl_rows,
        [5.6, 2.5, 2.5, 2.7, 3.3],
        font_size=9.4,
        center_cols={1, 2, 3, 4},
    )

    add_p(
        doc,
        "Karşılaştırma sonucunda en yüksek sınıf-küme eşleşmesini (%70.98) ve en düşük küme içi kareler toplamı hatasını "
        "(Within cluster sum of squared errors = 1117.0, 4 iterasyonda yakınsama) sağlayan SimpleKMeans (-N 2 -S 42) algoritması "
        "seçilmiştir. SimpleKMeans merkez profillerine bakıldığında: cluster1 (n=226, %79) ağırlıklı olarak menopoz sonrası (ge40), "
        "düşük lenf tutulumlu (inv-nodes=0-2), kapsül tutulumu olmayan (node-caps=no) ve orta maligniteli (deg-malig=2) düşük riskli "
        "hastaları; cluster2 (n=60, %21) ise premenopozal, ileri lenf tutulumlu (inv-nodes=3-5), kapsül tutulumu pozitif "
        "(node-caps=yes) ve en yüksek malignite dereceli (deg-malig=3) yüksek riskli hastaları temsil etmektedir."
    )

    add_fig(
        doc,
        os.path.join(SHOT_DIR, "02_weka_cluster_SimpleKMeans.png"),
        "Şekil 2: Weka Explorer — Cluster sekmesinde SimpleKMeans (-N 2 -S 42) çıktısı, küme merkezleri ve küme dağılımı (226 / 60)."
    )

    add_p(
        doc,
        "Seçilen SimpleKMeans modeli, Weka'nın weka.filters.unsupervised.attribute.AddCluster (-W \"weka.clusterers.SimpleKMeans "
        "-N 2 -S 42\") filtresi aracılığıyla veri setine uygulanmış ve son sütuna yeni hedef çıktı sütunu ('cluster': cluster1 / "
        "cluster2) eklenerek breast_cancer_clustered.arff dosyası oluşturulmuştur."
    )

    add_fig(
        doc,
        os.path.join(SHOT_DIR, "03_weka_preprocess_clustered.png"),
        "Şekil 3: Weka AddCluster filtresi sonrası Preprocess sekmesinde oluşturulan 'cluster' çıktı sütunu (cluster1: 226, cluster2: 60)."
    )

    # BÖLÜM 3 & 5
    add_h(doc, "3. DENETİMLİ SINIFLANDIRMA VE RMSE / ROC / DOĞRULUK KARŞILAŞTIRMASI (ADIM 3 & 5)", 1)
    add_p(
        doc,
        "Kümeleme ile oluşturulan 'cluster' çıktı sütunu hedef değişken olarak atanmış ve Weka 3.9.6 Classify sekmesinde "
        "7 farklı denetimli sınıflandırma algoritması 10-Katlı Katmanlı Çapraz Doğrulama (10-Fold Stratified Cross-Validation, "
        "seed=42) ile eğitilmiştir. Tüm modellerin Weka tarafından hesaplanan Doğruluk (Correctly Classified Instances %), "
        "RMSE (Root Mean Squared Error), ROC Area (Weighted Avg.), F1-Skoru ve Kappa istatistikleri aşağıda karşılaştırılmıştır:"
    )

    clf_rows = []
    for r in SUMMARY["classification"]["results"]:
        clf_rows.append([
            r["Model"],
            f"%{r['Dogruluk_Yuzde']:.2f}",
            f"{r['RMSE']:.4f}",
            f"{r['ROC_AUC']:.3f}",
            f"{r['F1_Score']:.3f}",
            f"{r['Kappa']:.4f}",
            f"{r['Dogru_Sayi']} / {r['Hatali_Sayi']}",
        ])
    add_table(
        doc,
        ["Weka Sınıflandırma Modeli", "Doğruluk (%)", "RMSE", "ROC Area", "F1-Skoru", "Kappa", "Doğru / Hata"],
        clf_rows,
        [4.8, 2.1, 1.8, 1.9, 1.8, 1.9, 2.3],
        font_size=9.4,
        center_cols={1, 2, 3, 4, 5, 6},
    )

    add_bullet(
        doc,
        "En Yüksek Doğruluk ve En Düşük RMSE — SMO (SVM):",
        "%98.25 doğruluk (281/286 doğru, yalnızca 5 hata), 0.1322 RMSE, 0.977 ROC Area ve 0.9476 Kappa ile genel sıralamada "
        "birinci olmuştur. SimpleKMeans'in doğrusal/hiper-düzlem tabanlı küme sınırını maksimum marj prensibiyle en başarılı "
        "biçimde öğrenen modeldir."
    )
    add_bullet(
        doc,
        "En Yüksek ROC Area — MultilayerPerceptron (MLP):",
        "0.999 ROC Area ile sınıf olasılık sıralamasında neredeyse kusursuz ayrıştırma sağlamış; %97.90 doğruluk (280/286) ve "
        "0.1372 RMSE ile SMO'yu çok yakından izlemiştir."
    )
    add_bullet(
        doc,
        "Diğer Modellerin Değerlendirmesi:",
        "Logistic (%96.50, RMSE=0.1857, ROC=0.989) güçlü bir doğrusal model performansı sergilerken; NaiveBayes (%90.91, ROC=0.952), "
        "RandomForest (%89.86, ROC=0.949) ve IBk k=5 (%88.46, ROC=0.952) orta-yüksek grupta yer almıştır. J48 karar ağacı "
        "(%86.71, RMSE=0.3419, ROC=0.727) eksen-paralel bölünmeler nedeniyle K-Means'in çok öznitelikli mesafe sınırını yakalamakta "
        "diğer modellere göre daha yüksek hata üretmiştir."
    )

    add_fig(
        doc,
        os.path.join(CHART_DIR, "01_weka_metrik_karsilastirma.png"),
        "Şekil 4: Weka 3.9.6 ile elde edilen 7 sınıflandırıcının Doğruluk (%), ROC Area ve RMSE karşılaştırma grafiği."
    )
    add_fig(
        doc,
        os.path.join(SHOT_DIR, "04_weka_classify_SMO.png"),
        "Şekil 5: Weka Explorer — Classify sekmesinde en başarılı model SMO (SVM) 10-Katlı CV çıktısı (%98.25, RMSE=0.1322, ROC=0.977)."
    )
    add_fig(
        doc,
        os.path.join(SHOT_DIR, "05_weka_classify_MLP.png"),
        "Şekil 6: Weka Explorer — Classify sekmesinde en yüksek ROC Area (0.999) skoruna sahip MultilayerPerceptron çıktısı."
    )
    add_fig(
        doc,
        os.path.join(SHOT_DIR, "07_weka_roc_curve_MLP.png"),
        "Şekil 7: Weka ThresholdVisualizePanel — MultilayerPerceptron modeline ait gerçek Weka ROC Eğrisi (Area under ROC = 0.9990)."
    )
    add_fig(
        doc,
        os.path.join(SHOT_DIR, "08_weka_j48_tree.png"),
        "Şekil 8: Weka TreeVisualizer — J48 algoritmasının kümeleme çıktısı üzerinde öğrendiği karar ağacı yapısı."
    )

    add_h(doc, "3.1. Ek Referans: Orijinal Klinik 'Class' Sütunu Üzerinde Weka Kıyaslaması", 2)
    add_p(
        doc,
        "Kümeleme ile elde edilen 'cluster' hedefinin ayrışabilirliğini orijinal klinik etiketle kıyaslamak amacıyla aynı "
        "7 Weka sınıflandırıcısı orijinal breast_cancer.arff üzerinde de 10-katlı CV ile çalıştırılmıştır. Orijinal klinik "
        "etikette doğruluklar %66.08–%74.48, RMSE değerleri 0.4317–0.5177 ve ROC Area değerleri 0.585–0.701 aralığında kalmıştır "
        "(literatür sonuçlarıyla uyumludur)."
    )
    orig_rows = [[r["Model"], f"%{r['Dogruluk_Yuzde']:.2f}", f"{r['RMSE']:.4f}", f"{r['ROC_AUC']:.3f}"]
                 for r in SUMMARY["classification"]["orig_reference"]]
    add_table(doc, ["Weka Modeli (Orijinal 'Class' Referansı)", "Doğruluk (%)", "RMSE", "ROC Area"],
              orig_rows, [7.6, 3.0, 3.0, 3.0], font_size=9.2, center_cols={1, 2, 3})

    # BÖLÜM 4: '?' İLE TAHMİNLEME (ADIM 4)
    add_h(doc, "4. VERİ SETİNİN SONUNA '?' KOYARAK WEKA İLE ÇIKTI TAHMİNİ (ADIM 4)", 1)
    up = SUMMARY["unknown_prediction"]
    add_p(
        doc,
        f"Adım 4 kapsamında, breast_cancer_clustered.arff veri seti ilk {up['n_train']} kayıt eğitim seti "
        f"(breast_cancer_train.arff) ve son {up['n_test']} kayıt bilinmeyen test seti (breast_cancer_test_unknown.arff) "
        "olacak şekilde ikiye ayrılmıştır. Test setindeki 30 kaydın son sütunundaki küme etiketi silinerek yerine Weka'nın "
        "bilinmeyen değer simgesi olan '?' yerleştirilmiştir. Eğitim setinde eğitilip kaydedilen en iyi Weka modeli "
        "(SMO — best_weka_classifier.model), Weka'nın 'Supplied test set' ve 'PlainText Output Predictions' özelliği ile "
        "bu 30 '?' satırını tahmin etmiştir."
    )

    add_code(
        doc,
        "Weka Girdi Dosyası Örneği: breast_cancer_test_unknown.arff (Son Sütunda '?' Bulunan İlk 5 Satır)",
        "@attribute cluster {cluster1,cluster2}\n"
        "@data\n"
        "50-59,ge40,40-44,0-2,no,2,left,left_low,no,?\n"
        "60-69,ge40,25-29,0-2,no,3,left,right_low,yes,?\n"
        "40-49,premeno,30-34,3-5,yes,2,right,left_low,no,?\n"
        "50-59,ge40,20-24,0-2,no,2,left,left_up,no,?\n"
        "70-79,ge40,20-24,0-2,no,3,left,left_up,no,?"
    )

    add_fig(
        doc,
        os.path.join(SHOT_DIR, "06_weka_predict_question_mark.png"),
        "Şekil 9: Weka Explorer — Supplied test set (breast_cancer_test_unknown.arff) ile '?' etiketli 30 kaydın tahmin çıktısı."
    )

    add_p(
        doc,
        f"Weka SMO modeli, '?' ile maskelenmiş 30 test kaydının {up['correct_count']} tanesini doğru tahmin etmiştir "
        f"(Test Doğruluğu: %{up['accuracy_pct']:.2f}, Test RMSE: {up['rmse']:.4f}, Test ROC Area: {up['roc_auc']:.3f}). "
        "Tahmin sonuçları breast_cancer_predicted.arff ve weka_tahmin_sonuclari_soru_isareti.csv dosyalarına kaydedilmiştir. "
        "Aşağıda ilk 12 test kaydının Weka tahmin çıktıları ve gerçek etiket doğrulamaları yer almaktadır:"
    )

    p_rows = []
    for _, row in df_pred.head(12).iterrows():
        p_rows.append([
            str(row["Kayit_No"]),
            str(row["age"]),
            str(row["inv_nodes"]),
            str(row["deg_malig"]),
            "?",
            str(row["Weka_Tahmin"]),
            str(row["Gercek_Kume"]),
            str(row["Durum"]),
        ])
    add_table(
        doc,
        ["Kayıt", "Yaş", "Lenf (inv-nodes)", "Malignite", "Girdi", "Weka Tahmini", "Gerçek Küme", "Durum"],
        p_rows,
        [1.5, 1.8, 2.7, 1.8, 1.3, 2.6, 2.6, 2.3],
        font_size=9.0,
        center_cols={0, 1, 2, 3, 4, 5, 6, 7},
    )

    # BÖLÜM 5: SONUÇ
    add_h(doc, "5. SONUÇ VE DEĞERLENDİRME", 1)
    add_bullet(
        doc,
        "Weka Kümeleme Başarısı:",
        "SimpleKMeans (-N 2 -S 42) algoritması, orijinal sınıf etiketi gizlendiği halde hastaları klinik olarak anlamlı iki "
        "risk kümesine (cluster1: 226, cluster2: 60) %70.98 sınıf eşleşmesiyle ayırmış ve AddCluster filtresi ile hedef sütunu üretmiştir."
    )
    add_bullet(
        doc,
        "Weka Sınıflandırma Liderleri:",
        "7 Weka sınıflandırıcısı içinde SMO (SVM) %98.25 doğruluk ve 0.1322 RMSE ile en düşük hata oranına ulaşırken; "
        "MultilayerPerceptron 0.999 ROC Area ile en yüksek ayrıştırma gücünü elde etmiştir."
    )
    add_bullet(
        doc,
        "'?' Etiketli Bilinmeyen Veri Tahmini:",
        "Son 30 kaydın çıktı sütununa '?' konularak oluşturulan test setinde SMO modeli 29/30 (%96.67) isabet oranı, 0.1826 RMSE "
        "ve 0.944 ROC Area ile yüksek genelleme başarımı kanıtlamıştır."
    )

    out_docx = os.path.join(BASE_DIR, "YZM503_Breast_Cancer_Weka_Raporu.docx")
    doc.save(out_docx)
    print("WEKA WORD RAPORU OLUSTURULDU:", out_docx)


if __name__ == "__main__":
    build_report()
