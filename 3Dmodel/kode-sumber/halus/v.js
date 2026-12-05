const fs = require('fs');
const v = require('gltf-validator');
const f = process.argv[2];
v.validateBytes(new Uint8Array(fs.readFileSync(f))).then(r => {
  const i = r.issues;
  console.log(f, 'errors', i.numErrors, 'warnings', i.numWarnings);
  i.messages.filter(m => m.severity <= 1).slice(0, 8).forEach(m => console.log(' ', m.severity, m.code, m.message, m.pointer || ''));
}).catch(e => console.log('fail', e));
