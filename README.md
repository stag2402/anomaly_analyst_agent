# 🧠 Anomaly Analyst Agent  
> _AI-powered anomaly detection and data insight assistant built using AWS Bedrock and Lambda._

![AWS](https://img.shields.io/badge/AWS-Bedrock-orange?logo=amazonaws)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Build-Passing-brightgreen)
![UI](https://img.shields.io/badge/Frontend-React-blue?logo=react)

---

## 📊 Overview
The **Anomaly Analyst Agent** is a serverless AI system designed to analyse public datasets, detect anomalies ⚡, and generate concise, human-readable reports using **Amazon Bedrock’s Titan Text Express** model.  
Simply provide a JSON API endpoint — the agent fetches, analyses, and interprets data into clear Markdown summaries with insights, trends, and confidence scores.  

---

## ✨ Features
- 🚀 **Serverless architecture** — powered by AWS Lambda + API Gateway  
- 🧠 **Natural language anomaly reports** via Titan Text Express  
- 🌐 **Fetch and analyse any public JSON API**  
- 🪶 **Compact Markdown output** with emojis and structure  
- 💬 **Conversational memory** — context-aware follow-ups  
- 🧩 **Frontend ready** — optional React UI for user interaction  

---

## 🏗️ Architecture

![alt text](Architechture.png)

## ⚙️ Getting Started

### 🧩 Prerequisites
- AWS account with **Bedrock access**
- IAM role with `bedrock:InvokeModel`, `lambda:*`, `apigateway:*`
- Python 3.8 or later  
- (Optional) Node 14 + for frontend

---

### 🪜 Installation

git clone https://github.com/stag2402/anomaly_analyst_agent.git
cd anomaly_analyst_agent


### Backend (Lambda)

Open the folder containing lambda_function.py.

Zip the contents (or use AWS SAM / Serverless Framework).

Deploy to AWS Lambda with runtime Python 3.9+.

Add environment variables as needed (see Configuration
).

Attach a suitable IAM role.

### Frontend (optional)

cd anomaly-analyst-frontend
npm install
npm start

Edit your .env file to set:

VITE_API_URL=<your API Gateway invoke URL>

### 🧪 Usage
🔍 API Mode

Send a POST request:

curl -X POST https://your-api-gateway-url/analyze \
  -H "Content-Type: application/json" \
  -d '{
        "api_url": "https://api.coindesk.com/v1/bpi/currentprice.json"
      }'


### ✅ Response:
{
  "analysis_summary": "📊 The dataset represents Bitcoin price data...",
  "confidence": 0.91,
  "request_id": "c2f0d44e-9b7f-4f87-9f15-22b3e3a3d452",
  "generation_time_ms": 2156
}

💬 Follow-up Chat

You can also send a conversation message:

{
  "message": "Why do you think the USD price dropped?"
}


The agent will recall previous context and respond accordingly.


### 🌐 Example APIs to Try
Domain	Example API	Description
🌦️ Weather	https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current_weather=true	(Live weather data)
💰 Crypto	https://api.coindesk.com/v1/bpi/currentprice.json	(Bitcoin price index)
💱 Forex	https://api.exchangerate.host/latest?base=USD	(Exchange rate data)
🌍 Earthquakes	https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson	(Real-time seismic data)
🚀 NASA APOD	https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY	(NASA photo of the day)

### 🛠 Configuration
Variable	Default	Description
MODEL_ID	amazon.titan-text-express-v1	Bedrock model used
BEDROCK_REGION	us-east-1	AWS region
MAX_TOKEN_COUNT	2000	Titan output limit
TEMPERATURE	0.7	Output randomness
TOP_P	0.9	Probability sampling parameter

You may tune these directly inside the Lambda function.

### 🧬 How It Works

User submits an API URL or question.

Lambda fetches JSON data.

Data (up to 3000 chars) sent to Titan Text Express.

Titan analyses anomalies and generates Markdown report.

If output ends abruptly, Lambda triggers up to 3 continuations.

Final output returned via API Gateway or displayed in UI.


### 🧰 Troubleshooting
Issue	Possible Cause / Fix
🔇 Output cut off	Increase maxTokenCount or continuation loop
🚫 Fetch error	API not returning valid JSON or CORS issue
🔐 Bedrock permission denied	Add bedrock:InvokeModel IAM policy
⚙️ Frontend not loading	Update VITE_API_URL or CORS headers
📦 Large output	Lambda payload exceeds 6 MB – truncate output
### 📜 Licence

This project is licensed under the MIT License — free for personal and commercial use.
See the LICENSE
 file for full text.

### 🤝 Acknowledgements

🧠 Built for the AWS Hackathon — Track 3: Data & Anomaly Analyst Agent

☁️ Powered by Amazon Bedrock and AWS Lambda

💡 Special thanks to the open-source and AWS communities

### ✨ Created by @stag2402
