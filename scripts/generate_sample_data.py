"""Generate the synthetic sample dataset data/paper_abstracts.csv (63 rows).

All papers are SYNTHETIC (built from templates). They are not real publications,
so there are no real authors, DOIs or confidential data.
Run:  python scripts/generate_sample_data.py
"""
import csv
import random
from pathlib import Path

random.seed(56)

T = {
 "Machine Learning": dict(
  venues=["Machine Learning Journal", "IEEE Access"], kw=["machine learning", "classification"],
  problems=[("Imbalanced Tabular Datasets", "Class imbalance in tabular datasets often causes models to ignore rare but important cases."),
            ("Small Labelled Datasets", "Training accurate models with only a few hundred labelled samples remains difficult."),
            ("Concept Drift in Streaming Data", "Data distributions change over time, which silently degrades deployed models."),
            ("Explainable Predictions", "Practitioners need to understand why a model made a particular prediction.")],
  methods=[("Cost-Sensitive Gradient Boosting", "we combine gradient boosting with cost-sensitive loss weighting and compare it with standard resampling baselines"),
           ("Transfer Learning", "we adapt a pretrained network to the target task using staged fine-tuning"),
           ("Online Ensemble Learning", "we propose an online ensemble that retrains lightweight learners as new data arrives"),
           ("Attention-Based Feature Attribution", "we introduce a feature attribution method built on attention weights and test it on public benchmarks")],
  outcomes=["Experiments on public datasets show consistent gains in F1-score over the baselines.",
            "The approach reduces training time while keeping accuracy close to the strongest baseline.",
            "Ablation studies confirm that each component contributes to the final performance."]),
 "Natural Language Processing": dict(
  venues=["ACL Anthology", "Computational Linguistics Journal"], kw=["NLP", "language models"],
  problems=[("Low-Resource Language Translation", "Machine translation quality drops sharply for languages with little parallel text."),
            ("Fake News Detection", "Misleading news spreads quickly and is hard to verify manually."),
            ("Customer Review Sentiment", "Businesses receive thousands of reviews that are costly to read manually."),
            ("Long Document Summarisation", "Readers struggle to extract the key points from long reports.")],
  methods=[("Multilingual Transformers", "we fine-tune a multilingual transformer and share representations across related languages"),
           ("Retrieval-Augmented Generation", "we pair a language model with a retrieval step that grounds outputs in source documents"),
           ("Prompt-Based Few-Shot Learning", "we design prompts that let a large language model adapt from a handful of examples"),
           ("Hierarchical Attention Networks", "we use hierarchical attention to model both sentence-level and document-level structure")],
  outcomes=["The system outperforms strong baselines on standard language benchmarks.",
            "Human evaluators rated the outputs as more fluent and faithful than baseline outputs.",
            "Error analysis shows the remaining mistakes are mostly caused by ambiguous or noisy text."]),
 "Computer Vision": dict(
  venues=["Pattern Recognition Letters", "Image and Vision Computing"], kw=["computer vision", "image analysis"],
  problems=[("Crop Disease Recognition", "Farmers need fast and reliable identification of plant diseases from leaf photographs."),
            ("Low-Light Object Detection", "Detection accuracy falls when images are captured in poor lighting."),
            ("Real-Time Traffic Monitoring", "Cities need vehicle counting from camera feeds without heavy hardware."),
            ("Industrial Defect Inspection", "Manual inspection of manufactured parts is slow and inconsistent.")],
  methods=[("Lightweight Convolutional Networks", "we design a compact convolutional network suitable for edge devices"),
           ("Vision Transformers", "we apply a vision transformer with augmentation tailored to the domain"),
           ("Image Enhancement Preprocessing", "we add a learned enhancement stage before the detector"),
           ("Self-Supervised Pretraining", "we pretrain on unlabelled images and then fine-tune with limited labels")],
  outcomes=["The model reaches competitive accuracy while running in real time on modest hardware.",
            "Results on a newly collected image set show clear improvement over conventional baselines.",
            "Visualisation of attention maps indicates the model focuses on relevant regions."]),
 "Wireless Communication": dict(
  venues=["IEEE Transactions on Communications", "IEEE Wireless Communications Letters"], kw=["wireless", "5G"],
  problems=[("5G Channel Estimation", "Accurate channel estimation is difficult in fast-fading millimetre-wave links."),
            ("Spectrum Sensing in Cognitive Radio", "Secondary users must detect idle spectrum reliably at low signal-to-noise ratio."),
            ("Interference in Dense Networks", "Dense small-cell deployments suffer from strong inter-cell interference."),
            ("Energy-Efficient Relaying", "Battery-limited relay nodes need to forward data with minimal energy.")],
  methods=[("Deep Learning Estimators", "we train a neural estimator on simulated channel realisations"),
           ("MIMO Beamforming Optimisation", "we formulate a beamforming optimisation for multi-antenna transmitters and solve it with a low-complexity algorithm"),
           ("Reinforcement Learning Resource Allocation", "we use reinforcement learning to allocate power and bandwidth adaptively"),
           ("Cooperative Communication Protocol", "we design a cooperative protocol in which nearby nodes assist each other's transmissions")],
  outcomes=["Simulation results show lower bit error rate than conventional schemes.",
            "The proposed scheme improves throughput and reduces energy consumption in simulated networks.",
            "Complexity analysis shows the method is practical for real-time deployment."]),
 "Internet of Things": dict(
  venues=["IEEE Internet of Things Journal", "Sensors"], kw=["IoT", "sensor networks"],
  problems=[("Smart Irrigation", "Water is wasted when irrigation is not matched to actual soil conditions."),
            ("Industrial Equipment Monitoring", "Unplanned machine failures cause costly downtime."),
            ("Smart Home Energy Management", "Households lack visibility into which appliances consume the most power."),
            ("Urban Air Quality Sensing", "Fixed monitoring stations cover only a small part of a city.")],
  methods=[("Low-Power Sensor Networks", "we deploy a network of low-power wireless sensors reporting to a gateway"),
           ("MQTT Cloud Dashboards", "we build an MQTT-based pipeline that streams readings to a cloud dashboard"),
           ("Edge Analytics", "we run lightweight analytics directly on edge devices to reduce latency"),
           ("LoRaWAN Deployment", "we evaluate a long-range LoRaWAN deployment for wide-area coverage")],
  outcomes=["A field trial confirms stable operation over several weeks.",
            "The system lowers resource usage compared with a manual baseline.",
            "Battery-life estimates indicate multi-month operation on small cells."]),
 "Signal Processing": dict(
  venues=["Signal Processing Journal", "International Conference on Signal Processing"], kw=["signal processing", "filtering"],
  problems=[("Vibration Signal Denoising", "Vibration recordings from rotating machinery contain heavy noise."),
            ("Speech Enhancement", "Speech recorded in noisy environments is hard to understand."),
            ("Radar Target Detection", "Weak targets are buried in clutter and noise."),
            ("Audio Source Separation", "Mixed audio recordings must be separated into individual sources.")],
  methods=[("Wavelet Denoising", "we apply adaptive wavelet thresholding to suppress noise while preserving signal edges"),
           ("Adaptive Filtering", "we use an adaptive filter whose coefficients update with a variable step size"),
           ("Sparse Signal Recovery", "we recover the signal from compressed measurements using sparse optimisation"),
           ("Time-Frequency Analysis", "we analyse the signal with a time-frequency representation that tracks changing frequencies")],
  outcomes=["Signal-to-noise ratio improves noticeably compared with classical filters.",
            "The method preserves important signal features better than the baselines.",
            "Computation cost stays low enough for real-time processing."]),
 "Embedded Systems": dict(
  venues=["Journal of Embedded Systems", "ACM Transactions on Embedded Computing"], kw=["embedded systems", "firmware"],
  problems=[("Battery-Powered Wearables", "Wearable devices must run for days on a very small battery."),
            ("Real-Time Motor Control", "Motor controllers must meet strict timing deadlines."),
            ("Field Firmware Updates", "Updating firmware on deployed devices is risky and bandwidth-limited."),
            ("Machine Learning on Microcontrollers", "Running neural networks on microcontrollers is limited by memory and compute.")],
  methods=[("Dynamic Power Management", "we implement dynamic voltage scaling and sleep scheduling on an ARM Cortex-M board"),
           ("RTOS Task Scheduling", "we design a priority-based task schedule on a real-time operating system"),
           ("FPGA Hardware Acceleration", "we offload the compute-heavy stage to an FPGA accelerator"),
           ("Model Quantisation", "we quantise the model to eight-bit integers and fit it into limited flash memory")],
  outcomes=["Measurements on the prototype board show lower power draw than the baseline firmware.",
            "All timing deadlines were met in stress tests on the hardware.",
            "The implementation uses little memory and is released as a reusable library."]),
 "Cybersecurity": dict(
  venues=["Computers & Security", "IEEE Transactions on Information Forensics and Security"], kw=["security", "attack detection"],
  problems=[("Network Intrusion Detection", "Attacks on enterprise networks evolve faster than rule-based detectors."),
            ("Phishing Website Detection", "Phishing sites imitate legitimate pages and trick users into sharing credentials."),
            ("IoT Firmware Vulnerabilities", "Many connected devices ship with known weaknesses that are never patched."),
            ("Ransomware Early Warning", "Ransomware encrypts files quickly, leaving little time to respond.")],
  methods=[("Anomaly Detection Autoencoders", "we train an autoencoder on normal traffic and flag deviations as anomalies"),
           ("Feature-Based URL Classification", "we extract lexical and host-based features from URLs and train a classifier"),
           ("Lightweight Authentication Protocol", "we propose a lightweight authentication protocol suited to constrained devices"),
           ("Behavioural Monitoring", "we monitor file-system behaviour to detect suspicious activity early")],
  outcomes=["The detector achieves a high detection rate with few false alarms on benchmark data.",
            "Security analysis shows resistance to common replay and impersonation attacks.",
            "The overhead on the protected system is small."]),
 "Healthcare AI": dict(
  venues=["Journal of Biomedical Informatics", "Artificial Intelligence in Medicine"], kw=["healthcare", "clinical AI"],
  problems=[("Diabetic Retinopathy Screening", "Specialists are scarce in rural clinics, delaying eye screening."),
            ("Chest X-ray Triage", "Radiologists face large backlogs of chest X-ray studies."),
            ("Early Sepsis Prediction", "Sepsis must be recognised early to improve patient outcomes."),
            ("Remote Patient Monitoring", "Patients with chronic conditions need monitoring outside hospitals.")],
  methods=[("Convolutional Screening Models", "we train convolutional models on de-identified public image datasets"),
           ("Time-Series Risk Scoring", "we build a risk score from vital-sign time series using recurrent networks"),
           ("Federated Learning", "we train across hospitals with federated learning so that raw patient data never leaves each site"),
           ("Wearable Sensor Analytics", "we analyse wearable sensor streams to flag abnormal patterns")],
  outcomes=["Results on public datasets indicate performance comparable to published baselines.",
            "The approach gives clinicians an interpretable risk indicator to support, not replace, their decisions.",
            "Limitations include dataset bias and the need for prospective clinical validation."]),
}


