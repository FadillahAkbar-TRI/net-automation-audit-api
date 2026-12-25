from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
"""
Model database untuk sistem Network Device Monitoring.

Berisi:
- Konfigurasi Flask dan SQLAlchemy
- Model User
- Model NetworkDevice
- Model TaskExecution
"""


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///network.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "25782039"


db = SQLAlchemy(app)


class User(db.Model):
    """
    Model untuk data pengguna sistem.

    Attributes:
        id (int):
            Primary key user.

        username (str):
            Username unik pengguna.

        password (str):
            Password pengguna.

        role (str):
            Hak akses pengguna.
            Nilai default: Viewer
    """

    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String, default="Viewer")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "password": self.password,
            "role": self.role
        }


class NetworkAdminLog(db.Model):
    """
    Model untuk menyimpan riwayat
    aktivitas perangkat jaringan.
    """

    __tablename__ = "network_admin_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    device_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "networkdevice.id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    hostname = db.Column(
        db.String(100)
    )

    action = db.Column(
        db.String(255)
    )

    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.now() + timedelta(hours=7)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "device_id": self.device_id,
            "hostname": self.hostname,
            "action": self.action,
            "timestamp": self.timestamp
        }


class NetworkDevice(db.Model):
    """
    Model untuk perangkat jaringan.

    Attributes:
        id (int):
            Primary key perangkat.

        hostname (str):
            Nama perangkat.

        ip_address (str):
            Alamat IP perangkat.

        device_type (str):
            Jenis perangkat
            (Router, Switch, dll).

        status (str):
            Status perangkat.
            Default: UP

        created_by_npm (str):
            NPM pembuat data.

        tasks (list):
            Relasi ke tabel TaskExecution.
    """

    __tablename__ = "networkdevice"

    id = db.Column(
        db.Integer, primary_key=True
    )

    hostname = db.Column(
        db.String(100), unique=True, nullable=False
    )

    ip_address = db.Column(
        db.String(50), unique=True, nullable=False
    )

    device_type = db.Column(
        db.String(50), nullable=False
    )

    status = db.Column(
        db.String(20), default="UP"
    )

    created_by_npm = db.Column(
        db.String(10)
    )

    tasks = db.relationship(
        "TaskExecution",
        backref="device",
        lazy=True,
    )

    def to_dict(self):
        return {
            "id": self.id,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "device_type": self.device_type,
            "status": self.status,
            "created_by_npm": self.created_by_npm,
            "tasks": [
                task.to_dict()
                for task in self.tasks
            ]
        }


class TaskExecution(db.Model):
    """
    Model untuk riwayat eksekusi task
    pada perangkat jaringan.

    Attributes:
        id (int):
            Primary key task.

        task_name (str):
            Nama task.

        result (str):
            Hasil task
            (SUCCESS atau FAILED).

        log_message (str):
            Pesan log task.

        timestamp (datetime):
            Waktu task dijalankan.

        device_id (int):
            Foreign key ke NetworkDevice.
    """
    __tablename__ = "taskexecution"

    id = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(15))
    result = db.Column(db.String(15))
    log_message = db.Column(db.String(255))
    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.now() + timedelta(hours=7)
    )
    device_id = db.Column(db.Integer, db.ForeignKey(
        "networkdevice.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "task_name": self.task_name,
            "result": self.result,
            "log_message": self.log_message,
            "timestamp": self.timestamp,
            "device_id": self.device_id
        }
