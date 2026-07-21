from pathlib import Path

PROJECT_STRUCTURE = [
    "src/gui",
    "src/core",
    "src/services",
    "src/models",
    "src/utils",
    "src/widgets",
    "src/assets",
    "firmware",
    "logs",
    "docs",
    "tests",
]

FILES = [
    "main.py",
    "README.md",
    ".gitignore",
    "requirements.txt",
]


def create_project():

    for folder in PROJECT_STRUCTURE:

        path = Path(folder)

        path.mkdir(parents=True, exist_ok=True)

        if folder.startswith("src"):
            (path / "__init__.py").touch(exist_ok=True)

    for file in FILES:
        Path(file).touch(exist_ok=True)

    print("=" * 50)
    print("ESP Firmware Studio Created Successfully")
    print("=" * 50)


if __name__ == "__main__":
    create_project()