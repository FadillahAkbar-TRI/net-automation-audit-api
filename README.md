# Network Automation & Audit REST API (`net-automation-audit-api`)

A Python network automation and audit logging application built with **Flask** and **SQLAlchemy**. Developed as part of the Network Automation coursework at **Politeknik Negeri Lampung**, this project demonstrates how to expose automated network operations through a structured REST API paired with a client script for request handling and audit tracking.

---

## ⚙️ Key Features

* **REST API Backend (`net_automation_project`):** Manages network automation endpoints and persists audit logs using Flask-SQLAlchemy.
* **Automated Client Script (`client25782039.py`):** Sends structured API requests with built-in exception/error handling for reliable network operations.
* **Audit Logging:** Records and displays operational audit logs to track actions and troubleshooting history.

---

## 📂 Repository Structure

| Path | Description |
| :--- | :--- |
| `net_automation_project/` | Flask-SQLAlchemy backend application handling routes, models, and audit log storage |
| `client25782039.py` | Python client script to interact with the REST API with error handling |

---

## 🚀 Getting Started

1. **Clone the repository:**

```bash
git clone [https://github.com/FadillahAkbar-TRI/net-automation-audit-api.git](https://github.com/FadillahAkbar-TRI/net-automation-audit-api.git)
cd net-automation-audit-api
```

2. **Install dependencies:**

```bash
pip install flask flask-sqlalchemy requests
```

3. **Run the API server and client:**
   Start the Flask server inside `net_automation_project/`, then run the client script in a separate terminal:

```bash
python client25782039.py
```

*(Adjust the entry point filename inside `net_automation_project/` according to your local setup.)*

---

## 🛠️ Tech Stack

* **Language:** Python 3
* **Backend Framework:** Flask, Flask-SQLAlchemy
* **Architecture:** REST API, Client-Server Model

---

## 👤 Author

**Fadillah Akbar** (`25782039`)  
D-IV Teknologi Rekayasa Internet — Politeknik Negeri Lampung  
GitHub: [@FadillahAkbar-TRI](https://github.com/FadillahAkbar-TRI)
