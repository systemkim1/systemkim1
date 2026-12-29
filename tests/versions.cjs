const check = require("../site/security/check.js");
const assert = require("node:assert/strict");
for (const [p, old, fixed] of [
  ["paper","25.0.14","25.0.15"], ["paper","26.0.7","26.0.8"],
  ["mongo","8.0.28","8.0.29"], ["mongo","9.0.2","9.0.3"],
  ["mail","2026-12a","2026-12b"], ["webmin","2.680","2.690"]
]) {
  assert.equal(check(p, old), "update");
  assert.equal(check(p, fixed), "met");
  assert.equal(check(p, "invalid"), "unknown");
}
assert.equal(check("paper","24.0.1"), "upgrade");
assert.equal(check("mongo","7.0.1"), "unknown");
assert.equal(check("webmin","2.685"), "unknown");
