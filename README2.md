# Bitcoin AI Forecasting Dashboard

This project is a **full-stack AI-powered Bitcoin forecasting platform**.  
It combines **deep learning models (LSTM, GRU, Transformer)**, real-time market data, and a **React-based UI dashboard** for visualization and interaction.

---

## 📂 Project Structure

```
btc_ai_full_pro_v2/
│── backend/
│   ├── app.py                # Flask API backend
│   ├── model_training.py     # Training pipeline (LSTM, GRU, Transformer)
│   ├── forecast.py           # Forecasting logic
│   ├── data_loader.py        # Dataset loading and preprocessing
│   ├── requirements.txt      # Python dependencies
│   └── saved_models/         # Trained models will be stored here
│
│── frontend/
│   ├── package.json          # React dependencies
│   ├── src/
│   │   ├── App.js            # Main React app
│   │   ├── components/       # UI components (charts, inputs, dashboard)
│   │   ├── services/api.js   # API requests to Flask backend
│   │   └── styles/           # Tailwind/Custom CSS
│
│── dataset/
│   └── btc_data.csv          # Place your dataset here (Date, Open, High, Low, Close, Volume)
│
│── README.md                 # Project documentation
```

---

## 🚀 Features

- **Deep Learning Models**
  - LSTM, GRU, Transformer (choose best performing model)
  - Models saved in `/backend/saved_models/`
- **Real-Time Data**
  - Uses API to fetch live BTC price
  - Merges live price with historical data for forecasting
- **Interactive UI (React + Tailwind)**
  - User inputs forecasting parameters (time horizon, model choice)
  - Displays:
    - Real-time Bitcoin price
    - Historical charts
    - AI forecast results
    - Model performance (MAE, RMSE, Accuracy)
- **Extensible for Multi-Currency**
  - Currently BTC only
  - Can be extended to ETH, LTC, etc.
- **Trading Strategy (basic)**
  - Simple Buy/Sell signals based on predicted trend

---

## 🛠 Installation Guide

### 1️⃣ Clone Project
```bash
git clone <your-repo-url> btc_ai_full_pro_v2
cd btc_ai_full_pro_v2
```

### 2️⃣ Backend Setup (Flask + ML)
```bash
cd backend
python -m venv venv
source venv/bin/activate   # (Linux/Mac)
venv\Scripts\activate    # (Windows)
pip install -r requirements.txt
```

### 3️⃣ Dataset
- Place your dataset inside `dataset/btc_data.csv`
- Format: `Date,Open,High,Low,Close,Volume`
- Example:
```
2020-01-01,7174,7250,7150,7200,123456
2020-01-02,7200,7400,7100,7350,145678
```

### 4️⃣ Train Models
```bash
python model_training.py --model lstm
python model_training.py --model gru
python model_training.py --model transformer
```
- Trained models will be saved in `backend/saved_models/`

### 5️⃣ Run Backend API
```bash
python app.py
```
- Default server: `http://127.0.0.1:5000`

### 6️⃣ Frontend Setup (React Dashboard)
```bash
cd ../frontend
npm install
npm start
```
- Dashboard available at `http://localhost:3000`

---

## 🔮 Usage

- Select **model** (LSTM / GRU / Transformer)
- Choose **forecast horizon** (e.g., 7 days ahead)
- View:
  - Historical BTC chart
  - Forecasted trend
  - Real-time BTC price
- Trading signals (`BUY`, `SELL`, `HOLD`) will appear based on predictions.

---

## 📊 Example Output

- Forecast horizon: **7 days**
- Predicted price trend: **UP**
- Signal: **BUY**

---

## 🔧 Tech Stack

- **Backend:** Flask, TensorFlow/PyTorch, Pandas, Numpy
- **Frontend:** React, TailwindCSS, Chart.js/Recharts
- **Database:** CSV (can extend to PostgreSQL, MongoDB)
- **Deployment:** Docker-ready

---

## ✅ Next Steps

- Add **multi-currency support**
- Implement **fundamental sentiment analysis (Twitter/News)**
- Deploy on **cloud (Heroku, AWS, Vercel)**

---

## 📌 Author

Developed by: **[Your Name]**  
For AI + Crypto trading research 🚀