def make(topic_p, topic_m, k):
    P, M = T[topic_p], T[topic_m]
    prob = P["problems"][k % 4]
    meth = M["methods"][(k + k // 4) % 4]
    abstract = (f"{prob[1]} In this work, {meth[1]}. "
                f"{M['outcomes'][k % 3]} {M['outcomes'][(k + 1) % 3]}")
    return dict(title=f"{meth[0]} for {prob[0]}", year=random.randint(2019, 2025),
                venue=random.choice(M["venues"]), abstract=abstract,
                keywords=", ".join(M["kw"] + [meth[0].lower()]))


rows = []
for topic in T:                                   # 9 topics x 6 papers = 54
    for k in range(6):
        rows.append(make(topic, topic, k))

for a, b, k in [("Computer Vision", "Healthcare AI", 1), ("Signal Processing", "Healthcare AI", 2),
                ("Internet of Things", "Cybersecurity", 0), ("Machine Learning", "Wireless Communication", 3),
                ("Natural Language Processing", "Healthcare AI", 0), ("Embedded Systems", "Internet of Things", 1)]:
    rows.append(make(a, b, k))                    # 6 cross-topic papers

# Edge cases: two papers OUTSIDE the taxonomy and one VERY LONG abstract
rows.append(dict(title="Soil Microbial Diversity in Organic Paddy Fields", year=2022, venue="Journal of Agronomy",
                 abstract="This study compares soil microbial communities in organic and conventional paddy fields across two growing seasons. "
                          "Samples were analysed for bacterial richness and nutrient cycling activity. Organic plots showed higher microbial diversity "
                          "and better nitrogen retention, suggesting benefits for long-term soil health.",
                 keywords="soil, agronomy, rice"))
rows.append(dict(title="Trade Networks of Medieval Coastal Cities", year=2020, venue="Journal of Economic History",
                 abstract="We examine how merchant families connected medieval coastal cities through shipping routes and credit arrangements. "
                          "Using surviving trade ledgers, the paper argues that informal trust networks mattered as much as formal guild rules in shaping regional commerce.",
                 keywords=""))
long_text = " ".join(make("Machine Learning", "Machine Learning", k)["abstract"] for k in range(12))
rows.append(dict(title="A Broad Study of Learning Methods Across Imbalanced, Small and Streaming Data", year=2024,
                 venue="Machine Learning Journal", abstract=long_text, keywords="machine learning, survey"))

random.shuffle(rows)
for i, r in enumerate(rows, start=1):
    r["paper_id"] = f"P{i:03d}"
    if i % 7 == 0:
        r["keywords"] = ""                         # keywords may be blank

out = Path(__file__).resolve().parent.parent / "data" / "paper_abstracts.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["paper_id", "title", "year", "venue", "abstract", "keywords"])
    w.writeheader()
    w.writerows(rows)
print(f"Wrote {len(rows)} rows to {out}")
