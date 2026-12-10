// Software illustration only. No hardware, proximity or trusted clock assumption.
import { generateKeyPairSync, randomBytes, sign, verify, createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const pair=()=>generateKeyPairSync('ec',{namedCurve:'prime256v1'});
const phone=pair(), beacon=pair();
const key=k=>k.publicKey.export({format:'der',type:'spki'}).toString('base64');
const hash=x=>createHash('sha256').update(x).digest('hex');
const request={purpose:'demo-contact-v1',nonce:randomBytes(32).toString('hex'),phone:key(phone),beacon:key(beacon)};
const bytes=x=>Buffer.from(JSON.stringify(x));
const signature=(k,x)=>sign('sha256',bytes(x),k.privateKey).toString('base64');
const valid=(k,x,s)=>verify('sha256',bytes(x),k.publicKey,Buffer.from(s,'base64'));
const response={request,phoneSignature:signature(phone,request),counter:4180,tamperReported:false};
assert(valid(phone,request,response.phoneSignature));
const sig=signature(beacon,response);
assert(valid(beacon,response,sig));
assert(!valid(beacon,{...response,counter:4181},sig));
assert(!valid(beacon,{...response,request:{...request,nonce:randomBytes(32).toString('hex')}},sig));
console.log(JSON.stringify({response,signature:sig,keyFingerprint:hash(key(beacon)),verified:true,alteredRejected:true},null,2));
