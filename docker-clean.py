import subprocess
import time

def get_containers():
    """Возвращает список ID всех контейнеров (включая остановленные)."""
    result = subprocess.run(
        ["docker", "ps", "-a", "-q"],
        capture_output=True,
        text=True
    )
    return result.stdout.strip().splitlines()

def stop_and_remove_container(container_id):
    """Останавливает и удаляет контейнер по ID."""
    print(f"Останавливаю контейнер {container_id}...")
    subprocess.run(["docker", "stop", container_id], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    subprocess.run(["docker", "rm", container_id], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"Контейнер {container_id} удалён.")

def main():
    while True:
        containers = get_containers()
        if not containers:
            print("Все контейнеры удалены.")
            break
        for cid in containers:
            stop_and_remove_container(cid)
        # Небольшая пауза, чтобы docker успел обновить список
        time.sleep(1)

if __name__ == "__main__":
    main()

