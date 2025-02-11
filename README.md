# INTERTOLL

# softeng24-26

## Introduction

The Greek highway network has expanded significantly in recent years, with eight different operators managing toll stations at strategic locations. These stations help cover the costs of highway construction and maintenance while also serving the financial interests of the operators. The presence of multiple operators and toll systems creates the need for a unified system that can efficiently and transparently manage debts between operators. Without such a solution, financial disputes and operational challenges could negatively impact the network’s harmony.

The goal of the software is to provide a comprehensive and transparent solution for managing these debts, ensuring the seamless and uninterrupted use of the network by drivers. In doing so, it enhances the functionality and efficiency of the Greek highway network while also offering an improved service experience to users.

Additionally, the software includes an interactive map that provides information on toll locations, the number of crossings, and the associated costs for each station. This map is highly useful, as it offers a comprehensive visual overview of the toll network, making it easier for operators to quickly identify areas with increased traffic or economic activity.

## Functionality

### 🏦 Debt Calculation & Payments
- View outstanding balances and filter by time period.
- Securely settle payments through the platform.

### 🗺️ Interactive Toll Map
- Displays toll locations, traffic volume, and corresponding toll fees.
- Helps operators monitor financial and operational activity.

### 🔐 User Authentication & Role-Based Access
- Secure login for toll operators.
- Access restricted to relevant toll station data.

### ⚡ Real-Time Data Processing
- Ensures up-to-date calculations of transactions and toll crossings.

### 🔒 Performance & Security Compliance
- Optimized for high availability and speed.
- Implements encryption, secure authentication, and HTTPS communication.

## Development Stack

-**database:** MySQL

-**back-end:** Python Flask

-**cli-client**: Python

-**front-end:** React, Vite

## Installation Instructions

1. git clone "https://github.com/ntua/softeng24-26.git".
2. Install python, pip.
3. Install node.js, npm.
4. Install MySQL, MySQL Workbench.
5. Install Vite .

6. Go to "softeng24-26\back-end" and run: "pip install -r requirements.txt".
7. Go to "softeng24-26\cli-client and run: "pip install -r requirements.txt".
8. Go to "softeng24-26\front-end\my-app and run npm install.

## Setup Instructions

1. Establish a new MySQL connection.
2. Run the schema.sql file in MySQL Workbench.
3. Go to config.py and modify the database URI in line 9 to match your connection details.
4. Go to "softeng24-26\back-end" and run: "python run.py".
5. Open Windows Defender Firewall and go to inbound rules tab, click new rule, port, next and in specific local port write 5173, next, next, finish.
6. Go to "softeng24-26\front-end\my-app" and run: "npm run dev".
7. Go to environment variables and add to the path variables: "softeng24-26\cli-client".

## Usage Instructions

-**API base URL:** https://{{host}}:9115/api

-**Front-end base URL:** http://{{host}}:5173

-**CLI commands:** run "se2426 --help"

## Deployed Services

-**Back-end server:** https://softeng2426.hopto.org/

-**Front-end server:** https://softeng24-26.vercel.app/

## Developers

This project was created by:

**Dimitrios Thanogiannis:** Back-end developer

**Dimitrios Karatzanos:** Back-end developer

**Sotirios Dareiotis:** Data engineer and cli operations developer

**Emmanouil Charalampos Papalexandrakis:** Front-end developer
