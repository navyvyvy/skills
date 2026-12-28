import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
if "<html" not in text:
    print("Not a web page")
print("All good")
