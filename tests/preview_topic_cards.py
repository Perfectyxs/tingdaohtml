from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = b.new_page(viewport={'width': 1280, 'height': 1100})
    page.goto('http://127.0.0.1:8768')
    page.evaluate('localStorage.clear()')
    page.reload()
    # v1.4.10: 当前会话 is one big card with nested topic blocks inside it.
    assert page.locator('#screen-record .live-session').count() == 1
    assert page.locator('#screen-record .nested-topic').count() == 2
    assert page.get_by_text('还没有会话').count() == 0
    topics = page.locator('#screen-record .nested-topic')
    topics.nth(0).click()
    assert page.locator('#appOverlay').is_visible()
    assert '查看与编辑话题文字' in page.locator('#appOverlay').inner_text()
    assert '学位名额' in page.locator('#appOverlay').inner_text()
    page.locator('#appOverlay [data-action="close"]').first.click()
    topics.nth(1).click()
    assert '江景夜景' in page.locator('#appOverlay').inner_text()
    # Dropping the draft leaves the empty state until a new recording starts.
    page.locator('#appOverlay [data-action="close"]').first.click()
    page.locator('[data-action="discard"]').click()
    page.locator('[data-action="discard-confirm"]').click()
    assert '还没有会话' in page.locator('#screen-record').inner_text()
    b.close()
print('nested session card opens each topic editor and empty state shows after discard')
