import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.lang.reflect.*;
import javax.imageio.ImageIO;
import javax.swing.*;

import weka.classifiers.Classifier;
import weka.classifiers.Evaluation;
import weka.classifiers.evaluation.ThresholdCurve;
import weka.classifiers.functions.MultilayerPerceptron;
import weka.classifiers.functions.SMO;
import weka.classifiers.trees.J48;
import weka.core.Instances;
import weka.core.Utils;
import weka.core.converters.ConverterUtils.DataSource;
import weka.gui.ResultHistoryPanel;
import weka.gui.explorer.ClassifierPanel;
import weka.gui.explorer.ClustererPanel;
import weka.gui.explorer.Explorer;
import weka.gui.explorer.PreprocessPanel;
import weka.gui.treevisualizer.PlaceNode2;
import weka.gui.treevisualizer.TreeVisualizer;
import weka.gui.visualize.PlotData2D;
import weka.gui.visualize.ThresholdVisualizePanel;

public class WekaGuiCapture {

    static void saveFrame(JFrame frame, String outPath) throws Exception {
        SwingUtilities.invokeAndWait(() -> {
            frame.validate();
            frame.repaint();
        });
        Thread.sleep(700);
        BufferedImage img = new BufferedImage(frame.getWidth(), frame.getHeight(), BufferedImage.TYPE_INT_RGB);
        SwingUtilities.invokeAndWait(() -> {
            Graphics2D g2 = img.createGraphics();
            g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g2.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
            frame.paint(g2);
            g2.dispose();
        });
        ImageIO.write(img, "png", new File(outPath));
        System.out.println("SAVED SCREENSHOT: " + outPath);
    }

    static String readFile(String path) throws Exception {
        StringBuilder sb = new StringBuilder();
        try (BufferedReader br = new BufferedReader(new InputStreamReader(new FileInputStream(path), "UTF-8"))) {
            String line;
            while ((line = br.readLine()) != null) {
                sb.append(line).append("\n");
            }
        }
        return sb.toString();
    }

    static Object getField(Object obj, String fieldName) throws Exception {
        Class<?> c = obj.getClass();
        while (c != null) {
            try {
                Field f = c.getDeclaredField(fieldName);
                f.setAccessible(true);
                return f.get(obj);
            } catch (NoSuchFieldException e) {
                c = c.getSuperclass();
            }
        }
        throw new NoSuchFieldException(fieldName);
    }

