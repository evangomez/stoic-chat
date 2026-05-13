#!/bin/bash
cd "$(dirname "$0")/texts"

download() {
  echo "Downloading $1..."
  curl -L --silent --show-error -o "$1" "$2" && echo "  done" || echo "  FAILED (check URL)"
}

echo "=== Stoic ==="
download "Marcus Aurelius - Meditations.txt"        "https://www.gutenberg.org/cache/epub/2680/pg2680.txt"
download "Epictetus - Enchiridion.txt"              "https://www.gutenberg.org/cache/epub/45109/pg45109.txt"
download "Epictetus - Discourses.txt"               "https://www.gutenberg.org/cache/epub/1456/pg1456.txt"
download "Seneca - Letters to Lucilius.txt"         "https://www.gutenberg.org/cache/epub/900/pg900.txt"
download "Seneca - On the Shortness of Life.txt"    "https://www.gutenberg.org/cache/epub/1309/pg1309.txt"
download "Cicero - On Duties.txt"                   "https://www.gutenberg.org/cache/epub/47001/pg47001.txt"

echo ""
echo "=== Greek / Cynic ==="
download "Diogenes Laertius - Lives of Eminent Philosophers.txt" "https://www.gutenberg.org/cache/epub/57342/pg57342.txt"
download "Plato - Apology.txt"                      "https://www.gutenberg.org/cache/epub/1656/pg1656.txt"
download "Aristotle - Nicomachean Ethics.txt"       "https://www.gutenberg.org/cache/epub/8438/pg8438.txt"

echo ""
echo "=== Eastern ==="
download "Lao Tzu - Tao Te Ching.txt"              "https://www.gutenberg.org/cache/epub/216/pg216.txt"
download "Zhuangzi - The Writings of Chuang Tzu.txt" "https://www.gutenberg.org/cache/epub/56972/pg56972.txt"
download "Confucius - Analects.txt"                 "https://www.gutenberg.org/cache/epub/4094/pg4094.txt"
download "Anonymous - Dhammapada.txt"               "https://www.gutenberg.org/cache/epub/2017/pg2017.txt"
download "Mencius - The Works of Mencius.txt"       "https://www.gutenberg.org/cache/epub/4098/pg4098.txt"

echo ""
echo "=== Other ==="
download "Boethius - Consolation of Philosophy.txt" "https://www.gutenberg.org/cache/epub/14328/pg14328.txt"

echo ""
echo "All done. Run: python3 ingest.py"
