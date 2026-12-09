import subprocess


def get_cow_list():
    result = subprocess.run(["cowsay", "-l"], capture_output=True, text=True)
    lines = result.stdout.strip().split("\n")
    cows = []
    for line in lines[1:]:
        cows.extend(line.split())
    return cows


def main():
    cows = get_cow_list()
    for cow in cows:
        message = f"hello, I'm a {cow}"
        result = subprocess.run(
            ["cowsay", "-f", cow, message], capture_output=True, text=True
        )
        print(result.stdout)


if __name__ == "__main__":
    main()
