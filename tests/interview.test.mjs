import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {assess,checkReport} from '../web/interview.mjs';
const load=name=>JSON.parse(readFileSync(new URL('../web/'+name+'.json',import.meta.url)));
const r=load('fog'),[sticker,book]=load('receipts');
test('an independently presented receipt selects the historical edge',async()=>{
  for(const [receipt,i] of [[sticker,1],[book,0]]){
    const x=await assess(JSON.parse(JSON.stringify(receipt)),r);
    assert.deepEqual([x.morning,x.afternoon],r.counts.map(row=>row[i]));
    assert.equal(x.job,r.job_id);
  }
});
test('reject substitution of tag, date, signature',async()=>{
  for(const changed of [{message:sticker.message.replace('sticker','book')},{message:sticker.message.replace('2026','2027')},{signature:book.signature}])
    await assert.rejects(assess({...sticker,...changed},r),/rejected/);
});
test('reject local, failed and inconsistent reports',()=>{
  for(const changed of [{engine:'cpu'},{verified:false},{counts:[[1,2,3],[4,5,6]]}])
    assert.throws(()=>checkReport({...r,...changed}));
});
