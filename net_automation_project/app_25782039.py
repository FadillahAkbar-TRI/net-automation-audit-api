from flask import request, jsonify, abort
from models_25782039 import (
    app,
    db,
    User,
    NetworkDevice,
    TaskExecution,
    NetworkAdminLog
)
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from werkzeug.security import generate_password_hash, check_password_hash

jwt = JWTManager(app)


def admin_required():

    claims = get_jwt()

    if claims["role"] != "Admin":
        return jsonify({
            "status": "failed",
            "message": "Akses ditolak. Hanya Admin."
        }), 403

    return None


def seed_database():
    """
    Mengisi database dengan data awal (seed data).

    Fungsi ini akan:
    - Menambahkan user default jika tabel User kosong:
        - admin (role: Admin)
        - viewer (role: Viewer)

    - Menambahkan perangkat jaringan default jika tabel
      NetworkDevice kosong:
        - Router01
        - Switch01

    - Menambahkan task execution awal untuk perangkat.

    Data hanya ditambahkan jika tabel terkait
    belum memiliki isi.

    Returns:
        None
    """

    if User.query.count() == 0:

        admin = User(
            username="admin",
            password="admin123",
            role="Admin"
        )

        viewer = User(
            username="viewer",
            password="viewer123",
            role="Viewer"
        )

        db.session.add_all([admin, viewer])

    if NetworkDevice.query.count() == 0:

        device1 = NetworkDevice(
            hostname="Router01",
            ip_address="192.168.1.1",
            device_type="Router",
            status="UP",
            created_by_npm="25782039"
        )

        device2 = NetworkDevice(
            hostname="Switch01",
            ip_address="192.168.1.2",
            device_type="Switch",
            status="UP",
            created_by_npm="25782039"
        )

        db.session.add_all([device1, device2])

        db.session.commit()

        task1 = TaskExecution(
            task_name="PING CHECK",
            result="SUCCESS",
            log_message="Ping berhasil",
            device_id=device1.id
        )

        task2 = TaskExecution(
            task_name="OSPF Status Check",
            result="FAILED",
            log_message="Neighbor OSPF tidak ditemukan",
            device_id=device2.id
        )

        db.session.add_all([task1, task2])

        db.session.commit()


@app.route("/devices25782039", methods=["GET"])
@jwt_required()
def get_devices():
    """
    Mengambil seluruh data perangkat jaringan.

    Returns:
        JSON:
            List data perangkat.
    """

    device_type = request.args.get("device_type")

    if device_type:

        devices = NetworkDevice.query.filter_by(
            device_type=device_type
        ).all()

        if not devices:
            return jsonify({
                "data": [],
                "message":
                f"Tidak ada perangkat yang ditemukan "
                f"dengan tipe: {device_type}",
                "status": "success"
            }), 200

        return jsonify({
            "data": [
                device.to_dict()
                for device in devices
            ],
            "status": "succes"
        }), 200

    devices = NetworkDevice.query.all()

    return jsonify({
        "data": [
            device.to_dict()
            for device in devices
        ],
        "status": "success"
    }), 200


@app.route("/devices25782039/<int:id>", methods=["GET"])
@jwt_required()
def get_device(id):
    """
    Mengambil perangkat berdasarkan ID.

    Args:
        id (int): ID perangkat.

    Returns:
        JSON:
            Data perangkat jika ditemukan,
            error jika tidak ditemukan.
    """
    device = NetworkDevice.query.get(id)

    if not device:
        abort(404, description="Device tidak ditemukan")

    return jsonify(device.to_dict()), 200


@app.route("/devices25782039", methods=["POST"])
@jwt_required()
def add_devices25782039():

    access = admin_required()

    if access:
        return access

    """
    Menambahkan perangkat baru.

    Request Body:
        {
            "hostname": str,
            "ip_address": str,
            "device_type": str,
            "status": str
        }

    Returns:
        JSON:
            Data perangkat yang berhasil ditambahkan
            atau pesan error.
    """

    try:
        data = request.json

        hostname_exist = NetworkDevice.query.filter_by(
            hostname=data["hostname"]
        ).first()

        if hostname_exist:

            return jsonify({
                "error": "hostname sudah digunakan."
            }), 400

        ip_exist = NetworkDevice.query.filter_by(
            ip_address=data["ip_address"]
        ).first()

        if ip_exist:

            return jsonify({
                "error": "Ip Address sudah digunakan."
            }), 400

        device = NetworkDevice(
            hostname=data["hostname"],
            ip_address=data["ip_address"],
            device_type=data["device_type"],
            status=data["status"],
            created_by_npm="25782039"
        )

        db.session.add(device)
        db.session.commit()

        user_id = int(get_jwt_identity())

        log = NetworkAdminLog(
            user_id=user_id,
            device_id=device.id,
            hostname=device.hostname,
            action="CREATE DEVICE"
        )

        db.session.add(log)
        db.session.commit()

        device = NetworkDevice.query.get(device.id)

        return jsonify(
            device.to_dict()
        ), 201

    except KeyError:
        return jsonify({
            "error": "Field tidak lengkap"
        }), 400


