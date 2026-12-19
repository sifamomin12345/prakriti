# Prakriti Detection Chatbot

A Flask web application with an interactive chatbot that asks a set of questions about a person's physical and mental characteristics and uses a machine learning model to predict their **Prakriti** (Ayurvedic body constitution): **Vata, Pitta or Kapha**.

## How It Works

1. The user opens the web app and starts the chatbot.
2. The chatbot asks a series of questions about body type, digestion, sleep, temperament and other traits.
3. The answers are converted into features and passed to the trained machine learning model.
4. The model predicts the user's Prakriti type, and the result is shown in the chat.

## Features

- Conversational chatbot that guides the user through the Prakriti assessment questions
- Machine learning model that predicts the Prakriti type from the user's answers
- Flask web application with HTML templates
- SQLite database support for storing responses and results
- Logging for tracking app activity and errors
- Diet recommendation module

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python |
| Web framework | Flask |
| Machine learning | Python ML libraries |
| Chatbot | Intent-based chatbot (`intents.json`, `chatModule.py`) |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |

## Project Structure

```
prakriti/
├── Flaskapp.py          # Main Flask application
├── chatModule.py        # Chatbot logic
├── question.py          # Question flow for the Prakriti assessment
├── diet.py              # Diet recommendations
├── database.py          # Database connection and queries
├── models.py            # Database models
├── datasetCreator.py    # Builds the training dataset
├── utils.py             # Helper functions
├── logger.py            # Logging setup
├── intents.json         # Chatbot intents and responses
├── Training/            # Model training code
├── Models/              # Saved trained models
├── dataset/             # Dataset files
├── templates/           # HTML templates
├── static/Images/       # Images used by the web app
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/sifamomin12345/prakriti.git
cd prakriti
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install the required libraries

Install Flask and the Python libraries imported in the project files, for example:

```bash
pip install flask pandas numpy scikit-learn
```

### 4. Run the application

```bash
python Flaskapp.py
```

Then open **http://127.0.0.1:5000** in your browser.

## About Prakriti

In Ayurveda, **Prakriti** is a person's natural body constitution, decided by three doshas:

- **Vata:** air and space; linked with movement, creativity and a lean build
- **Pitta:** fire and water; linked with metabolism, focus and a medium build
- **Kapha:** earth and water; linked with stability, strength and a sturdy build

This project is built for educational and learning purposes and is not a medical diagnosis.

## Future Improvements

- Improve model accuracy with a larger dataset
- Add personalised diet and lifestyle recommendations for each Prakriti type
- Deploy the application online
- Add user login and result history

## Author

**Sifa Momin**
Data Analytics / Data Engineering | PGCP-BDA, CDAC

[LinkedIn](https://www.linkedin.com/in/sifamomin/) | [GitHub](https://github.com/sifamomin12345)
