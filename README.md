# bundle-solver

A small Python library that solves one problem exactly:

> Given a stock of items and a list of bundles, each consuming some items
> and yielding a saving, choose a non-negative integer count for every
> bundle so that the total saving is maximal and no item is used beyond
> its stock.

## Usage

The problem model is in place; the solvers are being added.

```python
from bundle_solver import Bundle, Problem, is_feasible, make_solution

problem = Problem(stock={"a": 5}, bundles=[Bundle("b", saving=10, items={"a": 2})])
solution = make_solution(problem, {"b": 2})
print(solution.saving, is_feasible(problem, solution))  # 20 True
```
