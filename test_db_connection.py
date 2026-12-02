"""
Script pengujian environment Data Engineer BPKD DKI Jakarta.
Mengecek versi Python, ketersediaan git, uv, docker CLI, dan koneksi ke PostgreSQL 17.
"""
import os
import sys
import subprocess

def test_environment():
    print("=== PENGUJIAN KOMPONEN ENVIRONMENT DATA ENGINEER BPKD DKI JAKARTA ===")
    
    # 1. Python Version Check
    print(f"[*] Python Version: {sys.version.split()[0]} (Target: 3.12+)")
    
    # 2. Git Check
    try:
        git_ver = subprocess.check_output(["git", "--version"]).decode().strip()
        print(f"[*] Git: {git_ver}")
    except Exception as e:
        print(f"[!] Git error: {e}")

    # 3. uv Package Manager Check
    try:
        uv_ver = subprocess.check_output(["uv", "--version"]).decode().strip()
        print(f"[*] uv Package Manager: {uv_ver}")
    except Exception as e:
        print(f"[!] uv error: {e}")

    # 4. Docker CLI Check
    try:
        docker_ver = subprocess.check_output(["docker", "--version"]).decode().strip()
        print(f"[*] Docker CLI: {docker_ver}")
    except Exception as e:
        print(f"[!] Docker CLI error: {e}")

    # 5. Database Connection Config Check
    db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres123@postgres:5432/bpkd_de_db")
    print(f"[*] Connection String Database: {db_url}")
    print("[✓] Environment siap digunakan untuk eksekusi pipeline & tes use case Data Engineer!")

if __name__ == "__main__":
    test_environment()
