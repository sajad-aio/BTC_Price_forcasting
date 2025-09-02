
import os, io, asyncio, json, traceback
from datetime import datetime, timedelta
from typing import Dict, Any, List
from fastapi import FastAPI, WebSocket, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd, numpy as np, joblib, yfinance as yf, requests
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import xgboost as xgb
import tensorflow as tf
from tensorflow.keras.layers import Input, LSTM, Dropout, Dense, LayerNormalization, MultiHeadAttention, GlobalAveragePooling1D
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from apscheduler.schedulers.asyncio import AsyncIOScheduler

app = FastAPI(title="BTC AI Forecast Backend (Pro)")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

ROOT = os.path.dirname(__file__)
MODEL_DIR = os.path.join(ROOT, "models")
DATA_DIR = os.path.join(ROOT, "data")
os.makedirs(MODEL_DIR, exist_ok=True); os.makedirs(DATA_DIR, exist_ok=True)

SEQ_LEN = 60

class TrainPayload(BaseModel):
    ticker: str = "BTC-USD"
    horizons: List[int] = [1,5,10,30]
    epochs: int = 30
    batch_size: int = 32
    hybrid: bool = True
    continuous: bool = False

class BacktestPayload(BaseModel):
    ticker: str = "BTC-USD"
    use_live: bool = True
    sma_short: int = 14
    sma_long: int = 50
    rsi_min: int = 30
    rsi_max: int = 70
    fee_bps: float = 10.0

analyzer = SentimentIntensityAnalyzer()

def _download_df(ticker="BTC-USD", period="3y", interval=None):
    if interval:
        df = yf.download(ticker, period=period, interval=interval, auto_adjust=True, progress=False)
    else:
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        raise RuntimeError("No data returned from yfinance")
    df.index = pd.to_datetime(df.index)
    return df

def _features(df: pd.DataFrame)->pd.DataFrame:
    d = df.copy()
    d.columns = [c.lower() for c in d.columns]
    d["ret"] = d["close"].pct_change()
    for w in [3,7,14,21,50,100]:
        d[f"sma_{w}"] = d["close"].rolling(w).mean()
        d[f"std_{w}"] = d["close"].rolling(w).std()
    d["ema_12"] = d["close"].ewm(span=12, adjust=False).mean()
    d["ema_26"] = d["close"].ewm(span=26, adjust=False).mean()
    d["macd"] = d["ema_12"] - d["ema_26"]
    def rsi(x, n=14):
        delta = x.diff(); up = delta.clip(lower=0); down = -delta.clip(upper=0)
        roll_up = up.rolling(n).mean(); roll_down = down.rolling(n).mean()
        rs = roll_up / (roll_down + 1e-9)
        return 100 - (100/(1+rs))
    d["rsi_14"] = rsi(d["close"], 14)
    d["dow"] = d.index.dayofweek; d["month"] = d.index.month
    d = d.dropna()
    return d

def _targets(df, horizons):
    d = df.copy()
    for h in horizons:
        d[f"target_{h}"] = d["close"].shift(-h)
    return d.dropna()

def _build_lstm(input_shape):
    x_in = Input(shape=input_shape)
    x = LSTM(128, return_sequences=True)(x_in); x = Dropout(0.2)(x)
    x = LSTM(64)(x); x = Dropout(0.2)(x)
    y = Dense(1)(x)
    m = Model(x_in, y)
    m.compile(optimizer=Adam(1e-3), loss="mse", metrics=["mae"])
    return m

def _build_transformer(input_shape, head_size=64, num_heads=4, ff_dim=128):
    x_in = Input(shape=input_shape)
    x = LayerNormalization()(x_in)
    x = MultiHeadAttention(key_dim=head_size, num_heads=num_heads)(x, x)
    x = GlobalAveragePooling1D()(x)
    x = Dense(ff_dim, activation="relu")(x)
    y = Dense(1)(x)
    m = Model(x_in, y)
    m.compile(optimizer=Adam(1e-3), loss="mse", metrics=["mae"])
    return m

@app.get("/api/price")
async def api_price(ticker: str = "BTC-USD"):
    try:
        df = _download_df(ticker, period="1d", interval="1m")
        last = df.iloc[-1]
        return {"price": float(last["Close"]), "ts": str(df.index[-1].to_pydatetime()), "ticker": ticker}
    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/api/upload")
