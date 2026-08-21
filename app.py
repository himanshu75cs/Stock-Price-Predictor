from flask import Flask, render_template, request, jsonify
import yfinance as yf
import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score


app = Flask(__name__)


# --------------------------------------------------
# CREATE FEATURES FOR MACHINE LEARNING
# --------------------------------------------------

def create_features(data):
    df = data.copy()

    # Previous closing prices
    df["Lag_1"] = df["Close"].shift(1)
    df["Lag_2"] = df["Close"].shift(2)
    df["Lag_3"] = df["Close"].shift(3)
    df["Lag_5"] = df["Close"].shift(5)
    df["Lag_10"] = df["Close"].shift(10)

    # Moving averages
    df["MA_5"] = df["Close"].rolling(5).mean()
    df["MA_10"] = df["Close"].rolling(10).mean()
    df["MA_20"] = df["Close"].rolling(20).mean()

    # Volatility
    df["Volatility"] = df["Close"].rolling(10).std()

    df.dropna(inplace=True)

    return df


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# STOCK PREDICTION API
# --------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json()

        symbol = data.get("symbol", "").strip().upper()

        if not symbol:
            return jsonify({
                "success": False,
                "error": "Please enter a stock symbol."
            }), 400

        # Download historical data
        stock = yf.Ticker(symbol)

        history = stock.history(
            period="2y",
            interval="1d",
            auto_adjust=False
        )

        if history.empty:
            return jsonify({
                "success": False,
                "error": f"No data found for {symbol}. Please check the ticker."
            }), 404

        history = history[["Close", "Volume"]].copy()

        history.dropna(inplace=True)

        if len(history) < 60:
            return jsonify({
                "success": False,
                "error": "Not enough historical data for prediction."
            }), 400

        # Create ML features
        df = create_features(history)

        features = [
            "Lag_1",
            "Lag_2",
            "Lag_3",
            "Lag_5",
            "Lag_10",
            "MA_5",
            "MA_10",
            "MA_20",
            "Volatility"
        ]

        X = df[features]
        y = df["Close"]

        # --------------------------------------------------
        # TRAIN MODEL
        # --------------------------------------------------

        # Keep latest 20% for testing
        split_index = int(len(df) * 0.8)

        X_train = X.iloc[:split_index]
        X_test = X.iloc[split_index:]

        y_train = y.iloc[:split_index]
        y_test = y.iloc[split_index:]

        model = LinearRegression()

        model.fit(X_train, y_train)

        # Test prediction
        test_predictions = model.predict(X_test)

        mae = mean_absolute_error(y_test, test_predictions)
        r2 = r2_score(y_test, test_predictions)

        # --------------------------------------------------
        # PREPARE NEXT DAY PREDICTION
        # --------------------------------------------------

        latest = df.iloc[-1]

        latest_features = pd.DataFrame([[
            latest["Lag_1"],
            latest["Lag_2"],
            latest["Lag_3"],
            latest["Lag_5"],
            latest["Lag_10"],
            latest["MA_5"],
            latest["MA_10"],
            latest["MA_20"],
            latest["Volatility"]
        ]], columns=features)

        predicted_price = float(
            model.predict(latest_features)[0]
        )

        current_price = float(history["Close"].iloc[-1])

        change = predicted_price - current_price

        change_percent = (
            change / current_price
        ) * 100

        # --------------------------------------------------
        # CHART DATA
        # --------------------------------------------------

        recent = history.tail(60)

        dates = [
            date.strftime("%Y-%m-%d")
            for date in recent.index
        ]

        prices = [
            round(float(price), 2)
            for price in recent["Close"]
        ]

        return jsonify({
            "success": True,
            "symbol": symbol,
            "current_price": round(current_price, 2),
            "predicted_price": round(predicted_price, 2),
            "change": round(change, 2),
            "change_percent": round(change_percent, 2),
            "mae": round(float(mae), 2),
            "r2": round(float(r2), 3),
            "dates": dates,
            "prices": prices
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )