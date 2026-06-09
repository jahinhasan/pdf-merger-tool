# PDF Merger & Manipulation Tool

A professional, feature-rich desktop GUI application built in Python using **Tkinter** and **pypdf** to perform key PDF document operations locally and securely.

---

## 🌟 Key Features

1. **Merge & Reorder**:
   - Add multiple PDF files.
   - Reorder them in a list (move up/down).
   - Set custom page ranges for *each* PDF independently (e.g. `1-3, 5, 7-end`).
   - Merge files into a single, unified document in seconds.

2. **Split & Extract**:
   - Extract a specific range of pages (e.g. `1-5`, `8`) into a new PDF.
   - Split a multi-page PDF into individual single-page files automatically.

3. **Rotate Pages**:
   - Rotate individual pages or ranges (e.g., `1, 3-5`) by `90°`, `180°`, or `270°`.
   - Save the rotated pages directly to a new file.

4. **Encrypt & Protect**:
   - Password-protect any PDF with strong standard encryption.
   - Decrypt and remove passwords from already encrypted PDFs (requires the current password).

5. **Premium User Experience**:
   - Sleek dark theme interface.
   - Non-blocking execution (uses threading to keep the UI completely responsive during heavy document processing).
   - Real-time logging console and progress indicator.

---

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+ installed on your system.

### Install Dependencies
Run the following command inside this directory or your virtual environment to install the required libraries:
```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run the Tool

Launch the application using Python:
```bash
python main.py
```

---

## 📦 Directory Structure
- `main.py`: The core GUI application and threading logic.
- `requirements.txt`: Python dependencies required for execution.
- `README.md`: Documentation and guide.