async def api_upload(file: UploadFile = File(...)):
    content = await file.read()
    df = pd.read_csv(io.BytesIO(content), parse_dates=True, index_col=0)
    path = os.path.join(DATA_DIR, "user_dataset.csv")
    df.to_csv(path)
    return {"status":"ok","shape": df.shape}

@app.get("/models/list")
async def list_models():
    try:
        items = []
        for root, dirs, files in os.walk(MODEL_DIR):
            for f in files:
                rel = os.path.relpath(os.path.join(root,f), MODEL_DIR)
                items.append(rel)
        items.sort()
        return {"models": items}
    except Exception as e:
        return {"models": [], "error": str(e)}

@app.post("/api/train")
async def api_train(cfg: TrainPayload, background_tasks: BackgroundTasks):
    background_tasks.add_task(_train_job, cfg.dict())
    return {"status":"training_started","cfg": cfg.dict()}

async def _train_job(cfg):
    try:
        ticker = cfg.get("ticker", "BTC-USD")
        horizons = cfg.get("horizons",[1,5,10,30])
        epochs = int(cfg.get("epochs",30)); batch = int(cfg.get("batch_size",32))
        user_csv = os.path.join(DATA_DIR, "user_dataset.csv")
        if os.path.exists(user_csv):
            df = pd.read_csv(user_csv, parse_dates=True, index_col=0)
        else:
            df = _download_df(ticker, period="3y")
        model_root = os.path.join(MODEL_DIR, ticker)
        os.makedirs(model_root, exist_ok=True)
        df_feat = _features(df); df_sup = _targets(df_feat, horizons)
        split = int(len(df_sup)*0.8)
        train, val = df_sup.iloc[:split], df_sup.iloc[split:]
        feats = [c for c in df_sup.columns if not c.startswith("target_") and c!="close"]
        scaler = StandardScaler()
        Xtr = scaler.fit_transform(train[feats].values); Xval = scaler.transform(val[feats].values)
        joblib.dump(scaler, os.path.join(model_root,"scaler.save"))
        # XGB
        for h in horizons:
            ytr = train[f"target_{h}"].values; yv = val[f"target_{h}"].values
            dtr = xgb.DMatrix(Xtr, label=ytr); dv = xgb.DMatrix(Xval, label=yv)
            params = {"objective":"reg:squarederror","eta":0.05,"max_depth":6,"subsample":0.9,"colsample_bytree":0.9,"seed":42}
            bst = xgb.train(params, dtr, num_boost_round=400, evals=[(dv,"val")], early_stopping_rounds=30, verbose_eval=False)
            bst.save_model(os.path.join(model_root, f"xgb_h{h}.model"))
        # DL seq
        Xall = scaler.transform(df_sup[feats].values)
        for h in horizons:
            yall = df_sup[f"target_{h}"].values
            Xs, ys = [], []
            for i in range(len(Xall)-SEQ_LEN):
                Xs.append(Xall[i:i+SEQ_LEN]); ys.append(yall[i+SEQ_LEN])
            Xs = np.array(Xs); ys = np.array(ys)
            if len(Xs) < 100: continue
            s2 = int(len(Xs)*0.8)
            Xtr2, Xv2, ytr2, yv2 = Xs[:s2], Xs[s2:], ys[:s2], ys[s2:]
            es = EarlyStopping(patience=8, restore_best_weights=True); rl = ReduceLROnPlateau(patience=5)
            lstm = _build_lstm((SEQ_LEN, Xtr2.shape[2]))
            lstm.fit(Xtr2, ytr2, validation_data=(Xv2,yv2), epochs=epochs, batch_size=batch, callbacks=[es,rl], verbose=0)
            lstm.save(os.path.join(model_root, f"lstm_h{h}.keras"))
            try:
                tr = _build_transformer((SEQ_LEN, Xtr2.shape[2]))
                tr.fit(Xtr2, ytr2, validation_data=(Xv2,yv2), epochs=min(20,epochs), batch_size=batch, callbacks=[es,rl], verbose=0)
                tr.save(os.path.join(model_root, f"trans_h{h}.keras"))
            except Exception as e:
                print("Transformer error:", e)
        # Stacking meta
        for h in horizons:
            xgbm = xgb.Booster(); xgbm.load_model(os.path.join(model_root, f"xgb_h{h}.model"))
            metaX, metaY = [], []
            tail = val.tail(200)
            feats = [c for c in df_sup.columns if not c.startswith("target_") and c!="close"]
            Xall = scaler.transform(df_sup[feats].values)
            for idx in range(len(tail)):
                row = tail.iloc[idx]
                base = row[feats].values.reshape(1,-1)
                xp = float(xgbm.predict(xgb.DMatrix(base))[0])
                pos = df_sup.index.get_loc(row.name)
                lp = xp
                try:
                    if pos-SEQ_LEN+1 >= 0:
                        seq = Xall[pos-SEQ_LEN+1:pos+1].reshape(1,SEQ_LEN,len(feats))
                        lstm = tf.keras.models.load_model(os.path.join(model_root, f"lstm_h{h}.keras"))
                        lp = float(lstm.predict(seq, verbose=0).ravel()[0])
                except Exception:
                    pass
                metaX.append([xp, lp])
                metaY.append(row[f"target_{h}"])
            if len(metaX) > 10:
                meta = Ridge(alpha=1.0); meta.fit(metaX, metaY)
                joblib.dump(meta, os.path.join(model_root, f"stack_h{h}.joblib"))
        print("TRAIN DONE for", ticker)
    except Exception as e:
        print("TRAIN ERROR", e); traceback.print_exc()

