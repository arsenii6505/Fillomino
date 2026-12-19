"""
CLI для решателя головоломки 3D Fillomino.

Подкоманды:
    solve     — решить головоломку

Запуск:
    python fillomino3d_cli.py solve puzzle.json
    python fillomino3d_cli.py solve puzzle.json -n 1
    python fillomino3d_cli.py solve puzzle.json -o out.json
"""
import argparse
import json
import sys
from pathlib import Path

from src.Fillomin3DSolver import Fillomino3DSolver


# ======================= парсинг входных файлов =======================
def parse_puzzle(path):
    """
    Возвращает (size, clues).

    Форматы:
      * .json — {"size": [X, Y, Z], "clues": [[x, y, z, v], ...]}
      * .txt  — строки:
            size X Y Z
            x y z v
        (пустые строки и #-комментарии игнорируются)
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"файл не найден: {path}")
    text = path.read_text(encoding="utf-8")

    data = json.loads(text)
    if "size" not in data:
        raise ValueError("в JSON отсутствует поле 'size'")
    size = tuple(int(v) for v in data["size"])
    clues = [tuple(int(v) for v in c) for c in data.get("clues", [])]
    return size, clues


# ======================= вывод решения =======================
def solution_to_text(sol):
    X, Y, Z = len(sol), len(sol[0]), len(sol[0][0])
    lines = []
    for z in range(Z):
        lines.append(f"--- Слой z = {z} ---")
        for x in range(X):
            lines.append(" ".join(str(sol[x][y][z]) for y in range(Y)))
        lines.append("")
    return "\n".join(lines)


# ======================= команды =======================
def cmd_solve(args):
    try:
        size, clues = parse_puzzle(args.puzzle)
    except Exception as e:
        print(f"Ошибка чтения головоломки: {e}", file=sys.stderr)
        return 2

    solver = Fillomino3DSolver(size, clues)
    sols = solver.solve(max_solutions=args.max_solutions)

    if not sols:
        print("Решений не найдено.", file=sys.stderr)
        return 1

    # ---------- запись в файл ----------
    if args.output:
        out_path = Path(args.output)
        payload = {
            "size": list(size),
            "clues": [list(c) for c in clues],
            "count": len(sols),
            "solutions": sols,
        }
        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return 0

    # ---------- вывод в stdout ----------
    shown = sols[: max(0, args.max_print)]
    for i, sol in enumerate(shown, 1):
        print(f"===== Решение #{i} =====")
        print(solution_to_text(sol))
    if len(sols) > len(shown):
        print(f"... показано {len(shown)} из {len(sols)} решений "
              f"(используйте -o/--output для сохранения всех)", file=sys.stderr)

    return 0


# ======================= парсер аргументов =======================
def build_parser():
    p = argparse.ArgumentParser(
        prog="fillomino3d",
        description="Решатель головоломки 3D Fillomino.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Примеры:\n"
            "  fillomino3d solve puzzle.json\n"
            "  fillomino3d solve puzzle.txt -n 1\n"
            "  fillomino3d solve puzzle.json -n 5 -o out.json\n"
        ),
    )
    sub = p.add_subparsers(dest="command", required=True)

    ps = sub.add_parser("solve", help="Решить головоломку")
    ps.add_argument("puzzle",
                    help="Файл головоломки")
    ps.add_argument("-n", "--max-solutions", type=int, default=None,
                    metavar="N",
                    help="Сколько решений искать (по умолчанию — ВСЕ)")
    ps.add_argument("-o", "--output", default=None, metavar="FILE",
                    help="Файл для сохранения решений")
    ps.add_argument("--max-print", type=int, default=5, metavar="M",
                    help="Сколько решений печатать в stdout (по умолчанию 5)")
    ps.set_defaults(func=cmd_solve)

    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    # size, clues = parse_puzzle("puzzle.json")
    # solver = Fillomino3DSolver(size, clues)
    # sol = solver.solve(5)
    # for s in sol:
    #     print("<------------------------->")
    #     Fillomino3DSolver.print_solution(s)
    sys.exit(main())