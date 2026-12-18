import sys
from urllib.error import URLError
from urllib.request import urlopen


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 tools/healthcheck.py URL")
        return 1

    url = sys.argv[1].rstrip("/") + "/health"

    try:
        with urlopen(url, timeout=3) as response:
            if response.status == 200:
                print("Service is healthy")
                return 0

    except (URLError, OSError, ValueError):
        print("Service is unavailable")
        return 1

    print("Service is unavailable")
    return 1


if __name__ == "__main__":
    sys.exit(main())
