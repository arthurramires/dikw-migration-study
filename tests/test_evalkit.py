"""Plain-assert tests, no external deps. Run: python -m tests.test_evalkit"""
from evalkit import fidelity, component_assertiveness, computational_accuracy


def test_fidelity_perfect():
    ast = {"nodes": [{"type": "Method", "qualified_name": "A.Foo()"}],
           "relations": [{"src": "A.Foo()", "dst": "A.Bar()", "type": "calls"}]}
    r = fidelity(ast, ast)
    assert r["nodes"].f1 == 1.0 and r["relations"].f1 == 1.0


def test_fidelity_partial_and_normalization():
    gen = {"nodes": [{"type": "Method", "qualified_name": "A.Foo()"},
                     {"type": "Method", "qualified_name": "A.Ghost()"}], "relations": []}
    ref = {"nodes": [{"type": "method", "qualified_name": "a.foo( )"}], "relations": []}
    r = fidelity(gen, ref)["nodes"]
    assert r.tp == 1 and r.precision == 0.5 and r.recall == 1.0


def test_component_macro():
    ref = {"f1": "M1", "f2": "M1", "f3": "M2"}
    pred = {"f1": "M1", "f2": "M2", "f3": "M2"}
    s = component_assertiveness(pred, ref)
    assert abs(s.accuracy - 2 / 3) < 1e-9
    assert set(s.per_module) == {"M1", "M2"}


def test_behavioral():
    legacy = {"i1": "42\n", "i2": "ok"}
    migrated = {"i1": "42", "i2": "OK"}
    r = computational_accuracy(legacy, migrated)
    assert r["matched"] == 1 and r["total"] == 2 and abs(r["ca"] - 0.5) < 1e-9


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
    print("ALL PASSED")
