import logging

from uac.app import CollectorApplication

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


def main():
    app = CollectorApplication()
    app.start()


if __name__ == "__main__":
    main()
