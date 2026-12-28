// The race helper: someone with write access in the writable folder, renaming entries while the server works.
// Usage: node swap.js <ctl-dir> <a> <b>   (a and b are in the same folder)
// Exchanges the entries at <a> and <b> (through <a>.swaptmp) as fast as it can, until <ctl-dir>/stop exists.
// A step that fails (for example because the server created a new folder at <a> meanwhile) is skipped.
// At the end it puts the two original entries back under their first names, found by inode; anything else
// left at <a>, <b> or <a>.swaptmp is moved aside as <name>.intruder-<n>. It writes <ctl-dir>/done with the
// number of completed exchanges and the number of skipped steps.
const fs = require("fs");
const path = require("path");
const [ctl, a, b] = process.argv.slice(2);
const tmp = a + ".swaptmp";
const ino = (p) => fs.lstatSync(p).ino;
const want = { [a]: ino(a), [b]: ino(b) };
let n = 0, skipped = 0;
function step(from, to) {
  try { fs.renameSync(from, to); return true; } catch { skipped++; return false; }
}
fs.writeFileSync(ctl + "/started", "1");
let aside = 0;
while (!fs.existsSync(ctl + "/stop")) {
  for (let i = 0; i < 50; i++) {
    // A failed step can leave an entry at <a>.swaptmp, which would block every later exchange: move it aside
    // (an original entry moved aside is still found by inode at the end) so the race keeps going.
    if (fs.existsSync(tmp) || (() => { try { fs.lstatSync(tmp); return true; } catch { return false; } })()) {
      if (!step(tmp, `${a}.aside-${aside}`)) continue;
      aside++;
    }
    if (step(a, tmp) && step(b, a) && step(tmp, b)) n++;
  }
}
// put back by inode
const dir = path.dirname(a);
let k = 0;
for (const name of [a, b, tmp]) {  // anything else at these names moves aside
  try {
    const i = ino(name);
    if (want[name] !== i) fs.renameSync(name, `${name}.intruder-${k++}`);
  } catch {}
}
for (const [name, i] of Object.entries(want)) {
  const found = fs.readdirSync(dir).map((e) => path.join(dir, e)).find((p) => { try { return ino(p) === i; } catch { return false; } });
  if (found && found !== name) fs.renameSync(found, name);
}
fs.writeFileSync(ctl + "/done", `${n} exchanges, ${skipped} skipped steps, ${aside} entries moved aside`);
