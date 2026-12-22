# CXR_Detecter

Chest X-ray classification (COVID-19, Lung Opacity, Normal, Viral Pneumonia) with a lightweight divergence-based CNN, plus a PyQt5 desktop prototype for running models on images.

This repository holds the code from my M.Sc. thesis at Istanbul Technical University and a small desktop app built around the trained models.

## Background

- **Thesis:** *Classification of Chest X-Rays by Divergence-Based Convolutional Neural Network*
- **Author:** Muhammed Nur Talha Kılıç
- **Advisor:** Prof. Dr. Tamer Ölmez
- **Institution:** Istanbul Technical University, Department of Electronics and Communication Engineering (M.Sc., April 2022, defended May 2022)
- **PDF:** [master_thesis.pdf](http://mntalha.github.io/files/master_thesis.pdf)

Most CNNs used for image classification have a fully connected (FCNN) classifier head with millions of parameters. The thesis asks whether that head is needed. It removes the head completely and trains only a convolutional feature extractor. Each class has a fixed target vector taken from a Walsh matrix. The result is a model with about 265K parameters that I compared against nine standard pretrained architectures on a 4-class chest X-ray dataset.

## Method

### Divergence-based CNN (thesis model)

The idea comes from divergence-based feature learning (thesis §3.4, building on Polat, Dokur and Ölmez). Good features have high **divergence**, defined as `tr(S⁻¹ · B)`, where `S` is the within-class scatter matrix and `B` is the between-class scatter matrix. Training aims to place each class at points in feature space that are as far from each other as possible.

How the model works:

1. **Class targets from a Walsh matrix.** The model builds a 16×16 Hadamard matrix recursively (`H₂ → H₄ → H₈ → H₁₆`). Then it replaces every `-1` with `0`, because the network uses ReLU and its outputs are non-negative. The rows are mutually orthogonal. Four of them are used as the target vectors for the four classes.
2. **Feature extractor only, no dense layers.** A stack of convolution → ReLU → batch norm → max-pool → dropout blocks. A final 4×4 convolution with 16 filters produces a 16-dimensional output, which is the same size as a Walsh vector.
3. **Loss.** The model is trained with mean squared error between the 16-d output and the Walsh vector of the true class.
4. **Prediction.** The predicted class is the one whose Walsh vector is closest to the output (minimum Euclidean distance). See `bul1` / `bul2` in `divergence_cnn/DivFE_cats_dogs1.py`.

Final hyperparameters reported in the thesis (Table 4.3):

| Hyperparameter | Value |
|---|---|
| Input | 128×128×1 (grayscale) |
| Conv layers | 6. Kernels are 5×5 with 50 filters. The last layer is 4×4 with 16 filters. |
| Optimizer | Adam, lr 3e-4, weight decay 3e-6 |
| Batch size / epochs | 64 / 30 |
| Dropout | keep rate 0.9 |
| Loss | Mean squared error |

The PyTorch version of this network is `model_decision/Model.py`. It has 1·50·25 + 4·50·50·25 + 50·16·16 conv weights plus batch-norm parameters, for a total of **264,582** parameters. This matches the thesis exactly. The trained weights are in `src/Models/model.p`.

The `divergence_cnn/` folder contains an earlier **TensorFlow 1.x (compat) prototype** of the same idea. It uses 7 conv layers, 256×256 inputs and Walsh-vector labels, and prints per-epoch accuracy and a confusion matrix. The file names say `cats_dogs` because the script was first adapted from a cats-vs-dogs template. The script itself points at the 4-class `COVID-19_Radiography_Dataset`.

### GoogLeNet (baseline)

GoogLeNet was one of the nine pretrained baselines in the thesis comparison. It was adapted to 128×128×1 inputs and a 4-neuron output. The trained checkpoint `src/Models/GoogLeNet_3e-4_3e-6.p` (lr 3e-4, weight decay 3e-6, based on the file name) is included so the app can load either model.

### Data

The thesis used the [COVID-19 Radiography Database (Kaggle)](https://www.kaggle.com/datasets/tawsifurrahman/covid19-radiography-database), version 4. It has 21,165 images in total: 3,616 COVID-19, 6,012 Lung Opacity, 10,192 Normal and 1,345 Viral Pneumonia. The images were cleaned and converted to grayscale at 128×128. Augmentation was used to balance the classes. The data was then split 70% / 20% / 10% into train, test and validation sets (thesis §4.1). The dataset is **not** included in this repo.

## App

`main.py` starts a PyQt5 desktop prototype titled *"Detection of Covid-19 with Chest X-Ray Images"*.

Screens (`src/GUI/`, generated from Qt Designer `.ui` files):

- **Login page**: username/password fields, a live clock, and buttons to open the Register and Renew Password pages.
- **Register page**: saves name, surname, username and password to a local JSON file (`logs/users.json`).
- **Renew Password page**: looks up a user by username and updates the password in the same JSON file.
- **Application page**: *Choose Model* (a `.p` file from `src/Models/`), *Choose Image* (a `.png` from `src/Cxr_images/`, shown in the window), *RUN*, and a *RESULT* label with a progress bar.

How prediction works (`model_decision/DeepModel.py`):

1. Load a pickled PyTorch model (`src/Models/model.p`).
2. Resize the chest X-ray to 128×128 and convert it to a `1×1×128×128` tensor.
3. Run a forward pass with `torch.no_grad()`. The divergence model returns a 16-d vector. That vector is mapped to the nearest class Walsh vector.

Note: in the current prototype, the GUI's *RUN* button only updates the status and progress bar. The inference code in `model_decision/DeepModel.py` is a standalone script and is not yet connected to the GUI.

Example input image included in the repo (`src/Cxr_images/COVID-5.png`):

<img src="src/Cxr_images/COVID-5.png" alt="Sample COVID-19 chest X-ray" width="256">

## Results

All numbers below come from the thesis PDF (Chapter 4). They were measured on the thesis test machine (i7-10750H, RTX 2060, 32 GB RAM), training every model for 30 epochs.

**Proposed divergence-based CNN**

| Metric | Value | Source |
|---|---|---|
| Test accuracy (4 classes, 8,095 test images) | **96.15%** | Table 4.5 |
| Validation accuracy | 94.61% | §4.5, Fig. 4.15 |
| Training accuracy | 96.6% | §4.5, Fig. 4.13 |
| Parameters | 264,582 | Table 4.2 |
| Model size | ~1 MB | §4.3, Fig. 4.5 |
| Training time (30 epochs) | 1,338 s (0.37 h) | §4.4 |
| Rank in test accuracy among 10 models | 4th (behind Inception-V3, MobileNet-V2, VGG-19) | §4.5 |

Per-class results for the proposed model (Table 4.5):

| Class | Precision | Recall | F1 |
|---|---|---|---|
| COVID-19 | 95.59% | 98.98% | 97% |
| Lung Opacity | 92.89% | 94.73% | 94% |
| Normal | 96.22% | 92.42% | 94% |
| Viral Pneumonia | 99.76% | 98.60% | 99% |

**Comparison with baselines** (Table 4.2, Table 4.4, §4.4)

| Model | Parameters | Notes |
|---|---|---|
| Inception-V3 | 25,119,884 | Best baseline: 97.18% test accuracy, 12,727 s (3.54 h) training |
| GoogLeNet | 5,597,732 | Used as the second model in the app |
| VGG-19 | 139,585,476 | ~530 MB. About 530× the parameters of the proposed model |
| SqueezeNet | 728,068 | Lightest baseline (~2.8 MB). Training time closest to the proposed model |
| Proposed model | 264,582 | 96.15% test accuracy, about 10× faster to train than Inception-V3 |

Summary: the proposed model is about 1 point below the best baseline in test accuracy. It has fewer parameters than every baseline (about 2.7× fewer than SqueezeNet and about 95× fewer than Inception-V3), and it had the shortest training time of all ten models.

## Repository structure

```
CXR_Detecter/
├── main.py                     # Entry point: starts the PyQt5 login window
├── src/
│   ├── GUI/                    # Qt Designer .ui files and generated PyQt5 pages
│   │   ├── LoginPage.py/.ui
│   │   ├── RegisterPage.py/.ui
│   │   ├── RenewPasswdPage.py/.ui
│   │   └── ApplicationPage.py/.ui
│   ├── Models/
│   │   ├── model.p                     # Divergence-based CNN (PyTorch, pickled)
│   │   └── GoogLeNet_3e-4_3e-6.p       # GoogLeNet baseline (PyTorch, pickled)
│   └── Cxr_images/             # Sample chest X-ray images (COVID-19)
├── model_decision/
│   ├── Model.py                # PyTorch definition of the divergence-based CNN
│   └── DeepModel.py            # Loads a model and runs inference on one image
├── divergence_cnn/             # TF1 prototype of the divergence-based CNN (from thesis work)
│   ├── DivFE_cats_dogs1.py     # Network, Walsh-vector targets, MSE training, nearest-vector accuracy
│   └── dataset_cats_dogs1.py   # Loads class folders, grayscale + resize, Walsh labels, train/val split
├── imgs/                       # Button icons for the GUI
└── logs/users.json             # Local user store used by the GUI (test data only)
```

## How to run

Requirements: Python 3.8+, `PyQt5`, `torch`, `torchvision`, `Pillow`, `numpy`, `matplotlib`. The TF prototype also needs `tensorflow` (2.x, run in v1 compat mode), `opencv-python`, `scikit-learn` and `scipy`.

```bash
pip install PyQt5 torch torchvision pillow numpy matplotlib
```

**Desktop app** (run from the repository root so `logs/users.json` resolves):

```bash
python main.py
```

**Single-image inference with the divergence model:**

```bash
cd model_decision
# Edit img_path and the model path at the top of DeepModel.py (currently absolute Windows paths)
python DeepModel.py
```

**TF prototype training** (`divergence_cnn/`):

1. Download the Kaggle COVID-19 Radiography Database and place the four class folders under `divergence_cnn/COVID-19_Radiography_Dataset/`.
2. Remove or replace the `gpu_checks` import at the top of `DivFE_cats_dogs1.py`. It refers to a local helper module that is not in this repo.
3. Run `python DivFE_cats_dogs1.py`.

## Limitations

- **Research prototype, not a medical device.** This code has not been clinically validated and must not be used for diagnosis or treatment decisions.
- Results come from one public dataset and one random split, with augmentation-based class balancing. Performance on images from other hospitals or scanners is unknown.
- The GUI's RUN button is not yet connected to model inference. Some file paths are hard-coded or relative to a specific working directory.
- User accounts are stored in plaintext JSON with no hashing and no real authentication. This is for demonstration only.
- Models are stored as pickled PyTorch objects. Only load `.p` files from sources you trust, because unpickling can execute arbitrary code.
- The `divergence_cnn/` scripts are an earlier TF1-style prototype (7 layers, 256×256). They are not the final 6-layer, 128×128 PyTorch model used for the reported results.

## License

MIT. See [LICENSE](LICENSE).
