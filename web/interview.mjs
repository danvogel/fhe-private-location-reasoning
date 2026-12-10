// Demo issuer only. The signing key was discarded after generating the two fictional receipts.
const issuer={"kty":"EC","x":"TL1iSVVFZ8dV6XM6oMUxotp7c8FWyi4T4vR3YecRTqo","y":"2GK6n8tOM5MOs4Ayf6ODuojNRkvCoYisfQCBHk8EfqY","crv":"P-256"};
export function checkReport(r) {
  const values = r.counts?.flat();
  if (!r.verified || r.engine !== 'fog' || !r.job_id || r.fixture !== 'standard' ||
      r.witnesses !== 16 || r.total_rows !== 1024 || r.counts?.length !== 2 ||
      !r.counts.every(row=>row.length===3) || !(r.max_error<0.01) ||
      !values.every((x,i)=>Number.isSafeInteger(x) && x>=0 &&
        x===r.twin?.flat()[i] && Math.abs(r.counts_raw?.flat()[i]-x)<0.01))
    throw Error('The conference replay needs the verified 16-phone Fog report.');
  return r;
}

export async function assess(receipt,report) {
  checkReport(report);
  if (!globalThis.crypto?.subtle) throw Error('Use localhost or HTTPS for signature checks.');
  const key=await crypto.subtle.importKey('jwk',issuer,{name:'ECDSA',namedCurve:'P-256'},false,['verify']);
  const valid=await crypto.subtle.verify({name:'ECDSA',hash:'SHA-256'},key,
    Uint8Array.from(atob(receipt.signature),c=>c.charCodeAt(0)),new TextEncoder().encode(receipt.message));
  if (!valid) throw Error('Receipt rejected. The demo issuer signature does not match.');
  const {date,period,tag}=JSON.parse(receipt.message);
  if(date!=='2026-12-10'||period!=='afternoon'||!['book','sticker'].includes(tag))
    throw Error('No matching historical report.');
  const edge=tag==='book'?0:1;
  const [morning,afternoon]=report.counts.map(row=>row[edge]);
  return {tag,date,period,morning,afternoon,job:report.job_id};
}
