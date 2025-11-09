
# 🧠 Data & Anomaly Analyst Agent

An AI-powered, serverless application that detects anomalies in public or API-based datasets using **Amazon Bedrock (Titan Text Express)**, **AWS Lambda**, and a **React frontend**.  
Built for the **Spark Hackathon** — Track 3: *Data & Anomaly Analyst Agent.*

---

## 🚀 Overview

The Anomaly Analyst Agent supports data analysts by automatically:
- Fetching structured data from public APIs (e.g. weather, crypto, finance, or IoT)
- Detecting anomalies or patterns using Amazon Titan
- Generating natural-language summaries and insights in real time

---

## 🧩 Architecture
──────────────────────────┐
│ React UI │
│ (User enters API URL) │
└────────────┬─────────────┘
│ POST /analyze
▼
┌──────────────────────────┐
│ API Gateway (HTTP) │
│ Connects UI to Lambda │
└────────────┬─────────────┘
│
▼
┌──────────────────────────┐
│ AWS Lambda (Python) │
│ - Fetches API JSON data │
│ - Sends to Bedrock │
│ - Returns Titan’s output│
└────────────┬─────────────┘
│
▼
┌──────────────────────────┐
│ Amazon Bedrock (Titan) │
│ Natural-language analysis│
└──────────────────────────┘

Optional:
- DynamoDB for logging anomaly reports  
- S3 for data storage or history

---

## 💡 Example APIs to Test

| Category | Example URL |
|-----------|--------------|
| 🌦 Weather | `https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current_weather=true` |
| 💰 Crypto | `https://api.coindesk.com/v1/bpi/currentprice.json` |
| 🌍 Exchange Rates | `https://api.exchangerate.host/latest?base=EUR` |
| 🌋 Earthquakes | `https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson` |
| 🧬 NASA APOD | `https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY` |

---

## ⚙️ Frontend Setup (React)

```bash
cd anomaly-analyst-frontend
npm install
npm start
