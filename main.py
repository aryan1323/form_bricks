import argparse
import subprocess
import sys
import os

from core.seeder import run_seeder
from core.generator import main as generate_seed


def run_command(command):
    try:
        subprocess.run(command, check=True, shell=True)
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        sys.exit(1)


def up():
    if not os.path.exists("docker-compose.yml"):
        print("docker-compose.yml missing")
        return
    run_command("docker compose up -d")
    print("Formbricks is running")


def down():
    run_command("docker compose down")
    print("Cleaned up")


def seed():
    run_seeder()
    print("Seeded")


def generate():
    generate_seed()
    print("Generated")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("service", choices=["formbricks"])
    parser.add_argument("action", choices=["up", "down", "generate", "seed"])

    if len(sys.argv) < 3:
        print("Usage: python main.py formbricks <action>")
        sys.exit(1)

    args = parser.parse_args()

    if args.action == "up":
        up()
    elif args.action == "down":
        down()
    elif args.action == "generate":
        generate()
    elif args.action == "seed":
        seed()


if __name__ == "__main__":
    main()