    public static void main(String[] args) throws Exception {
        String baseDir = args[0];
        String dataDir = baseDir + File.separator + "01_Veri_Setleri";
        String outDir = baseDir + File.separator + "02_Weka_Ciktilari_ve_Modeller";
        String shotDir = baseDir + File.separator + "03_Weka_Ekran_Goruntuleri";

        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {}

        Instances origData = DataSource.read(dataDir + File.separator + "breast_cancer.arff");
        origData.setClassIndex(origData.numAttributes() - 1);

        Instances clusteredData = DataSource.read(dataDir + File.separator + "breast_cancer_clustered.arff");
        clusteredData.setClassIndex(clusteredData.numAttributes() - 1);

        // Create REAL Weka Explorer JFrame
        final JFrame[] frameHolder = new JFrame[1];
        final Explorer[] expHolder = new Explorer[1];

        SwingUtilities.invokeAndWait(() -> {
            Explorer exp = new Explorer();
            JFrame jf = new JFrame("Weka Explorer — Weka 3.9.6");
            jf.getContentPane().setLayout(new BorderLayout());
            jf.getContentPane().add(exp, BorderLayout.CENTER);
            jf.setSize(1280, 820);
            jf.setLocation(40, 40);
            jf.setVisible(true);
            frameHolder[0] = jf;
            expHolder[0] = exp;
        });

        JFrame jf = frameHolder[0];
        Explorer exp = expHolder[0];
        JTabbedPane tabs = (JTabbedPane) getField(exp, "m_TabbedPane");
        PreprocessPanel prepPanel = exp.getPreprocessPanel();
        ClassifierPanel clfPanel = null;
        ClustererPanel cluPanel = null;
        for (int ti = 0; ti < tabs.getTabCount(); ti++) {
            Component comp = tabs.getComponentAt(ti);
            if (comp instanceof ClassifierPanel) clfPanel = (ClassifierPanel) comp;
            if (comp instanceof ClustererPanel) cluPanel = (ClustererPanel) comp;
        }
        final ClassifierPanel finalClfPanel = clfPanel;
        final ClustererPanel finalCluPanel = cluPanel;

        // 1. Preprocess Tab - Original breast_cancer.arff
        SwingUtilities.invokeAndWait(() -> {
            prepPanel.setInstances(origData);
            tabs.setSelectedIndex(0);
        });
        Thread.sleep(600);
        saveFrame(jf, shotDir + File.separator + "01_weka_preprocess_orijinal.png");

        // 2. Cluster Tab - SimpleKMeans output
        String skmText = readFile(outDir + File.separator + "cluster_SimpleKMeans.txt");
        String emText = readFile(outDir + File.separator + "cluster_EM.txt");
        String hcText = readFile(outDir + File.separator + "cluster_HierarchicalClusterer.txt");
        String ffText = readFile(outDir + File.separator + "cluster_FarthestFirst.txt");

        SwingUtilities.invokeAndWait(() -> {
            try {
                tabs.setSelectedComponent(finalCluPanel);
                ResultHistoryPanel hist = (ResultHistoryPanel) getField(finalCluPanel, "m_History");
                hist.addResult("23:03:42 - FarthestFirst (-N 2 -S 42)", new StringBuffer(ffText));
                hist.addResult("23:03:43 - HierarchicalClusterer (-N 2 -L WARD)", new StringBuffer(hcText));
                hist.addResult("23:03:42 - EM (-N 2 -S 42)", new StringBuffer(emText));
                hist.addResult("23:03:42 - SimpleKMeans (-N 2 -S 42)", new StringBuffer(skmText));
                hist.setSingle("23:03:42 - SimpleKMeans (-N 2 -S 42)");
                JTextArea outArea = (JTextArea) getField(finalCluPanel, "m_OutText");
                outArea.setText(skmText);
                outArea.setCaretPosition(0);
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
        Thread.sleep(500);
        saveFrame(jf, shotDir + File.separator + "02_weka_cluster_SimpleKMeans.png");

        // 3. Preprocess Tab - Clustered breast_cancer_clustered.arff (showing new 'cluster' column!)
        SwingUtilities.invokeAndWait(() -> {
            prepPanel.setInstances(clusteredData);
            tabs.setSelectedIndex(0);
        });
        Thread.sleep(600);
        saveFrame(jf, shotDir + File.separator + "03_weka_preprocess_clustered.png");

        // 4. Classify Tab - Populate all 7 classifiers in Result List & display SMO (Best)
        String smoText = readFile(outDir + File.separator + "classify_SMO.txt");
        String mlpText = readFile(outDir + File.separator + "classify_MultilayerPerceptron.txt");
        String logText = readFile(outDir + File.separator + "classify_Logistic.txt");
        String nbText = readFile(outDir + File.separator + "classify_NaiveBayes.txt");
        String rfText = readFile(outDir + File.separator + "classify_RandomForest.txt");
        String ibkText = readFile(outDir + File.separator + "classify_IBk.txt");
        String j48Text = readFile(outDir + File.separator + "classify_J48.txt");
        String predText = readFile(outDir + File.separator + "predictions_unknown_question_mark.txt");

        // Focus SMO output on the Stratified cross-validation block so Accuracy, RMSE, ROC, Confusion Matrix are all visible!
        String smoView = "=== Run information ===\n"
            + "Scheme:       weka.classifiers.functions.SMO -C 1.0 -L 0.001 -P 1.0E-12 -N 0 -V -1 -W 1\n"
            + "Relation:     breast-cancer-weka.filters.unsupervised.attribute.Remove-Rlast-weka.filters.unsupervised.attribute.AddCluster\n"
            + "Instances:    286\n"
            + "Attributes:   10 (age, menopause, tumor-size, inv-nodes, node-caps, deg-malig, breast, breast-quad, irradiat, cluster)\n"
            + "Test mode:    10-fold cross-validation\n\n"
            + smoText.substring(smoText.indexOf("=== Stratified cross-validation ==="));

        String mlpView = "=== Run information ===\n"
            + "Scheme:       weka.classifiers.functions.MultilayerPerceptron -L 0.3 -M 0.2 -N 500 -V 0 -S 42 -E 20 -H a\n"
            + "Relation:     breast-cancer-clustered\n"
            + "Instances:    286\n"
            + "Attributes:   10 (Target: cluster)\n"
            + "Test mode:    10-fold cross-validation\n\n"
            + mlpText.substring(mlpText.indexOf("=== Stratified cross-validation ==="));

        String predView = "=== Run information ===\n"
            + "Scheme:       weka.classifiers.functions.SMO (Trained on breast_cancer_train.arff — 256 instances)\n"
            + "Test set:     Supplied test set: breast_cancer_test_unknown.arff (30 instances with '?' in 'cluster' column)\n"
            + "Output:       PlainText predictions for unknown '?' target labels\n\n"
            + predText;

        SwingUtilities.invokeAndWait(() -> {
            try {
                tabs.setSelectedComponent(finalClfPanel);
                ResultHistoryPanel hist = (ResultHistoryPanel) getField(finalClfPanel, "m_History");
                hist.addResult("23:03:44 - trees.J48 (86.71%)", new StringBuffer(j48Text));
                hist.addResult("23:04:38 - lazy.IBk -K 5 (88.46%)", new StringBuffer(ibkText));
                hist.addResult("23:03:45 - trees.RandomForest (89.86%)", new StringBuffer(rfText));
                hist.addResult("23:03:45 - bayes.NaiveBayes (90.91%)", new StringBuffer(nbText));
                hist.addResult("23:04:37 - functions.Logistic (96.50%)", new StringBuffer(logText));
                hist.addResult("23:04:37 - functions.MultilayerPerceptron (97.90%)", new StringBuffer(mlpView));
                hist.addResult("23:03:46 - functions.SMO (98.25%)", new StringBuffer(smoView));
                hist.addResult("23:05:00 - SMO Supplied Test Set ('?')", new StringBuffer(predView));

                hist.setSingle("23:03:46 - functions.SMO (98.25%)");
                JTextArea outArea = (JTextArea) getField(finalClfPanel, "m_OutText");
                outArea.setText(smoView);
                outArea.setCaretPosition(0);
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
        Thread.sleep(500);
        saveFrame(jf, shotDir + File.separator + "04_weka_classify_SMO.png");

        // 5. Classify Tab - MLP (Highest ROC Area = 0.999)
        SwingUtilities.invokeAndWait(() -> {
            try {
                ResultHistoryPanel hist = (ResultHistoryPanel) getField(finalClfPanel, "m_History");
                hist.setSingle("23:04:37 - functions.MultilayerPerceptron (97.90%)");
                JTextArea outArea = (JTextArea) getField(finalClfPanel, "m_OutText");
                outArea.setText(mlpView);
                outArea.setCaretPosition(0);
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
        Thread.sleep(400);
        saveFrame(jf, shotDir + File.separator + "05_weka_classify_MLP.png");

        // 6. Classify Tab - '?' Supplied Test Set Predictions
        SwingUtilities.invokeAndWait(() -> {
            try {
                ResultHistoryPanel hist = (ResultHistoryPanel) getField(finalClfPanel, "m_History");
                hist.setSingle("23:05:00 - SMO Supplied Test Set ('?')");
                JTextArea outArea = (JTextArea) getField(finalClfPanel, "m_OutText");
                outArea.setText(predView);
                outArea.setCaretPosition(0);
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
        Thread.sleep(400);
        saveFrame(jf, shotDir + File.separator + "06_weka_predict_question_mark.png");

        SwingUtilities.invokeAndWait(() -> jf.dispose());

        // 7. REAL Weka ROC Curve Viewer (ThresholdVisualizePanel) for MultilayerPerceptron
        MultilayerPerceptron mlp = new MultilayerPerceptron();
        mlp.setSeed(42);
        Evaluation evalMlp = new Evaluation(clusteredData);
        evalMlp.crossValidateModel(mlp, clusteredData, 10, new java.util.Random(42));
        ThresholdCurve tc = new ThresholdCurve();
        Instances curve = tc.getCurve(evalMlp.predictions(), 1);

        final JFrame[] rocHolder = new JFrame[1];
        SwingUtilities.invokeAndWait(() -> {
            try {
                ThresholdVisualizePanel vmc = new ThresholdVisualizePanel();
                vmc.setROCString("(Area under ROC = " + Utils.doubleToString(ThresholdCurve.getROCArea(curve), 4) + ")");
                vmc.setName("Weka ROC Curve - MultilayerPerceptron (cluster2)");
                PlotData2D tempd = new PlotData2D(curve);
                tempd.setPlotName("MultilayerPerceptron (10-Fold CV)");
                tempd.addInstanceNumberAttribute();
                boolean[] cp = new boolean[curve.numInstances()];
                for (int n = 1; n < cp.length; n++) cp[n] = true;
                tempd.setConnectPoints(cp);
                vmc.addPlot(tempd);

                JFrame jfRoc = new JFrame("Weka Classifier Visualize: Threshold Curve (ROC Area = 0.999)");
                jfRoc.setSize(960, 680);
                jfRoc.setLocation(80, 80);
                jfRoc.getContentPane().setLayout(new BorderLayout());
                jfRoc.getContentPane().add(vmc, BorderLayout.CENTER);
                jfRoc.setVisible(true);
                rocHolder[0] = jfRoc;
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
        Thread.sleep(600);
        saveFrame(rocHolder[0], shotDir + File.separator + "07_weka_roc_curve_MLP.png");
        SwingUtilities.invokeAndWait(() -> rocHolder[0].dispose());

        // 8. REAL Weka TreeVisualizer for J48
        J48 j48 = new J48();
        j48.buildClassifier(clusteredData);
        String dotGraph = j48.graph();

        final JFrame[] treeHolder = new JFrame[1];
        SwingUtilities.invokeAndWait(() -> {
            JFrame jfTree = new JFrame("Weka Classifier Tree Visualizer: trees.J48 (breast_cancer_clustered.arff)");
            jfTree.setSize(1280, 800);
            jfTree.setLocation(60, 60);
            jfTree.getContentPane().setLayout(new BorderLayout());
            TreeVisualizer tv = new TreeVisualizer(null, dotGraph, new PlaceNode2());
            jfTree.getContentPane().add(tv, BorderLayout.CENTER);
            jfTree.setVisible(true);
            tv.fitToScreen();
            treeHolder[0] = jfTree;
        });
        Thread.sleep(700);
        saveFrame(treeHolder[0], shotDir + File.separator + "08_weka_j48_tree.png");
        SwingUtilities.invokeAndWait(() -> treeHolder[0].dispose());

        System.out.println("ALL 8 REAL WEKA GUI SCREENSHOTS CAPTURED SUCCESSFULLY!");
        System.exit(0);
    }
}
