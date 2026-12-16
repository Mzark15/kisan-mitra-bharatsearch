import kagglehub
from pathlib import Path

path = kagglehub.competition_download(
    "paddy-disease-classification"
)

print("Dataset path:", path)

for item in Path(path).iterdir():
    print(item)
