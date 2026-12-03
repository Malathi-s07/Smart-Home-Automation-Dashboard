# Simulated Smart Home Automation Dashboard

An AI mini-project that demonstrates a software-only smart home automation dashboard using a simulated sensor-fusion algorithm.

**Project:** AI Mini Project (AL23311)  
**Student:** Malathi S  
**Department:** Artificial Intelligence and Data Science

## Project Overview

This project simulates smart home monitoring and automation using sensor readings. It combines temperature, humidity, light intensity, motion, and smoke readings to make rule-based decisions about lighting, fan operation, and alert status.

The project is entirely software-based. It does not require physical sensors or appliances.

## Features

- Simulated sensor readings for three rooms:
  - Living Room
  - Bedroom
  - Kitchen
- Four simulation scenarios:
  - Normal
  - Dark room with motion
  - High temperature
  - Smoke emergency
- Data preprocessing:
  - Duplicate removal
  - Invalid-row rejection
  - Missing-value handling using forward fill
  - Outlier detection and flagging
- Weighted sensor-fusion algorithm
- Automatic light and fan decisions
- Normal, warning, and emergency alerts
- Live dashboard with Start, Pause, Reset, and Single Step controls
- Manual light and fan overrides
- Sensor data analysis, charts, and statistics
- Rule-validation test cases
- Processed CSV download

## Technologies Used

- Python
- Streamlit
- NumPy
- Pandas

## Project Structure

```text
Smart-Home-Automation-Dashboard/
│
├── app.py
├── fusion.py
├── preprocessing.py
├── sensors.py
├── test_fusion.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

**Prerequisites:** Python 3.9 or newer and Git.

1. Clone the repository:

```bash
git clone https://github.com/Malathi-s07/Smart-Home-Automation-Dashboard.git
```

2. Open the project folder:

```bash
cd Smart-Home-Automation-Dashboard
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate it on Windows:

```bash
.venv\Scripts\activate
```

For macOS or Linux:

```bash
source .venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Dashboard

Start the application using:

```bash
streamlit run app.py
```

The dashboard will open in your web browser.

## Sensor-Fusion Logic

The project uses weighted sensor scores and threshold-based rules.

| Output | Decision rule |
|---|---|
| Light ON | Motion detected and light intensity below 150 lux |
| Fan ON | Heat score is at least 0.60 |
| WARNING | Fire score is at least 0.35 |
| EMERGENCY | Smoke level is at least 60 or fire score is at least 0.60 |

**Heat score:**

`0.7 × normalized temperature + 0.3 × normalized humidity`

**Fire score:**

`0.7 × normalized smoke level + 0.3 × normalized temperature`

During an emergency, the fan is forced OFF and the light is forced ON.

All thresholds and weights are simulation assumptions, not certified safety standards.

## Run Validation Tests

Execute the test file:

```bash
python test_fusion.py
```

The test script checks nine predefined scenarios and reports whether each expected decision matches the actual output.

## Limitations

- Sensor readings are simulated; no physical hardware is connected.
- Automation decisions use predefined thresholds and rules.
- The system is a demonstration and must not be used as a real fire-detection or safety system.

## Future Enhancements

- Integration with real IoT sensors
- Machine-learning-based prediction
- Historical data storage
- User authentication
- More advanced analytics and visualizations

## GitHub Repository

https://github.com/Malathi-s07/Smart-Home-Automation-Dashboard

---

**Developed by Malathi S**  
Department of Artificial Intelligence and Data Science
