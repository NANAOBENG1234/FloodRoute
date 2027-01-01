const { test, expect } = require('@playwright/test');

async function reset(page) {
  await page.request.post('/api/v1/scenario/reset');
  await page.goto('/');
  await expect(page.getByTestId('graph-svg')).toBeVisible();
}

test.describe.serial('FloodRoute dispatcher dashboard', () => {
  test('loads dashboard and renders synthetic graph', async ({ page }) => {
    await reset(page);
    await expect(page.getByRole('heading', { name: 'FloodRoute Dispatcher Dashboard' })).toBeVisible();
    await expect(page.getByText('Synthetic simulation only.')).toBeVisible();
    await expect(page.getByTestId('node-A0')).toBeVisible();
    await expect(page.getByTestId('node-E5')).toBeVisible();
    await expect(page.locator('[data-segment="E4--E5"]').first()).toBeAttached();
  });

  test('shows units from backend', async ({ page }) => {
    await reset(page);
    await expect(page.getByTestId('unit-row-U1')).toContainText('available');
    await expect(page.getByTestId('unit-row-U4')).toContainText('unavailable');
  });

  test('creates incident, marks road closed, stale recommendation cleared', async ({ page }) => {
    await reset(page);
    await page.getByTestId('get-recommendation').click();
    await expect(page.getByTestId('recommended-unit')).toBeVisible();
    await page.getByTestId('segment-select').selectOption('E4--E5');
    await page.getByTestId('create-incident').click();
    await expect(page.getByTestId('incident-id')).toBeVisible();
    await expect(page.getByTestId('incident-segments')).toContainText('E4--E5');
    await expect(page.locator('[data-segment="E4--E5"][data-edge-state="closed"]').first()).toBeAttached();
    await expect(page.getByTestId('recommended-unit')).toHaveCount(0);
  });

  test('recommendation shows route and excludes closed edge', async ({ page }) => {
    await reset(page);
    await page.getByTestId('segment-select').selectOption('E4--E5');
    await page.getByTestId('create-incident').click();
    await page.getByTestId('get-recommendation').click();
    await expect(page.getByTestId('recommended-unit')).toBeVisible();
    await expect(page.getByTestId('route-nodes')).toBeVisible();
    await expect(page.getByTestId('route-time')).not.toHaveText('');
    await expect(page.getByTestId('route-cost')).not.toHaveText('');
    const routeNodes = await page.getByTestId('route-nodes').textContent();
    expect(routeNodes).not.toContain('E4 → E5'); // closed segment not traversed as that route
    await expect(page.locator('[data-edge-state="route"]').first()).toBeAttached();
    // closed edge remains closed
    await expect(page.locator('[data-segment="E4--E5"][data-edge-state="closed"]').first()).toBeAttached();
  });

  test('confirm valid recommendation records history', async ({ page }) => {
    await reset(page);
    await page.getByTestId('segment-select').selectOption('E4--E5');
    await page.getByTestId('create-incident').click();
    await page.getByTestId('get-recommendation').click();
    await expect(page.getByTestId('recommended-unit')).toBeVisible();
    await page.getByTestId('confirm-btn').click();
    await expect(page.getByTestId('last-action')).toHaveText('confirm');
    await expect(page.getByTestId('last-status')).toHaveText('dispatched');
    await expect(page.getByTestId('history-row-DEC-001')).toContainText('confirm');
    await expect(page.getByTestId('history-row-DEC-001')).toContainText('dispatched');
  });

  test('reject requires reason and records rejection without dispatch', async ({ page }) => {
    await reset(page);
    await page.getByTestId('get-recommendation').click();
    await page.getByTestId('reject-btn').click();
    await expect(page.getByText('reason is required for reject/override')).toBeVisible();
    await page.getByTestId('reason-input').fill('unsafe conditions');
    await page.getByTestId('reject-btn').click();
    await expect(page.getByTestId('last-action')).toHaveText('reject');
    await expect(page.getByTestId('last-status')).toHaveText('rejected');
    await expect(page.getByTestId('last-executed-unit')).toHaveText('none');
    await expect(page.getByTestId('history-row-DEC-001')).toContainText('rejected');
  });

  test('override valid unit works; invalid unavailable unit rejected', async ({ page }) => {
    await reset(page);
    await page.getByTestId('get-recommendation').click();
    await page.getByTestId('override-unit-select').selectOption('U1');
    await page.getByTestId('reason-input').fill('dispatcher preference');
    await page.getByTestId('override-btn').click();
    await expect(page.getByTestId('last-action')).toHaveText('override');
    await expect(page.getByTestId('last-executed-unit')).toHaveText('U1');

    // invalid override to unavailable unit via API call through UI path is not selectable; verify backend rejection shown
    await page.getByTestId('get-recommendation').click();
    const res = await page.request.post('/api/v1/dispatch/override', { data: { override_unit_id: 'U4', reason: 'bad' } });
    expect(res.status()).toBe(400);
    const body = await res.json();
    expect(String(body.error)).toContain('unavailable');
  });

  test('invalid/unreachable dispatch blocked and reset restores graph', async ({ page }) => {
    await reset(page);
    // close all segments around D4 to make unreachable
    const graph = await (await page.request.get('/api/v1/graph')).json();
    const d4Segs = [...new Set(graph.edges.filter(e => e.u === 'D4' || e.v === 'D4').map(e => e.segment_id))];
    for (const seg of d4Segs) {
      await page.request.post('/api/v1/incidents', { data: { segment_id: seg, severity: 'high', description: 'block' } });
    }
    await page.goto('/');
    await page.getByTestId('get-recommendation').click();
    await expect(page.getByText('No valid recommendation available')).toBeVisible();
    await page.getByTestId('confirm-btn').click();
    await expect(page.getByText(/no recommendation available|cannot dispatch/i)).toBeVisible();

    page.once('dialog', d => d.accept());
    await page.getByTestId('reset-scenario').click();
    await expect(page.getByTestId('incident-id')).toHaveCount(0);
    await expect(page.locator('[data-segment="E4--E5"][data-edge-state="normal"]').first()).toBeAttached();
    await expect(page.getByTestId('incident-id')).toHaveCount(0);
  });

  test('history remains consistent with backend and refresh works', async ({ page }) => {
    await reset(page);
    await page.getByTestId('get-recommendation').click();
    await page.getByTestId('confirm-btn').click();
    await expect(page.getByTestId('history-row-DEC-001')).toBeVisible();
    await page.reload();
    await expect(page.getByTestId('history-row-DEC-001')).toBeVisible();
    const apiHistory = await (await page.request.get('/api/v1/dispatch/history')).json();
    expect(apiHistory.count).toBe(1);
  });
});