@app.post("/api/forecast")
async def api_forecast(payload: Dict[str,Any]):
    ticker = payload.get("ticker","BTC-USD")
    horizon = int(payload.get("horizon",1))
    use_live = payload.get("use_live", True)
    user_csv = os.path.join(DATA_DIR, "user_dataset.csv")
    if os.path.exists(user_csv) and not use_live:
        df = pd.read_csv(user_csv, parse_dates=True, index_col=0)
    else:
        df = _download_df(ticker, period="2y")
    df_feat = _features(df)
    last_close = float(df_feat["close"].iloc[-1])
    feats = [c for c in df_feat.columns if c not in ("close",)]
    model_root = os.path.join(MODEL_DIR, ticker)
    scaler_path = os.path.join(model_root, "scaler.save")
    if not os.path.exists(scaler_path):
        return {"dates": [], "values": [], "last_close": last_close, "note": f"No models for {ticker}. Train first."}
    scaler = joblib.load(scaler_path)
    Xall = scaler.transform(df_feat[feats].values)
    base = Xall[-1].reshape(1,-1)
    pred = last_close
    try:
        xgbm = xgb.Booster(); xgbm.load_model(os.path.join(model_root, f"xgb_h{horizon}.model"))
        xp = float(xgbm.predict(xgb.DMatrix(base))[0])
    except Exception:
        xp = last_close
    lp = xp
    try:
        lstm = tf.keras.models.load_model(os.path.join(model_root, f"lstm_h{horizon}.keras"))
        seq = Xall[-SEQ_LEN:].reshape(1, SEQ_LEN, Xall.shape[1])
        lp = float(lstm.predict(seq, verbose=0).ravel()[0])
    except Exception:
        pass
    stack_path = os.path.join(model_root, f"stack_h{horizon}.joblib")
    if os.path.exists(stack_path):
        meta = joblib.load(stack_path)
        pred_raw = float(meta.predict([[xp, lp]])[0])
    else:
        pred_raw = 0.5*xp + 0.5*lp
    # clamp predicted move to a plausible band based on recent volatility
    recent = df_feat['ret'].tail(100).std() if 'ret' in df_feat.columns else 0.03
    max_move = max(0.05*horizon, 3*recent*np.sqrt(horizon))  # allow wider for longer horizon
    ratio = (pred_raw / last_close) if last_close>0 else 1.0
    ratio = float(np.clip(ratio, 1 - max_move, 1 + max_move))
    # geometric path from last_close to target ratio over 'horizon' days
    drift = ratio ** (1.0 / max(1,horizon))
    dates = [(df_feat.index[-1] + timedelta(days=i+1)).strftime("%Y-%m-%d") for i in range(horizon)]
    values = [round(last_close * (drift ** (i+1)), 2) for i in range(horizon)]
    return {"dates": dates, "values": values, "last_close": last_close}

