import pytest
from src.Fillomin3DSolver import Fillomino3DSolver


# ======================= вспомогательные функции =======================
def flatten(sol):
    """Каноническое представление 3D-решения (для сравнения и хэширования)."""
    X, Y, Z = len(sol), len(sol[0]), len(sol[0][0])
    return tuple(sol[x][y][z] for x in range(X) for y in range(Y) for z in range(Z))


def is_valid_solution(sol, clues):
    """
    Независимая проверка корректности решения (не использует код решателя).
    Правила Fillomino:
      * размер каждой связной компоненты равен числу, стоящему в её клетках;
      * две разные компоненты с одинаковым числом не касаются гранью;
      * все подсказки совпадают.
    """
    X, Y, Z = len(sol), len(sol[0]), len(sol[0][0])
    dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

    for x, y, z, v in clues:
        if sol[x][y][z] != v:
            return False

    visited = set()
    for x in range(X):
        for y in range(Y):
            for z in range(Z):
                if (x, y, z) in visited:
                    continue
                v = sol[x][y][z]
                comp, stack = set(), [(x, y, z)]
                while stack:
                    c = stack.pop()
                    if c in comp:
                        continue
                    comp.add(c)
                    cx, cy, cz = c
                    for dx, dy, dz in dirs:
                        nx, ny, nz = cx + dx, cy + dy, cz + dz
                        if 0 <= nx < X and 0 <= ny < Y and 0 <= nz < Z:
                            if (nx, ny, nz) not in comp and sol[nx][ny][nz] == v:
                                stack.append((nx, ny, nz))
                visited |= comp
                # размер компоненты равен значению
                if len(comp) != v:
                    return False
                # нет соседей той же величины вне компоненты
                for cx, cy, cz in comp:
                    for dx, dy, dz in dirs:
                        nx, ny, nz = cx + dx, cy + dy, cz + dz
                        if 0 <= nx < X and 0 <= ny < Y and 0 <= nz < Z:
                            if (nx, ny, nz) not in comp and sol[nx][ny][nz] == v:
                                return False
    return True


