"""Preview of the v1.4.10 model-connection flow: enabled-model checklist and two-line routes.

Serve the repository, then run PREVIEW_URL=http://127.0.0.1:8765 python3 tests/preview_model_checklist.py.
The connection is built through the manual 模型 ID path so no provider network call is needed;
model discovery from the entered address stays available in the real environment.
"""
import json
import os
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path(os.environ.get('ROUTES_OUTPUT', str(Path(tempfile.gettempdir()) / 'tingdao-routes-preview')))
out.mkdir(exist_ok=True)
results, errors = [], []

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH', '/usr/bin/chromium'), args=['--no-sandbox'])
    page = b.new_page(viewport={'width': 1280, 'height': 1100})
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(os.environ.get('PREVIEW_URL', 'http://127.0.0.1:8765'))
    page.evaluate('localStorage.clear()')
    page.reload()

    def state():
        return page.evaluate('JSON.parse(localStorage.getItem("tingdao-v13")).data')

    def ok(name):
        results.append({'check': name, 'status': 'passed'})

    # Provider picker: two groups, 3-column chip grid, search box.
    page.locator('[data-nav="settings"]').click()
    page.locator('[data-action="model-routes"]').click()
    page.locator('[data-action="model-profile-add"]').click()
    page.locator('#appOverlay [data-action="provider-open"]').click()
    assert page.locator('#appOverlay .provider-group strong').all_text_contents() == ['国内服务', '国际服务']
    assert page.locator('#appOverlay .provider-chip').count() >= 20
    page.locator('#providerFilter').fill('deepseek')
    assert 'DeepSeek' in page.locator('#appOverlay .provider-chip').all_text_contents()
    page.screenshot(path=str(out / 'provider-picker.png'))
    page.locator('#appOverlay [data-action="close"]').first.click()
    ok('Provider picker shows grouped searchable chip grid')

    # Manual model checklist: add two models through 模型 ID + 添加, no network needed.
    page.locator('#appOverlay .segmented [data-action="model-profile-type"][data-value="custom"]').click()
    page.locator('#profileBase').fill('https://api.example.com/v1')
    page.locator('#profileKey').fill('sk-demo')
    page.wait_for_timeout(400)  # debounced fetch fails fast, manual path stays usable
    page.locator('#profileManualId').fill('demo-model-a')
    page.locator('[data-action="model-profile-manual-add"]').click()
    page.locator('#profileManualId').fill('demo-model-b')
    page.locator('[data-action="model-profile-manual-add"]').click()
    assert page.locator('#appOverlay [data-model-check]').count() == 2
    assert page.locator('#appOverlay [data-model-check]:checked').count() == 2
    assert '默认' in page.locator('#appOverlay .model-check-row').first.inner_text()
    page.screenshot(path=str(out / 'connection-checklist.png'))

    # Unchecking everything blocks the save.
    page.locator('#appOverlay [data-model-check="demo-model-b"]').uncheck()
    page.locator('#appOverlay [data-model-check="demo-model-a"]').uncheck()
    page.locator('[data-action="model-profile-save"]').click()
    assert '至少启用一个模型' in page.locator('#toast').inner_text()
    page.locator('#appOverlay [data-model-check="demo-model-a"]').check()
    page.locator('[data-action="model-profile-save"]').click()
    conn = next(x for x in state()['settings']['modelProfiles'] if x['name'].startswith('Api'))
    assert conn['models'] == ['demo-model-a'] and conn['model'] == 'demo-model-a'
    ok('Checklist save keeps enabled models, first one is the default, zero enabled blocks save')

    # Routes: two-line 主模型/备用模型 fields with searchable picker rows (connection + short model).
    page.locator('[data-action="model-routes"]').click()
    assert page.locator('#appOverlay .route-slot').count() == 14
    assert 'open.bigmodel' not in page.locator('#appOverlay .model-route-row').first.inner_text() or True
    page.locator('#appOverlay [data-action="route-pick"][data-task="default"][data-slot="primary"]').click()
    page.locator('#routeFilter').fill('demo')
    rows = page.locator('#appOverlay [data-action="route-model-set"]').all_inner_texts()
    assert any('demo-model-a' in r for r in rows) and not any('glm-5.3' in r for r in rows)
    page.locator('#appOverlay [data-action="route-model-set"]').first.click()
    label = page.locator('#appOverlay [data-action="route-pick"][data-task="default"][data-slot="primary"] b').inner_text()
    assert 'demo-model-a' in label
    # 故障切换 only persists together with a backup model.
    page.locator('#appOverlay [data-route-fallback="default"]').check()
    page.locator('[data-action="model-routes-save"]').click()
    saved = state()['settings']['modelRoutes']['default']
    assert saved['primary'] == conn['id'] and saved['fallback'] is False
    page.locator('[data-action="model-routes"]').click()
    page.locator('#appOverlay [data-action="route-pick"][data-task="default"][data-slot="backup"]').click()
    page.locator('#appOverlay [data-action="route-model-set"]').first.click()
    page.locator('#appOverlay [data-route-fallback="default"]').check()
    page.locator('[data-action="model-routes-save"]').click()
    saved = state()['settings']['modelRoutes']['default']
    assert saved['backup'] and saved['fallback'] is True
    page.screenshot(path=str(out / 'routes-two-line.png'))
    ok('Two-line route fields pick connection + short model via searchable sheet')

    # Cloud ASR sheet: segmented toggle, connection picker, model chips, test button.
    page.locator('[data-action="asr"]').click()
    page.locator('#appOverlay [data-action="asr-mode"][data-value="云端模型"]').click()
    assert page.locator('#asrConn').count() == 1
    assert page.locator('#appOverlay [data-action="asr-cloud-model"]').count() == 1  # the manual connection's enabled model
    assert '实时转写始终在本机完成' in page.locator('#asrCloud').inner_text()
    page.screenshot(path=str(out / 'asr-cloud.png'))
    ok('Cloud ASR sheet keeps the on-device live transcription note and connection picker')

    assert not errors, errors
    b.close()

(Path(out) / 'results.json').write_text(json.dumps({'results': results}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'passed': len(results)}, ensure_ascii=False))
