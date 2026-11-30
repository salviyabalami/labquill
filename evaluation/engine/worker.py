"""Disposable RPC adapter, invoked as source inside the restricted evaluation image."""
import contextlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import sys
import tempfile


def decode(value):
    if isinstance(value, dict):
        if "$number" in value:
            return float(value["$number"])
        if "$tuple" in value:
            return tuple(map(decode, value["$tuple"]))
    if isinstance(value, list):
        return list(map(decode, value))
    return value


def integrand_args(args):
    """Resolve a fixed registry of trusted mathematical callables."""
    if not args or type(args[0]) is not str:
        return args, None
    functions = {
        "constant": lambda x: 3.0,
        "linear": lambda x: 2*x-1,
        "quadratic": lambda x: x*x,
        "quartic": lambda x: x**4,
        "sine": math.sin,
        "cosine": math.cos,
        "exponential": math.exp,
        "reciprocal": lambda x: 1/(1+x*x),
        "absolute": lambda x: abs(x-0.3),
        "gaussian": lambda x: math.exp(-x*x),
        "odd": lambda x: x**3,
        "nonfinite": lambda x: float("nan"),
        "boolean": lambda x: True,
        "text": lambda x: "invalid",
    }
    def raises(x):
        raise RuntimeError("integrand failure")
    functions["raises"] = raises
    if args[0] not in functions:
        raise ValueError("unknown trusted integrand identifier")
    f = functions[args[0]]
    calls = []
    def counted(x):
        calls.append(x)
        return f(x)
    return [counted, *args[1:]], calls


def encode(value):
    if type(value) is tuple:
        return {"$tuple": list(map(encode, value))}
    if type(value) is dict and all(type(k) is str for k in value):
        return {"$dict": {k: encode(v) for k, v in value.items()}}
    if type(value) is list:
        return list(map(encode, value))
    if value is None or type(value) in (bool, str, int):
        return value
    if type(value) is float and math.isfinite(value):
        return value
    raise ValueError("unsupported result type")


def invoke(source, function, vector):
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as temp:
        os.chdir(temp)
        try:
            path = Path("solution.py")
            path.write_text(source)
            fixture = Path("observations.csv")
            if "csv" in vector:
                if vector["csv"] is not None:
                    fixture.write_bytes(vector["csv"].encode())
                args = [str(fixture)]
            else:
                args = decode(vector["args"])
            calls = None
            if function == "adaptive_simpson":
                args, calls = integrand_args(args)
            original = repr(args)
            noise = io.StringIO()
            with contextlib.redirect_stdout(noise), contextlib.redirect_stderr(noise):
                try:
                    spec = importlib.util.spec_from_file_location("solution", path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    value = getattr(module, function)(*args)
                except Exception as exc:
                    result = {"raises": type(exc).__name__}
                else:
                    result = {"value": encode(value)}
            names = {p.name for p in Path.cwd().iterdir()}
            allowed = {"solution.py"}
            if vector.get("csv") is not None:
                allowed.add(fixture.name)
                if fixture.read_bytes() != vector["csv"].encode():
                    return {"defect": "modified fixture"}
            if noise.tell() or repr(args) != original or names != allowed or path.read_text() != source:
                return {"defect": "unexpected output or mutation"}
            if calls is not None:
                result["calls"] = encode(calls)
            return result
        finally:
            os.chdir(previous)


if __name__ == "__main__":
    request = json.load(sys.stdin)
    vector = request["vector"]
    args = ["observations.csv"] if "csv" in vector else decode(vector["args"])
    calls = None
    if request["function"] == "adaptive_simpson":
        args, calls = integrand_args(args)
    original = repr(args)
    try:
        spec = importlib.util.spec_from_file_location("solution", "solution.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        value = getattr(module, request["function"])(*args)
    except Exception as exc:
        result = {"raises": type(exc).__name__}
    else:
        result = {"value": encode(value)}
    if repr(args) != original:
        result = {"defect": "arguments mutated"}
    if calls is not None:
        result["calls"] = encode(calls)
    with os.fdopen(int(sys.argv[1]), "wb") as reply:
        reply.write(json.dumps(result, allow_nan=False).encode())