@app.route("/devices25782039/<int:id>", methods=["PUT"])
@jwt_required()
def edit_devices(id):

    access = admin_required()

    if access:
        return access

    """
    Mengubah data perangkat berdasarkan ID.

    Args:
        id (int): ID perangkat.

    Request Body:
        {
            "hostname": str,
            "ip_address": str,
            "device_type": str,
            "status": str
        }

    Returns:
        JSON:
            Data terbaru jika berhasil,
            atau pesan error.
    """

    data = request.json

    try:

        device = NetworkDevice.query.get(id)
        if not device:
            return jsonify({
                "error": "Device tidak ditemukan"
            }), 400

        hostname_exist = NetworkDevice.query.filter(
            NetworkDevice.hostname ==
            data["hostname"],
            NetworkDevice.id != id

        ).first()

        if hostname_exist:
            return jsonify({
                "error": "hostname sudah digunakan"
            }), 400

        ip_exist = NetworkDevice.query.filter(
            NetworkDevice.ip_address ==
            data["ip_address"],
            NetworkDevice.id != id

        ).first()

        if ip_exist:
            return jsonify({
                "error": "Ip Address sudah digunakan."
            }), 400

        device.hostname = data["hostname"]
        device.ip_address = data["ip_address"]
        device.device_type = data["device_type"]
        device.status = data["status"]

        db.session.commit()

        user_id = int(get_jwt_identity())

        log = NetworkAdminLog(
            user_id=user_id,
            device_id=device.id,
            hostname=device.hostname,
            action="UPDATE DEVICE"
        )

        db.session.add(log)
        db.session.commit()

        return jsonify(
            device.to_dict()
        ), 200

    except KeyError:
        return jsonify({
            "error": "Field tidak lengkap"
        }), 400


