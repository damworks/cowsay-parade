import subprocess


def get_cow_list():
    result = subprocess.run(["cowsay", "-l"], capture_output=True, text=True)
    lines = result.stdout.strip().split("\n")
    cows = []
    for line in lines[1:]:
        cows.extend(line.split())
    return cows


def run_cowsay(cow, message=None):
    if message is None:
        message = f"hello, I'm a {cow}"
    cmd = ["cowsay", "-f", cow]
    if "\n" in message:
        cmd.append("-n")
    result = subprocess.run(cmd, input=message, capture_output=True, text=True)
    return result.stdout
