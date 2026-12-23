"""Validate API responses against the OpenAPI document served by the application."""
from jsonschema import Draft202012Validator

SPEC_PATH = "/docs?api-docs.json"
_spec_cache = {}


def load_spec(client):
    """Download the OpenAPI document once per test run."""
    if not _spec_cache:
        response = client.get(SPEC_PATH)
        response.raise_for_status()
        _spec_cache.update(response.json())
    return _spec_cache


def response_schema(spec, path, method, status):
    """Return the JSON schema documented for one operation and status code."""
    responses = spec["paths"][path][method.lower()]["responses"]
    assert str(status) in responses, f"Status {status} is not documented for {method} {path}"

    documented = responses[str(status)]
    if "$ref" in documented:
        name = documented["$ref"].split("/")[-1]
        documented = spec["components"]["responses"][name]

    schema = documented.get("content", {}).get("application/json", {}).get("schema")
    assert schema, f"No JSON schema is documented for {method} {path} {status}"
    return schema


def assert_matches_schema(client, response, path, required=()):
    """Fail if the body breaks the documented schema or misses a required field.

    `path` is the template used in the OpenAPI document, e.g. /brands/{brandId}.
    `required` lists fields the test expects, because the document marks none.
    For a list response, every item is checked for these fields.
    """
    spec = load_spec(client)
    method = response.request.method
    schema = response_schema(spec, path, method, response.status_code)

    # Keep "components" next to the schema so that $ref pointers can be resolved.
    validator = Draft202012Validator({**schema, "components": spec.get("components", {})})
    body = response.json()
    problems = [f"{error.json_path}: {error.message}" for error in validator.iter_errors(body)]

    items = body if isinstance(body, list) else [body]
    for index, item in enumerate(items):
        missing = [field for field in required if field not in item]
        if missing:
            problems.append(f"item {index}: missing {', '.join(missing)}")

    assert not problems, f"{method} {path}:\n" + "\n".join(problems[:10])