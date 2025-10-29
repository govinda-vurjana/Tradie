# Tradie: An Automated Trading Bot

**Tradie** is an automated trading bot that uses a combination of computer vision, machine learning, and AI to make trading decisions. It interacts with a trading platform's UI to execute trades, making it a versatile solution for platforms that don't offer an API.

## Table of Contents

- [Features](#features)
- [How it Works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Disclaimer](#disclaimer)

## Features

*   **Automated Trading**: Executes trades automatically based on a predefined strategy.
*   **Computer Vision**: Uses `pyautogui` and `pytesseract` to read information from the screen and interact with the trading platform's UI.
*   **Machine Learning**: Employs a machine learning model to predict price trends based on OHLC (Open, High, Low, Close) data.
*   **AI-Powered Decisions**: Leverages the OpenAI API to analyze chart images and provide trading signals.
*   **RAG-Based Similarity Search**: Uses a Retrieval-Augmented Generation (RAG) agent to find similar historical trading scenarios and inform decisions.
*   **Compounding Strategy**: Implements a compounding trade strategy to reinvest profits and potentially accelerate gains.
*   **Configurable**: All trading parameters, UI coordinates, and file paths are centralized in a single configuration file for easy modification.
*   **Data Logging**: Saves detailed snapshots of each trade, including OHLC data, indicators, predictions, and trade results, for later analysis.

## How it Works

The trading process is orchestrated by the `autotrade.py` script, which uses a combination of different modules to make trading decisions. Here's a high-level overview of the process:

1.  **Chart Analysis**: The bot starts by analyzing the trading chart. It uses `pyautogui` to take a screenshot of the chart and then uses different methods to analyze it:
    *   **OHLC Data Extraction**: It uses OCR to extract the OHLC data from the chart.
    *   **Image-based Analysis**: It sends the chart image to the OpenAI API for analysis, which returns a "BUY" or "SELL" signal.
2.  **Prediction and Decision Making**: The bot then uses a combination of a machine learning model and a RAG agent to predict the price trend and make a trading decision.
    *   **Machine Learning Model**: A `TrendPredictor` model (from `demo.py`) predicts the trend based on the extracted OHLC data.
    *   **RAG Agent**: A RAG agent (`rag_agent.py`) searches for similar historical trading scenarios to provide additional context for the decision.
3.  **Trade Execution**: Based on the analysis and predictions, the bot decides whether to place a "BUY" or "SELL" trade. It uses `pyautogui` to click the corresponding button on the trading platform's UI.
4.  **Result Monitoring**: After placing a trade, the bot monitors the result by using OCR to read the profit/loss from the trade panel.
5.  **Data Logging**: The bot saves a snapshot of each trade to a CSV file (`rag_snapshots.csv`). This snapshot includes the OHLC data, indicators, predictions, and the final trade result.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    ```
2.  **Install the dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Install Tesseract OCR**:
    Tradie uses `pytesseract` for OCR, which requires the Tesseract OCR engine to be installed. You can download it from the official Tesseract website. Make sure to add the Tesseract installation directory to your system's PATH.

## Usage

1.  **Configure the bot**:
    *   Open the `trading_config.py` file and update the UI coordinates to match your trading platform's layout. You can use the `getcoordinates.py` script to get the coordinates of the different UI elements.
    *   Set your OpenAI API key in the `tradie.py` file.
2.  **Run the bot**:
    ```bash
    python autotrade.py
    ```

## Configuration

The `trading_config.py` file contains all the configuration parameters for the trading bot. Here's a brief overview of the different sections:

*   **`UI_COORDINATES`**: This section contains the coordinates of all the UI elements the bot interacts with.
*   **`TRADING_PARAMETERS`**: This section defines the trading strategy's parameters, such as the compounding prices, timing delays, and confidence thresholds.
*   **`FILE_PATHS`**: This section specifies the paths for data storage, logs, and other files.

## Disclaimer

Automated trading involves significant risks, and you should never trade with money you can't afford to lose. This project is for educational purposes only and should not be used for live trading without a thorough understanding of the risks involved. The author is not responsible for any financial losses you may incur as a result of using this software.