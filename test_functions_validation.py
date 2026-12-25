from validate import validate_ir

def program(call_args=("x",)):
    return {
        "ir_version": "0.1",
        "functions": [{
            "name": "identity",
            "params": ["value"],
            "ops": [{"op": "ret", "name": "value"}],
        }],
        "ops": [
            {"op": "let", "name": "x", "value": {"op": "const", "value": 42}},
            {"op": "let", "name": "answer", "value": {
                "op": "call", "function": "identity", "args": list(call_args)
            }},
            {"op": "ret", "name": "answer"},
        ],
    }

assert validate_ir(program()) == {"ok": True}
assert validate_ir(program(("x", "x"))).get("code") == "E015"

unknown = program()
unknown["ops"][1]["value"]["function"] = "missing"
assert validate_ir(unknown).get("code") == "E014"

duplicate = program()
duplicate["functions"].append(duplicate["functions"][0].copy())
assert validate_ir(duplicate).get("code") == "E012"

bad_params = program()
bad_params["functions"][0]["params"] = ["value", "value"]
assert validate_ir(bad_params).get("code") == "E013"

missing_return = program()
missing_return["functions"][0]["ops"] = [
    {"op": "let", "name": "copy", "value": {"op": "const", "value": 1}}
]
assert validate_ir(missing_return).get("code") == "E016"

bad_scope = program()
bad_scope["functions"][0]["ops"] = [{"op": "ret", "name": "outside"}]
assert validate_ir(bad_scope).get("code") == "E002"

print("function validation: all checks passed")

duplicate_local = program()
duplicate_local["functions"][0]["ops"] = [
    {"op": "let", "name": "copy", "value": {"op": "const", "value": 1}},
    {"op": "let", "name": "copy", "value": {"op": "const", "value": 2}},
    {"op": "ret", "name": "copy"},
]
assert validate_ir(duplicate_local).get("code") == "E013"

parameter_use = program()
parameter_use["functions"][0]["ops"] = [
    {"op": "let", "name": "copy", "value": {"op": "add", "args": ["value", "value"]}},
    {"op": "ret", "name": "copy"},
]
assert validate_ir(parameter_use) == {"ok": True}
