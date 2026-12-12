const { chromium } = require('playwright');
const assert = require('node:assert/strict');

async function checkDeployment() {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(60000);
    await page.goto('https://agentic-ai-two-zeta.vercel.app');
    let keys=[];let bodies=[];
    await page.route('**/api/investigate?**',async route=>{
     keys.push(route.request().headers()['idempotency-key']);
     const response=await route.fetch(); bodies.push(await response.json());
     if(keys.length===1) return route.abort('failed');
     return route.fulfill({response});
    });
    await page.getByRole('button',{name:'Routine invoice'}).click();
    await page.getByText('VERIFIED & APPROVED',{exact:true}).waitFor();
    assert.equal(keys.length,2);assert.ok(keys[0]);assert.equal(keys[0],keys[1]);assert.deepEqual(bodies[0],bodies[1]);
    const api=page.context().request;const base='https://agentic-ai-two-zeta.vercel.app/api';
    const history=await (await api.get(base+'/cases')).json();assert.equal(history.length,1);
    const payload=(await (await api.get(base+'/demo-cases')).json())[0];
    const conflict=await api.post(base+'/investigate',{headers:{'Idempotency-Key':keys[0]},data:{...payload,amount:19}});assert.equal(conflict.status(),409);
    await page.getByRole('button',{name:'Changed bank account'}).click();
    await page.getByText('PAYMENT BLOCKED — HELD FOR REVIEW',{exact:true}).waitFor();
    console.log('Public browser: APPROVE and HUMAN_REVIEW. Dropped first response, replay identical, one history row, conflicting reuse 409.');
  } finally {
    await browser.close();
  }
}

checkDeployment().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
