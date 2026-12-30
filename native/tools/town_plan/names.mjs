import {pathToFileURL} from 'node:url';import fs from 'node:fs';
const [,, root,out]=process.argv;const m=f=>import(pathToFileURL(root+'/src/sim/'+f+'.js').href);
const p=await m('people'),a=await m('auction'),o=await m('orders'),r=await m('rival'),f=await m('faults');
const g=(x)=>Object.fromEntries(Object.entries(x).map(([k,v])=>[k,v.names??v.name??Object.keys(v)]));
fs.writeFileSync(out,JSON.stringify({sellers:g(p.SELLERS),buyers:g(p.BUYERS),bidders:g(a.BIDDERS),clients:g(o.CLIENTS),rival:r.RIVAL,checks:Object.fromEntries(Object.entries(f.CHECKS).map(([k,v])=>[k,v.where??v.place??v.group??v.name??'']))},null,1));
