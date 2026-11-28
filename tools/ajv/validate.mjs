// Our own AJV v8 validator for AgentSec sessions. Reimplements the dataset's documented preprocessing
// (resolve local $refs in allOf, merge object subschemas) so we never run code shipped with the download.
import fs from "node:fs";
import Ajv from "ajv";

const read = (p) => JSON.parse(fs.readFileSync(p, "utf8"));

function resolveRef(root, ref) {
  if (typeof ref !== "string" || !ref.startsWith("#/")) return null;
  let node = root;
  for (const raw of ref.slice(2).split("/")) {
    const part = raw.replace(/~1/g, "/").replace(/~0/g, "~");
    if (!node || typeof node !== "object" || !(part in node)) return null;
    node = node[part];
  }
  return node;
}

function merge(node, root) {
  if (Array.isArray(node)) return node.map((v) => merge(v, root));
  if (!node || typeof node !== "object") return node;
  const out = Object.fromEntries(Object.entries(node).map(([k, v]) => [k, merge(v, root)]));
  if (!Array.isArray(out.allOf)) return out;
  const subs = out.allOf.map((s) => {
    if (s && typeof s === "object" && "$ref" in s) {
      const r = resolveRef(root, s.$ref);
      if (r) return merge(r, root);
    }
    return merge(s, root);
  });
  if (!subs.every((s) => s && typeof s === "object" && !Array.isArray(s) && (s.type === undefined || s.type === "object"))) {
    out.allOf = subs;
    return out;
  }
  const merged = { ...out };
  delete merged.allOf;
  const props = { ...(merged.properties || {}) };
  const req = [...(merged.required || [])];
  for (const s of subs) {
    Object.assign(props, s.properties || {});
    for (const r of s.required || []) if (!req.includes(r)) req.push(r);
  }
  merged.properties = props;
  if (req.length) merged.required = req;
  if (merged.additionalProperties === false || subs.some((s) => s.additionalProperties === false)) merged.additionalProperties = false;
  return merged;
}

const [schemaPath, instancePath] = process.argv.slice(2);
const original = read(schemaPath);
const ajv = new Ajv({ strict: false, allErrors: true });
const validate = ajv.compile(merge(original, original));
if (validate(read(instancePath))) {
  process.stdout.write('{"valid":true}');
} else {
  process.stderr.write(JSON.stringify({ valid: false, errors: validate.errors }));
  process.exit(1);
}
