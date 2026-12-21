#!/bin/bash
# Usage: run-pytest.sh <venv> <test dir> <out prefix>   (3 runs)
for i in 1 2 3; do
  "$1/bin/python" -m pytest -p no:cacheprovider -q -rf "$2/tests" --rootdir "$2" -c "$2/pytest.ini" > "$3-run$i.txt" 2>&1
  echo "run $i: $(tail -1 "$3-run$i.txt")"
done
