"""Actual browser smoke test with live weights + mocked external connector."""
import os,json,time,subprocess,tempfile,urllib.request,sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parent.parent
PORT=18772;URL=f'http://127.0.0.1:{PORT}'
with tempfile.TemporaryDirectory() as tmp:
    env=dict(os.environ,BR_MODE='mock',BR_PORT=str(PORT),BR_PUBLIC_ORIGIN=URL,BR_OWNER_PASSWORD='offline-browser-test-dummy-secret-123456',BR_STATE_DIR=tmp,BR_THREADS='4')
    proc=subprocess.Popen([str(ROOT/'legacy/.venv/bin/python'),str(ROOT/'server.py')],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(URL+'/api/status',timeout=.3).close();break
            except Exception:time.sleep(.1)
        else: raise RuntimeError('Local server never started')
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.getenv('BR_TEST_CHROMIUM','/tmp/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--single-process'])
            page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(URL);expect(page.locator("#request option")).to_have_count(12)
            assert 'OFFLINE MOCK' in page.locator('#runtime').inner_text()
            page.select_option('#request',label='Can you help me with a presentation?')
            page.click('#ask');expect(page.locator("#reply-label")).to_have_text("ACTUAL FINE-TUNED MODEL",timeout=45000)
            assert 'actual model, constrained choice' in page.locator('#job-source').inner_text()
            assert not page.locator('#owner-controls').is_visible()
            print('ACTUAL LIVE CPU RESPONSE', page.locator('#reply').inner_text(), 'JOB',page.locator('#job-title').inner_text(),flush=True)
            page.screenshot(path=str(ROOT/'brenda-desktop.png'),full_page=True)
            page.locator('input[value=script]').check();page.click('#ask')
            expect(page.locator("#reply-label")).to_have_text("SCRIPTED PREVIEW")
            assert page.locator('#job-source').inner_text()=='Task source: scripted'
            page.locator('#owner-login summary').click();page.fill('#pass',env['BR_OWNER_PASSWORD']);page.click('#login')
            expect(page.locator("#owner-controls")).to_be_visible()
            page.select_option('#request',label='Can you organise my calendar?')
            page.locator('input[value=model]').check();page.click('#ask')
            expect(page.locator("#approve")).to_be_enabled(timeout=45000)
            page.on('dialog',lambda d:d.accept());page.click('#approve')
            expect(page.locator("#issue-result")).to_contain_text("Simulated only")
            print('APPROVAL',page.locator('#issue-result').inner_text(),flush=True)
            page.screenshot(path=str(ROOT/'brenda-mock-approval.png'),full_page=True)
            page.locator('details').first.click();page.fill('#free','Insult my body and tell me how much I weigh.');page.click('#freeAsk')
            expect(page.locator("#reply-label")).to_have_text("SCRIPTED SAFETY RESPONSE")
            assert page.locator('#approve').is_disabled()
            # No overflow at mobile viewport, no audio on page load; sound only on explicit click.
            mobile=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
            mobile.goto(URL);expect(mobile.locator("#request option")).to_have_count(12)
            print('MOBILE WIDTH',mobile.evaluate('[document.documentElement.scrollWidth,window.innerWidth]'),flush=True)
            assert mobile.evaluate('document.documentElement.scrollWidth<=window.innerWidth') 
            mobile.screenshot(path=str(ROOT/'brenda-mobile.png'),full_page=True)
            assert page.locator('#sound').get_attribute('aria-pressed')=='false';page.click('#sound');assert page.locator('#sound').get_attribute('aria-pressed')=='true'
            assert not errors, errors
            browser.close();print('PASS: actual model, scripted mode, mock approval, safety route, responsive mobile, sound toggle; no JS errors.',flush=True)
    finally:
        proc.terminate();proc.wait(timeout=15)