@app.route("/devices25782039/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_devices(id):

    access = admin_required()

    if access:
        return access

    """
    Menghapus perangkat berdasarkan ID.

    Args:
        id (int): ID perangkat.

    Returns:
        JSON:
            Status berhasil dihapus atau pesan error.
    """
    device = NetworkDevice.query.get(id)
    if device:

        db.session.commit()
        user_id = int(get_jwt_identity())

        log = NetworkAdminLog(
            user_id=user_id,
            device_id=device.id,
            hostname=device.hostname,
            action="DELETE DEVICE"
        )

        db.session.add(log)

        TaskExecution.query.filter_by(
            device_id=id
        ).delete()

        db.session.delete(device)
        db.session.commit()

        return " ", 204

    return jsonify({
        "error": f"device dengan ID {id} tidak ditemukan"
    }), 404


@app.route("/register25782039", methods=["POST"])
def add_user():
    """
    Mendaftarkan user baru.

    Request Body:
        {
            "username": str,
            "password": str,
            "role": str
        }

    Role yang diperbolehkan:
        - Admin
        - Viewer

    Returns:
        JSON:
            - Data user jika berhasil dibuat.
            - Pesan error jika username sudah digunakan
              atau role tidak valid.
    """

    data = request.json

    if not data or "username" not in data or "password" not in data:
        return jsonify({
            "status": "failed",
            "messege": "Username dan Password wajib diisi"
        }), 400

    user_exist = User.query.filter_by(
        username=data["username"]
    ).first()

    if user_exist:
        return jsonify({
            "error": "Username sudah digunakan"
        }), 400

    if data["role"] not in ["Admin", "Viewer"]:
        return jsonify({
            "error": "Role hanya Admin atau Viewer"
        }), 400

    user = User(
        username=data["username"],
        password=generate_password_hash(data["password"]),
        role=data["role"]
    )

    db.session.add(user)
    db.session.commit()

    return jsonify(
        user.to_dict()
    ), 201


@app.route("/devices25782039/<int:device_id>/tasks", methods=["GET"])
def get_device_tasks(device_id):
    """
    Mengambil seluruh task execution
    berdasarkan perangkat tertentu.

    Args:
        device_id (int):
            ID perangkat jaringan.

    Returns:
        JSON:
            Jika device ditemukan:
            {
                "device_id": int,
                "hostname": str,
                "tasks": list,
                "status": str
            }

            Jika device tidak ditemukan:
            {
                "message": str,
                "status": str
            }
    """

    device = NetworkDevice.query.get(device_id)

    if not device:
        return jsonify({
            "message": "Device tidak ditemukan",
            "status": "failed"
        }), 404

    if device.status.lower() == "maintenance":
        return jsonify({
            "status": "failed",
            "message":
            "Access denied. Device is under maintenance."
        }), 403

    return jsonify({
        "device_id": device.id,
        "hostname": device.hostname,
        "tasks": [
            task.to_dict()
            for task in device.tasks
        ],
        "status": "success"
    }), 200


@app.route("/login25782039", methods=["POST"])
def login():
    """
    Melakukan autentikasi pengguna dan
    menghasilkan JWT access token.

    Request Body:
        {
            "username": str,
            "password": str
        }

    Returns:
        JSON:
            Jika login berhasil:
            {
                "access_token": str
            }

            Jika username atau password salah:
            {
                "status": "failed",
                "message": "Invalid Credentials"
            }

            Jika field tidak lengkap:
            {
                "status": "failed",
                "message":
                "Username dan password wajib diisi"
            }
    """
    data = request.json

    if (
        not data or
        "username" not in data or
        "password" not in data
    ):
        return jsonify({
            "status": "failed",
            "message": "Username dan password wajib diisi"
        }), 400

    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(
        username=username
    ).first()

    if not user:
        return jsonify({
            "status": "failed",
            "message": "Invalid Credentials"
        }), 401

    if not check_password_hash(
        user.password,
        password
    ):
        return jsonify({
            "status": "failed",
            "message": "Invalid Credentials"
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "username": user.username,
            "role": user.role
        }
    )

    return jsonify({
        "access_token": access_token,
        "role": user.role
    }), 200


@app.route("/me25782039", methods=["GET"])
@jwt_required()
def get_profile():
    """
    Mengambil data user yang sedang login
    berdasarkan JWT token.

    Returns:
        JSON:
            Data user aktif.
    """

    user_id = get_jwt_identity()

    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "status": "failed",
            "message": "User tidak ditemukan"
        }), 404

    return jsonify({
        "status": "success",
        "data": {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
    }), 200


@app.route("/devices25782039/<int:device_id>/tasks", methods=["POST"])
@jwt_required()
def add_task(device_id):

    access = admin_required()

    if access:
        return access
    """
    Menambahkan task execution
    ke perangkat tertentu.

    Hak akses:
        Admin Only
    """

    device = NetworkDevice.query.get(device_id)

    if not device:
        return jsonify({
            "status": "failed",
            "message": "Device tidak ditemukan"
        }), 404

    data = request.json

    task = TaskExecution(
        task_name=data["task_name"],
        result=data["result"],
        log_message=data["log_message"],
        device_id=device_id
    )

    db.session.add(task)
    db.session.commit()

    user_id = int(get_jwt_identity())

    log = NetworkAdminLog(
        user_id=user_id,
        device_id=device.id,
        hostname=device.hostname,
        action="ADD TASK EXECUTION"
    )

    db.session.add(log)
    db.session.commit()

    return jsonify(
        task.to_dict()
    ), 201


@app.route("/logs25782039", methods=["GET"])
@jwt_required()
def get_logs():

    access = admin_required()

    if access:
        return access
    """
    Menampilkan seluruh riwayat
    audit trail log aktivitas sistem.

    Hak akses:
        Admin Only

    Returns:
        JSON:
            Seluruh data log aktivitas.
    """

    logs = NetworkAdminLog.query.order_by(
        NetworkAdminLog.timestamp.desc()
    ).all()

    return jsonify({
        "status": "success",
        "data": [
            log.to_dict()
            for log in logs
        ]
    }), 200


if __name__ == '__main__':
    """
    Menjalankan Flask server pada port 5039.
    """
    with app.app_context():

        db.create_all()

        seed_database()

    app.run(debug=True, port=5039)
