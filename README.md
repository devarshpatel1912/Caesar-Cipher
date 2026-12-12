# Caesar Cipher — Classical Encryption & Decryption Web Application

A full-stack, responsive cybersecurity web application built with **Python 3.14**, **Flask**, **SQLite**, and **HTML5/CSS3/JavaScript**. It demonstrates the mathematical foundations of the classical Caesar Cipher, real-time alphabet shift transformations, persistent session history, and educational brute-force cryptanalysis.

Designed with a cybersecurity aesthetic inspired by modern security operations dashboards:
- Dark navy background (`#080D20`)
- Purple gradients (`#792EFF`)
- Electric blue highlights (`#3478FF`)
- Cyan accents (`#00F0FF`)
- Glassmorphic translucent cards with subtle neon glowing borders
- Light and Dark mode toggle with persistent state

---

## 1. Mathematical Formulation

The Caesar Cipher is a monoalphabetic substitution cipher where each character in the plaintext is shifted by a fixed integer key $k \in \{1, \dots, 25\}$.

Let characters $A, B, \dots, Z$ map to integers $0, 1, \dots, 25$:

### Encryption Formula:
$$E(x) = (x + k) \pmod{26}$$

### Decryption Formula:
$$D(x) = (x - k) \pmod{26}$$

Non-alphabetic characters (numbers, punctuation, symbols, whitespace) and letter casing (uppercase and lowercase) are preserved intact.

---

## 2. Key Features

1. **Interactive Encryption & Decryption Modes**:
   - Seamless toggle between Encrypt and Decrypt operations.
   - Preserves uppercase and lowercase letters, numbers, spaces, and punctuation.
   - Character wrapping from $Z \to A$ and $z \to a$.
2. **Real-Time Alphabet Shift Visualization**:
   - Interactive dual-row display showing original alphabet vs. shifted alphabet.
   - Synchronized with current shift key (1 to 25).
   - Hovering over a letter highlights the corresponding shifted character.
3. **Dynamic "How It Works" Flow Demonstration**:
   - Live visual card: `[ Plaintext ]` $\to$ `[ +Key ]` $\to$ `[ Ciphertext ]`.
   - Updates as the user types or alters shift slider.
4. **Shift Key Slider & Stepper Controls**:
   - Smooth range slider from 1 to 25 with dynamic gradient fill.
   - Manual increment/decrement steppers (`+` and `-`).
   - Quick presets: Key 3 (Classic Caesar), Key 13 (ROT13), Key 7, Key 5.
5. **Live Character Counter**:
   - Character counter (`0 / 500`) with visual warning indicators.
   - Backend validation rejects messages over 500 characters or empty input.
6. **Output Management**:
   - One-click copy to clipboard with toast notification.
   - Download result as a timestamped `.txt` file with operation metadata.
   - Quick "Swap to Input" button to reverse operations effortlessly.
   - Clear input and output controls.
7. **Persistent SQLite History**:
   - Complete audit trail of operations stored in `database/history.db`.
   - Search by text or shift key.
   - Filter by operation type (All, Encrypted, Decrypted).
   - Delete individual records or clear entire history.
8. **Educational Brute-Force Cracking Tool**:
   - Demonstrates the weakness of a 25-key space.
   - Tests and displays all 25 non-zero shift decryptions.
   - Optional plaintext verification: highlights the verified match when confirmed.
9. **Dark & Light Mode Toggle**:
   - One-click theme toggle (Sun/Moon).
   - Saved across sessions via browser `localStorage`.
10. **Academic & Ethical Guide Pages**:
    - Comprehensive guide on Caesar Cipher history, mathematics, and frequency analysis.
    - About page with system architecture, learning objectives, and developer credits.

---

## 3. Project Structure

```
project 24/
│
├── app.py                     # Flask application routes, CSRF security, error handling
├── cipher.py                  # Core Caesar Cipher algorithm and validation
├── db.py                      # SQLite database operations and connection management
├── requirements.txt           # Project dependencies
├── README.md                  # Comprehensive documentation and setup guide
│
├── database/
│   └── history.db             # SQLite database storing operations history
│
├── static/
│   ├── css/
│   │   └── style.css          # Glassmorphism, neon glows, themes, responsive layout
│   ├── js/
│   │   └── script.js          # Reactive controls, AJAX requests, visualizations, modals
│   └── images/
│       ├── background.jpg     # High-resolution cyber wallpaper background with glowing lock
│       ├── logo.svg           # Minimalist circular Caesar cipher wheel logo
│       └── hero-cipher-lock.svg
│
├── templates/
│   ├── base.html              # Base layout, navbar, footer, CSRF token, toast container
│   └── index.html             # Main dashboard (cipher card, alphabet visualization, how it works, session history)
│
└── tests/
    ├── test_cipher.py         # Unit tests for algorithm, boundary keys, wrapping, and errors
    ├── test_db.py             # Unit tests for SQLite CRUD operations and filters
    ├── test_app.py            # Integration tests for Flask routes and JSON endpoints
    └── test_forms.py          # Full-page form submission tests
```

---

## 4. Installation and Setup

### Prerequisites
- Python 3.10+ (tested on Python 3.14)
- `pip` package manager

### Steps

1. **Clone or Navigate to the Project Directory**:
   ```bash
   cd "project 24"
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   python app.py
   ```

4. **Access the Web Interface**:
   Open your browser and navigate to:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 5. Hosting on Render

This repository includes `render.yaml`, `Procfile`, and `gunicorn` in `requirements.txt` for production deployment on Render:

1. Push your latest commit to GitHub (`devarshpatel1912/Caesar-Cipher`).
2. Sign in at [Render](https://render.com) with your GitHub account.
3. Click **New +** -> **Blueprint** (or **Web Service**) and select `devarshpatel1912/Caesar-Cipher`.
4. Render automatically reads `render.yaml` (`pip install -r requirements.txt` and `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4`) and creates `SECRET_KEY`.
5. Click **Deploy** to publish the live application.

---

## 6. Automated Unit & Integration Testing

The project includes unit and integration tests covering the algorithm, database, and Flask endpoints:

Run the test suite with `pytest`:

```bash
pytest tests/ -v
```

### Verified Test Cases:
- Standard encryption (`HELLO WORLD`, Key 3 $\to$ `KHOOR ZRUOG`)
- Standard decryption (`KHOOR ZRUOG`, Key 3 $\to$ `HELLO WORLD`)
- Alphabet wrapping ($X, Y, Z \to A, B, C$ and $x, y, z \to a, b, c$)
- Case preservation (Mixed uppercase and lowercase)
- Special characters, numbers, and whitespace preservation
- Boundary shift keys ($k=1$, $k=25$)
- Invalid shift keys ($k \le 0$, $k \ge 26$, non-integers)
- Empty string and whitespace-only rejection
- Maximum character limit enforcement (500 chars)
- Brute-force 25-key generator and verified plaintext matching
- Database insertion, retrieval, search, filter, and deletion
- Flask JSON endpoints (`/encrypt`, `/decrypt`, `/bruteforce`)

---

## 7. Security & Ethics Statement

This application was engineered for **academic and laboratory demonstration purposes** in computer science and cybersecurity curricula. Classical ciphers such as the Caesar Cipher are completely unsuited for confidential communications because their key space can be exhausted in microseconds. Modern secure systems rely on mathematically rigorous symmetric algorithms like AES-256 and asymmetric cryptosystems like RSA or ECC.