@app.post("/api/backtest")
async def api_backtest(cfg: BacktestPayload):
    user_csv = os.path.join(DATA_DIR, "user_dataset.csv")
    df = pd.read_csv(user_csv, parse_dates=True, index_col=0) if (os.path.exists(user_csv) and not cfg.use_live) else _download_df(cfg.ticker, period="2y")
    d = _features(df)
    d["sma_s"] = d["close"].rolling(cfg.sma_short).mean()
    d["sma_l"] = d["close"].rolling(cfg.sma_long).mean()
    d["pos"] = 0
    d.loc[(d["sma_s"] > d["sma_l"]) & (d["rsi_14"] > cfg.rsi_min) & (d["rsi_14"] < cfg.rsi_max), "pos"] = 1
    d["str_ret"] = d["pos"].shift(1) * d["ret"].fillna(0)
    fee = cfg.fee_bps/10000.0
    d["trade"] = d["pos"].diff().fillna(0).abs()
    d["str_ret"] -= d["trade"] * fee
    d["cum"] = (1 + d["str_ret"]).cumprod()
    max_dd = float(((d["cum"].cummax() - d["cum"]) / d["cum"].cummax()).max())
    total_return = float(d["cum"].iloc[-1] - 1.0)
    trades = int(d["trade"].sum())
    return {"total_return": total_return, "max_drawdown": max_dd, "trades": trades, "equity_curve": d["cum"].tolist(), "index": [str(i) for i in d.index]}

@app.get("/api/news")
async def api_news(query: str = "bitcoin", count: int = 10):
    key = os.environ.get("NEWSAPI_KEY")
    if not key:
        return {"data": [], "note": "Set NEWSAPI_KEY"}
    url = "https://newsapi.org/v2/everything"
    params = {"q": query, "pageSize": min(50,count), "apiKey": key, "language": "en", "sortBy": "publishedAt"}
    r = requests.get(url, params=params, timeout=10)
    j = r.json() if r.status_code==200 else {}
    arts = j.get("articles", [])
    for a in arts:
        txt = (a.get("title","") or "") + " " + (a.get("description","") or "")
        a["sentiment"] = analyzer.polarity_scores(txt)
    return {"data": arts}

@app.get("/api/twitter_search")
async def api_twitter(q: str = "bitcoin", count: int = 10):
    b = os.environ.get("TWITTER_BEARER")
    if not b:
        return {"data": [], "note": "Set TWITTER_BEARER"}
    url = "https://api.twitter.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {b}"}
    params = {"query": q, "max_results": min(count,100), "tweet.fields": "created_at,text,public_metrics,lang"}
    r = requests.get(url, headers=headers, params=params, timeout=10)
    j = r.json() if r.status_code==200 else {}
    for t in j.get("data", []):
        t["sentiment"] = analyzer.polarity_scores(t.get("text",""))
    return j

@app.websocket("/ws/price")
async def ws_price(ws: WebSocket):
    await ws.accept()
    try:
        # FastAPI WebSocket exposes query params via ws.query_params
        ticker = getattr(ws, 'query_params', {}).get("ticker", "BTC-USD") if hasattr(ws, 'query_params') else "BTC-USD"
        last_ts = None
        while True:
            try:
                df = _download_df(ticker, period="1d", interval="1m")
                last = df.iloc[-1]
                ts = df.index[-1].to_pydatetime()
                px = float(last["Close"]) if "Close" in last else float(last["close"])
                if last_ts != ts:
                    await ws.send_json({"price": round(px,2), "ts": str(ts), "ticker": ticker})
                    last_ts = ts
            except Exception as e:
                await ws.send_json({"price": None, "ts": str(datetime.utcnow()), "ticker": ticker, "error": str(e)})
            await asyncio.sleep(15.0)
    except Exception:
        pass

_scheduler = None
@app.on_event("startup")
async def startup_event():
    global _scheduler
    if os.environ.get("CONTINUOUS_TRAIN","false").lower() == "true":
        _scheduler = AsyncIOScheduler()
        _scheduler.add_job(lambda: asyncio.create_task(_train_job(TrainPayload().dict())), "cron", hour=0, minute=30)
        _scheduler.start()
