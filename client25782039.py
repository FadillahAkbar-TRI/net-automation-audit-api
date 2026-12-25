"""
Client Application Network Device Monitoring.

File ini berfungsi sebagai client yang berkomunikasi
dengan REST API Flask menggunakan HTTP Request.

Fitur:
- Login user
- Menyimpan JWT Token
- Menampilkan menu CLI
"""
import requests

BASE_URL = "http://127.0.0.1:5039"

token = None
role = None


def view_all_devices():
    """
    Menampilkan seluruh perangkat jaringan.
    """
    headers = {
        "Authorization": f"Bearer {token}"
    }
    try:
        response = requests.get(
            f"{BASE_URL}/devices25782039",
            headers=headers
        )

        if response.status_code == 200:

            data = response.json()

            devices = data["data"]

            print("\n===== DAFTAR DEVICE =====")

            print(
                f"{'ID':<5}"
                f"{'HOSTNAME':<15}"
                f"{'IP ADDRESS':<18}"
                f"{'TYPE':<15}"
                f"{'STATUS':<10}"
            )

            print("-" * 70)

            for device in devices:

                print(
                    f"{device['id']:<5}"
                    f"{device['hostname']:<15}"
                    f"{device['ip_address']:<18}"
                    f"{device['device_type']:<15}"
                    f"{device['status']:<10}"
                )

        else:

            print("Gagal mengambil data")
            print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


def add_device():
    """
    Menambahkan perangkat jaringan.
    """

    headers = {
        "Authorization": f"Bearer {token}"
    }

    hostname = input("Hostname : ")
    ip_address = input("IP Address : ")
    device_type = input("Device Type : ")
    status = input("Status : ")

    try:
        response = requests.post(
            f"{BASE_URL}/devices25782039",
            headers=headers,
            json={
                "hostname": hostname,
                "ip_address": ip_address,
                "device_type": device_type,
                "status": status
            }
        )

        print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


def delete_device():
    """
    Menghapus perangkat jaringan.
    """

    headers = {
        "Authorization": f"Bearer {token}"
    }

    device_id = input(
        "Masukkan ID Device : "
    )

    try:
        response = requests.delete(
            f"{BASE_URL}/devices25782039/{device_id}",
            headers=headers
        )

        if response.status_code == 204:

            print("\nDevice berhasil dihapus")

        else:

            print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


def control_device():
    """
    Mengubah data perangkat jaringan.
    """

    headers = {
        "Authorization": f"Bearer {token}"
    }

    device_id = input("Masukkan ID Device : ")

    hostname = input("Hostname Baru : ")
    ip_address = input("IP Address Baru : ")
    device_type = input("Device Type Baru : ")
    status = input("Status Baru : ")

    try:
        response = requests.put(
            f"{BASE_URL}/devices25782039/{device_id}",
            headers=headers,
            json={
                "hostname": hostname,
                "ip_address": ip_address,
                "device_type": device_type,
                "status": status
            }
        )

        print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


def send_task():
    """
    Mengirim task execution ke device.
    """

    headers = {
        "Authorization": f"Bearer {token}"
    }

    device_id = input(
        "Masukkan ID Device : "
    )

    task_name = input(
        "Masukkan Nama Task : "
    )

    result = input(
        "Result (SUCCESS/FAILED) : "
    )

    log_message = input(
        "Pesan Log : "
    )
    try:
        response = requests.post(
            f"{BASE_URL}/devices25782039/{device_id}/tasks",
            headers=headers,
            json={
                "task_name": task_name,
                "result": result,
                "log_message": log_message
            }
        )

        print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


def view_task_execution():
    """
    Menampilkan seluruh task execution
    dari suatu perangkat.
    """

    headers = {
        "Authorization": f"Bearer {token}"
    }

    device_id = input(
        "Masukkan ID Device : "
    )

    try:
        response = requests.get(
            f"{BASE_URL}/devices25782039/{device_id}/tasks",
            headers=headers
        )

        if response.status_code == 200:

            data = response.json()

            print("\n===== TASK EXECUTION =====")
            print(
                f"Device ID : {data['device_id']}"
            )
            print(
                f"Hostname  : {data['hostname']}"
            )

            tasks = data["tasks"]

            if not tasks:

                print("\nBelum ada task execution")

            else:

                print("\nDaftar Task:")

                for task in tasks:

                    print("-" * 40)
                    print(
                        f"Task Name : "
                        f"{task['task_name']}"
                    )
                    print(
                        f"Result    : "
                        f"{task['result']}"
                    )
                    print(
                        f"Log       : "
                        f"{task['log_message']}"
                    )
                    print(
                        f"Waktu     : "
                        f"{task['timestamp']}"
                    )

        elif response.status_code == 403:

            print(
                "\nPERINGATAN!"
            )
            print(
                "Device sedang maintenance."
            )
            print(
                "Task execution tidak dapat diakses."
            )

        else:

            print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


def view_system_logs():
    """
    Menampilkan audit log sistem (Admin only).
    """

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:
        response = requests.get(
            f"{BASE_URL}/logs25782039",
            headers=headers
        )

        if response.status_code == 200:
            data = response.json()

            print("\n===== SYSTEM LOGS =====")

            for log in data["data"]:
                print("-" * 50)
                print(f"User ID  : {log['user_id']}")
                print(f"Device   : {log['hostname']}")
                print(f"Action   : {log['action']}")
                print(f"Time     : {log['timestamp']}")

        else:
            print(response.json())

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Tidak bisa terhubung ke server.")


while True:

    print("\n===== MENU AWAL =====")
    print("1. Login")
    print("0. Keluar")

    pilihan = input("Pilih: ")

    if pilihan == "1":

        username = input("Username: ")
        password = input("Password: ")

        response = requests.post(
            f"{BASE_URL}/login25782039",
            json={
                "username": username,
                "password": password
            }
        )

        if response.status_code == 200:

            token = response.json()["access_token"]
            role = response.json()["role"]

            print("\nLogin Berhasil")
            print("Token tersimpan")

            while True:

                print("\n===== MENU UTAMA =====")
                print("1. View All Devices")
                print("2. Add New Device")
                print("3. Delete Device")
                print("4. Control Device")
                print("5. Send Task Automation")
                print("6. View Task Execution")
                print("7. View System Logs")
                print("0. Logout")

                pilih = input("Pilih: ")

                if pilih == "1":
                    view_all_devices()

                elif pilih == "2":
                    add_device()

                elif pilih == "3":
                    delete_device()

                elif pilih == "4":
                    control_device()

                elif pilih == "5":
                    send_task()

                elif pilih == "6":
                    view_task_execution()

                elif pilih == "7":
                    view_system_logs()

                elif pilih == "0":
                    print("\nLogout berhasil. Kembali ke menu login...")
                    break

                else:
                    print("Pilihan tidak valid")

        else:

            print("\nLogin gagal")
            print(response.json())

    elif pilihan == "0":
        break

    else:
        print("Pilihan tidak valid")
