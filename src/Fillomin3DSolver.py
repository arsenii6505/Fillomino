from collections import deque


class Fillomino3DSolver:
    def __init__(self, size, clues):
        """
        size : tuple (X, Y, Z) — размеры куба.
        clues: список (x, y, z, value) — известные числа (координаты с 0).
        """
        self.X, self.Y, self.Z = size
        self.grid = [[[0 for _ in range(self.Z)]
                      for _ in range(self.Y)]
                     for _ in range(self.X)]

        for x, y, z, v in clues:
            if not (0 <= x < self.X and 0 <= y < self.Y and 0 <= z < self.Z):
                raise ValueError("Подсказка выходит за границы куба")
            self.grid[x][y][z] = v

        self.max_value = self.X * self.Y * self.Z
        self.solutions = []
        self.max_solutions = float('inf')

    # ---------- вспомогательные методы ----------
    def _neighbors(self, x, y, z):
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0),
                           (0, 1, 0), (0, -1, 0),
                           (0, 0, 1), (0, 0, -1)):
            nx, ny, nz = x + dx, y + dy, z + dz
            if 0 <= nx < self.X and 0 <= ny < self.Y and 0 <= nz < self.Z:
                yield nx, ny, nz

    def _component(self, start, value, visited):
        comp, q = [], deque([start])
        visited.add(start)
        while q:
            x, y, z = q.popleft()
            comp.append((x, y, z))
            for nx, ny, nz in self._neighbors(x, y, z):
                if (nx, ny, nz) not in visited and self.grid[nx][ny][nz] == value:
                    visited.add((nx, ny, nz))
                    q.append((nx, ny, nz))
        return comp

    def _all_components(self, value):
        visited, comps = set(), []
        for x in range(self.X):
            for y in range(self.Y):
                for z in range(self.Z):
                    if self.grid[x][y][z] == value and (x, y, z) not in visited:
                        comps.append(self._component((x, y, z), value, visited))
        return comps

    def _is_valid(self):
        # 1) компонента не больше своего значения; завершённые не касаются равных
        for v in range(1, self.max_value + 1):
            for comp in self._all_components(v):
                if len(comp) > v:
                    return False
                if len(comp) == v:
                    comp_set = set(comp)
                    for cell in comp:
                        for nb in self._neighbors(*cell):
                            if self.grid[nb[0]][nb[1]][nb[2]] == v and nb not in comp_set:
                                return False
        # 2) у незавершённой компоненты есть пустой сосед
        for v in range(1, self.max_value + 1):
            for comp in self._all_components(v):
                if len(comp) < v:
                    has_empty = any(
                        self.grid[nb[0]][nb[1]][nb[2]] == 0
                        for cell in comp
                        for nb in self._neighbors(*cell)
                    )
                    if not has_empty:
                        return False
        return True

    def _find_empty(self):
        for x in range(self.X):
            for y in range(self.Y):
                for z in range(self.Z):
                    if self.grid[x][y][z] == 0:
                        return x, y, z
        return None

    def _copy_grid(self):
        return [[[self.grid[x][y][z] for z in range(self.Z)]
                 for y in range(self.Y)]
                for x in range(self.X)]

    # ---------- поиск ----------
    def _search(self):
        if len(self.solutions) >= self.max_solutions:
            return
        empty = self._find_empty()
        if empty is None:
            # нашли полное решение — сохраняем копию
            self.solutions.append(self._copy_grid())
            return

        x, y, z = empty
        for v in range(1, self.max_value + 1):
            self.grid[x][y][z] = v
            if self._is_valid():
                self._search()
                if len(self.solutions) >= self.max_solutions:
                    self.grid[x][y][z] = 0
                    return
            self.grid[x][y][z] = 0  # откат

    def solve(self, max_solutions=None):
        """
        Запускает поиск решений.

        Параметры
        ---------
        max_solutions : int | None
            Максимальное число решений.
              * None (по умолчанию) — искать **все** решения;
              * положительное число — остановиться после стольких решений.

        Возвращает
        ----------
        list — список найденных решений, каждое решение — 3D-список
               grid[x][y][z].
        """
        if max_solutions is None:
            self.max_solutions = float('inf')
        elif not isinstance(max_solutions, int) or max_solutions <= 0:
            raise ValueError("max_solutions должно быть None или положительным int")
        else:
            self.max_solutions = max_solutions

        self.solutions = []
        if not self._is_valid():
            return []
        self._search()
        return self.solutions

    # ---------- вывод ----------
    @staticmethod
    def print_solution(grid):
        X, Y, Z = len(grid), len(grid[0]), len(grid[0][0])
        for z in range(Z):
            print(f"--- Слой z = {z} ---")
            for x in range(X):
                print(" ".join(str(grid[x][y][z]) for y in range(Y)))
            print()

    def print_all_solutions(self):
        if not self.solutions:
            print("Решения не найдены.")
            return
        for i, sol in enumerate(self.solutions, 1):
            print(f"===== Решение #{i} =====")
            self.print_solution(sol)