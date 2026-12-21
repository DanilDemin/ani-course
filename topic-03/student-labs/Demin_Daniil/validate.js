const fs = require('fs');
const {exporter} = require('@dbml/core');
for (const i of [0,1]) {
 const source = fs.readFileSync('raw/a3P'+i+'.dbml','utf8');
 fs.writeFileSync('v'+i+'.sql',exporter.export(source,'postgres'));
}
