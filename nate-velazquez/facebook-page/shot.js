const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1640,height:924}});
await p.goto('file://'+process.cwd()+'/cover.html');await p.waitForTimeout(500);await p.screenshot({path:'Nate_Facebook_Cover_1640x924.png'});await b.close()})();
