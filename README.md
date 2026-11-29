# AI-Based Disaster and Emergency Social Media Monitoring System

[GitHub Repository](https://github.com/riya9900/AI-Disaster-Monitoring-System)

## Project Overview
An AI-powered emergency monitoring system that tracks public social media posts during natural disasters across English, Hindi, and Punjabi. The platform filters noise and duplicate reports, detects urgent needs, and organizes data on an interactive dashboard to assist relief coordinators.

## Key Features
- **Real-Time Feed**: Live monitoring stream with urgency scoring, search, and category filters.
- **Interactive Map**: Visualizes reported incidents with verified coordinates on a real-time map.
- **Multilingual Analysis**: Processes disaster alerts in English, Hindi, and Punjabi.
- **Emergency Needs Detection**: Automatically extracts requests for medical aid, food, water, shelter, and rescue boats.
- **Human Verification**: Review system requiring human reviewers to confirm or reject rescue alerts and claims.

## Tech Stack
- **Frontend**: React, TypeScript, Vite, Tailwind CSS, Leaflet
- **Backend**: Python, FastAPI, SQLAlchemy
- **Database**: SQLite (Development), PostgreSQL (Production)
- **AI / NLP**: scikit-learn (TF-IDF + Logistic Regression), multilingual lexicons, gazetteer

## Limitations
- **Simulated Data**: The built-in disaster events and posts are simulated for testing and demonstration purposes.
- **Human Verification Required**: AI predictions are assistive tools and must always be confirmed by human reviewers before taking emergency action.
- **Language & Location Coverage**: Currently focused on English, Hindi, and Punjabi, with location mapping prioritized for major Indian cities and states.
