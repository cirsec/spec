# python tests/validate.py [schema] [records...]
# Validates CIR records against cir.schema.json. With no argument it checks everything the
# repository ships: the examples, tests/schema/ (a file named *.bad.yml must fail), tests/rules/
# (valid against the schema, each breaks one R-xx rule the schema cannot check), the template
# cir.yml (its keys are exactly the fields of the schema) and authorities.yml.
import glob, json, re, sys, yaml
from jsonschema import Draft202012Validator


class Loader(yaml.SafeLoader):
    """YAML 1.2 core schema, as SPEC.md#serialization asks: dates stay strings, only
    true/false are booleans (so NO is Norway), and a duplicate key is an error."""

    def construct_mapping(self, node, deep=False):
        keys = [self.construct_object(k, deep=True) for k, _ in node.value]
        dup = sorted({str(k) for k in keys if keys.count(k) > 1})
        if dup:
            raise yaml.YAMLError(f"duplicate key {', '.join(dup)}")
        return super().construct_mapping(node, deep)


Loader.yaml_implicit_resolvers = {
    c: [r for r in rs if r[0] not in ('tag:yaml.org,2002:timestamp', 'tag:yaml.org,2002:bool')]
    for c, rs in Loader.yaml_implicit_resolvers.items()}
Loader.add_implicit_resolver('tag:yaml.org,2002:bool', re.compile(r'^(true|True|TRUE|false|False|FALSE)$'), list('tTfF'))


def load(path):
    text = open(path, encoding='utf-8').read()
    for tok in yaml.scan(text, Loader):
        if isinstance(tok, (yaml.AnchorToken, yaml.AliasToken, yaml.TagToken)):
            raise yaml.YAMLError(f"anchors, aliases and tags are not allowed (line {tok.start_mark.line + 1})")
    return yaml.load(text, Loader)  # raises on a second document


def errors(validator, path):
    try:
        doc = load(path)
    except yaml.YAMLError as e:
        return [f"R-01: {' '.join(str(e).split())[:110]}"]
    errs = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path))}: {e.message[:90]}" for e in errs]


def check(validator, files):
    bad = 0
    for f in files:
        errs, want_fail = errors(validator, f), '.bad.' in f
        ok = bool(errs) == want_fail
        print(('ok   ' if ok else 'FAIL ') + f, errs[:1 if ok else 4])
        bad += not ok
    return bad


def template_drift(schema, template):
    """Keys of the template that the schema does not define, and fields it leaves out."""
    def node(s):
        while '$ref' in s:
            s = schema['$defs'][s['$ref'].rsplit('/', 1)[1]]
        return s

    def props(s):
        s = node(s)
        out = dict(s.get('properties', {}))
        for sub in s.get('allOf', []):
            for k, v in props(sub).items():
                out.setdefault(k, v)
        return out

    def walk(v, s, path):
        if isinstance(v, dict):
            p = props(s)
            for k in v:
                if k not in p:
                    yield f"{path}{k}: not in the schema"
                else:
                    yield from walk(v[k], p[k], f"{path}{k}/")
            yield from (f"{path}{k}: missing from the template" for k in p if k not in v)
        elif isinstance(v, list) and v and all(isinstance(i, dict) for i in v):
            merged = {k: x for item in v for k, x in item.items()}  # events are one key each
            yield from walk(merged, node(s).get('items', {}), path)

    return list(walk(template, schema, ''))


def main():
    args = sys.argv[1:]
    schema = json.load(open(args[0] if args else 'cir.schema.json'))
    Draft202012Validator.check_schema(schema)
    v = Draft202012Validator(schema)
    if args:
        return check(v, args[1:])

    bad = check(v, sorted(glob.glob('examples/*.yml') + glob.glob('tests/schema/*.yml') + glob.glob('tests/rules/*.yml')))

    drift = template_drift(schema, load('cir.yml'))
    print(('FAIL ' if drift else 'ok   ') + 'cir.yml', drift[:6])

    reg_schema = json.load(open('authorities.schema.json'))
    Draft202012Validator.check_schema(reg_schema)
    reg = load('authorities.yml')
    reg_errs = [f"{'/'.join(map(str, e.path))}: {e.message[:90]}" for e in Draft202012Validator(reg_schema).iter_errors(reg)]
    codes = [a.get('code') for a in reg.get('authorities', [])]
    reg_errs += [f"duplicate code {c}" for c in sorted(set(codes)) if codes.count(c) > 1]
    print(('FAIL ' if reg_errs else 'ok   ') + 'authorities.yml', reg_errs[:4])
    return bad + bool(drift) + bool(reg_errs)


sys.exit(main())