# ======================= API / базовое поведение =======================
class TestAPI:
    def test_solve_returns_list(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        assert isinstance(solver.solve(), list)

    def test_solve_returns_3d_grids(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        sol = solver.solve()[0]
        assert len(sol) == 1 and len(sol[0]) == 1 and len(sol[0][0]) == 1


# ======================= базовое решение =======================
class TestBasicSolving:
    def test_1x1x1_with_clue(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        sols = solver.solve()
        assert len(sols) == 1
        assert sols[0] == [[[1]]]

    def test_1x1x1_without_clues(self):
        solver = Fillomino3DSolver((1, 1, 1), [])
        sols = solver.solve()
        assert len(sols) == 1
        assert sols[0] == [[[1]]]

    def test_2x2x2_all_eights_unique(self):
        """(0,0,0)=8 заставляет весь куб (8 клеток) быть одной областью."""
        solver = Fillomino3DSolver((2, 2, 2), [(0, 0, 0, 8)])
        sols = solver.solve()
        assert len(sols) == 1
        for x in range(2):
            for y in range(2):
                for z in range(2):
                    assert sols[0][x][y][z] == 8

# ======================= параметр max_solutions =======================
class TestMaxSolutions:
    def test_max_solutions_one(self):
        solver = Fillomino3DSolver((2, 2, 2), [(0, 0, 0, 8)])
        assert len(solver.solve(max_solutions=1)) == 1

    def test_can_find_two_distinct_solutions(self):
        """На пустом 2×2×2 решений несколько — можно найти минимум два."""
        solver = Fillomino3DSolver((2, 2, 2), [])
        sols = solver.solve(max_solutions=2)
        assert len(sols) == 2
        assert flatten(sols[0]) != flatten(sols[1])

    def test_max_solutions_zero_raises(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        with pytest.raises(ValueError):
            solver.solve(max_solutions=0)

    def test_max_solutions_negative_raises(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        with pytest.raises(ValueError):
            solver.solve(max_solutions=-1)

    def test_max_solutions_non_int_raises(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        with pytest.raises(ValueError):
            solver.solve(max_solutions=1.5)

    def test_default_is_all(self):
        """По умолчанию ищутся все решения; на 1×1×1 их ровно одно."""
        solver = Fillomino3DSolver((1, 1, 1), [])
        sols_default = solver.solve()
        sols_explicit = solver.solve(max_solutions=None)
        assert len(sols_default) == len(sols_explicit) == 1
        assert flatten(sols_default[0]) == flatten(sols_explicit[0])

    def test_first_solution_consistent_across_limits(self):
        """Первое найденное решение не зависит от max_solutions."""
        clues = [(0, 0, 0, 1)]
        s1 = Fillomino3DSolver((2, 2, 2), clues)
        s2 = Fillomino3DSolver((2, 2, 2), clues)
        first = s1.solve(max_solutions=1)
        more = s2.solve(max_solutions=3)
        assert len(first) >= 1 and len(more) >= 1
        assert flatten(first[0]) == flatten(more[0])


# ======================= корректность найденных решений =======================
class TestSolutionValidity:
    def test_empty_2x2x2_all_solutions_valid(self):
        solver = Fillomino3DSolver((2, 2, 2), [])
        sols = solver.solve(max_solutions=5)
        assert len(sols) >= 1
        for sol in sols:
            assert is_valid_solution(sol, [])

    def test_solutions_are_distinct(self):
        solver = Fillomino3DSolver((2, 2, 2), [])
        sols = solver.solve(max_solutions=5)
        hashes = [flatten(s) for s in sols]
        assert len(hashes) == len(set(hashes))

    def test_clues_respected(self):
        clues = [(0, 0, 0, 2), (1, 1, 1, 4)]
        solver = Fillomino3DSolver((2, 2, 2), clues)
        sols = solver.solve(max_solutions=5)
        assert len(sols) >= 1
        for sol in sols:
            assert is_valid_solution(sol, clues)
            assert sol[0][0][0] == 2
            assert sol[1][1][1] == 4


# ======================= неразрешимые головоломки =======================
class TestImpossible:
    def test_conflicting_clue(self):
        """(0,0,0)=8 заставляет все 8, но (1,1,1)=1 противоречит."""
        solver = Fillomino3DSolver((2, 2, 2), [(0, 0, 0, 8), (1, 1, 1, 1)])
        assert solver.solve() == []

    def test_adjacent_ones(self):
        """Две соседние единицы сольются в область размера 2 со значением 1."""
        solver = Fillomino3DSolver((2, 2, 2), [(0, 0, 0, 1), (0, 0, 1, 1)])
        assert solver.solve() == []

    def test_all_ones_3x3x3_invalid(self):
        """Весь куб, забитый 1, — это одна область размера 27 ≠ 1 → невалидно."""
        clues = [(x, y, z, 1) for x in range(3) for y in range(3) for z in range(3)]
        solver = Fillomino3DSolver((3, 3, 3), clues)
        assert solver.solve() == []


# ======================= управление состоянием =======================
class TestStateManagement:
    def test_grid_restored_after_solve(self):
        """После solve() внутренняя сетка возвращается к исходному состоянию."""
        clues = [(0, 0, 0, 1), (1, 1, 1, 1)]
        solver = Fillomino3DSolver((2, 2, 2), clues)
        initial = [[[solver.grid[x][y][z] for z in range(2)]
                    for y in range(2)] for x in range(2)]
        solver.solve(max_solutions=1)
        after = [[[solver.grid[x][y][z] for z in range(2)]
                  for y in range(2)] for x in range(2)]
        assert initial == after

    def test_solutions_list_reset_between_calls(self):
        solver = Fillomino3DSolver((1, 1, 1), [(0, 0, 0, 1)])
        solver.solve(max_solutions=1)
        assert len(solver.solutions) == 1
        solver.solve(max_solutions=1)
        assert len(solver.solutions) == 1  # не накопилось

    def test_repeat_calls_deterministic(self):
        """Два одинаковых вызова solve() дают одинаковый результат."""
        clues = [(0, 0, 0, 1), (1, 1, 1, 1)]
        solver = Fillomino3DSolver((2, 2, 2), clues)
        hashes1 = [flatten(s) for s in solver.solve(max_solutions=2)]
        hashes2 = [flatten(s) for s in solver.solve(max_solutions=2)]
        assert hashes1 == hashes2


# ======================= валидация входа =======================
class TestInputValidation:
    def test_clue_out_of_bounds_high(self):
        with pytest.raises(ValueError):
            Fillomino3DSolver((2, 2, 2), [(2, 0, 0, 1)])

    def test_clue_out_of_bounds_negative(self):
        with pytest.raises(ValueError):
            Fillomino3DSolver((2, 2, 2), [(-1, 0, 0, 1)])

    def test_clue_at_boundary_ok(self):
        solver = Fillomino3DSolver((2, 2, 2), [(1, 1, 1, 8)])
        assert len(solver.solve(max_solutions=1)) == 1


# ======================= чуть более крупные случаи =======================
class TestLarger:
    def test_3x3x3_mostly_27(self):
        """
        Все клетки = 27, кроме одного угла. Решатель за один шаг
        убедится, что угол тоже должен быть 27.
        """
        clues = [(x, y, z, 27)
                 for x in range(3) for y in range(3) for z in range(3)
                 if not (x == 0 and y == 0 and z == 0)]
        solver = Fillomino3DSolver((3, 3, 3), clues)
        sols = solver.solve(max_solutions=2)
        assert len(sols) == 1
        assert sols[0][0][0][0] == 27

    @pytest.mark.slow
    def test_3x3x3_all_27_via_single_clue(self):
        """
        Одна подсказка = 27 заставляет все клетки быть 27.
        Помечено slow: поиск перебирает v=1..26 для первой пустой клетки
        перед тем, как дойти до v=27.
        """
        solver = Fillomino3DSolver((3, 3, 3), [(1, 1, 1, 27)])
        sols = solver.solve(max_solutions=1)
        assert len(sols) == 1
        for x in range(3):
            for y in range(3):
                for z in range(3):
                    assert sols[0][x][y][z] == 27