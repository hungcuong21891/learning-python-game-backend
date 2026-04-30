import sys
from .scores import clamp_score


def main():
    raw = sys.argv[1]
    print(clamp_score(int(raw), 0, 100))


if __name__ == "__main__":
    main()
