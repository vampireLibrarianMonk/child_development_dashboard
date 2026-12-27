import { test, expect } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
import { randomBytes } from 'node:crypto'
import { loginAsAdmin } from './helpers.js'

/**
 * Manager's screen (/users): the whole life of an account, through the real UI.
 * Creates one throwaway user, walks it through setup, disable, enable and delete, and
 * leaves nothing behind. Run against a throwaway server (scripts/eval_ui.sh style), not production.
 */
const stamp = Date.now().toString(36)
const USER = `pw-${stamp}`
const NAME = `PW Test ${stamp}`
const PASS = randomBytes(18).toString('base64url') // random per run, never a literal

test.describe.serial("Manager's screen", () => {
  let setupLink = ''

  test('admin opens it from the dashboard and it has no accessibility violations', async ({ page }) => {
    await loginAsAdmin(page)
    await page.getByRole('link', { name: 'Manage users' }).click()
    await expect(page.getByRole('heading', { name: 'Manage users' })).toBeVisible()
    await expect(page.getByTestId('user-admin')).toContainText('(you)')
    const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze()
    expect(results.violations.map((v) => `${v.id}: ${v.nodes.length}`)).toEqual([])
  })

  test('add a user without email: the one-time link is shown once', async ({ page }) => {
    await loginAsAdmin(page)
    await page.goto('/users')
    await page.getByRole('button', { name: '+ Add user' }).click()
    await page.getByLabel('Display name').fill(NAME)
    await page.getByLabel('Username', { exact: true }).fill(USER)
    await page.getByLabel('Email', { exact: true }).fill(`${USER}@example.com`)
    await page.getByLabel('Role').selectOption('readonly')
    await page.getByLabel(/Email them a one-time link/).uncheck()
    await page.getByRole('button', { name: 'Add user', exact: true }).click()
    const link = page.getByLabel('One-time setup link')
    await expect(link).toBeVisible()
    setupLink = await link.inputValue()
    expect(setupLink).toContain('/setup?token=')
    const row = page.getByTestId(`user-${USER}`)
    await expect(row).toContainText('Waiting for password')
    await expect(row).toContainText('Family (view only)')
    // No password field anywhere on the screen.
    await expect(page.locator('input[type="password"]')).toHaveCount(0)
  })

  test('a duplicate username is refused with a clear message', async ({ page }) => {
    await loginAsAdmin(page)
    await page.goto('/users')
    await page.getByRole('button', { name: '+ Add user' }).click()
    await page.getByLabel('Display name').fill('Dup')
    await page.getByLabel('Username', { exact: true }).fill(USER)
    await page.getByLabel('Email', { exact: true }).fill('dup@example.com')
    await page.getByLabel(/Email them a one-time link/).uncheck()
    await page.getByRole('button', { name: 'Add user', exact: true }).click()
    await expect(page.getByRole('alert')).toContainText('already taken')
  })

  test('resend gives a fresh link and the old one stops working', async ({ page, request }) => {
    await loginAsAdmin(page)
    await page.goto('/users')
    // "Resend invite" emails the link (the test server only logs it); "Get link" shows it instead.
    await page.getByTestId(`user-${USER}`).getByRole('button', { name: 'Resend invite' }).click()
    await expect(page.getByRole('status')).toContainText('A setup link was emailed')
    await page.getByTestId(`user-${USER}`).getByRole('button', { name: 'Get link' }).click()
    const fresh = await page.getByLabel('One-time setup link').inputValue()
    expect(fresh).not.toEqual(setupLink)
    const old = setupLink.split('token=')[1]
    const res = await request.post('/api/auth/setup', { data: { token: old, new_password: PASS } })
    expect(res.status()).toBe(400)
    setupLink = fresh
  })

  test('the person sets their own password, signs in, and cannot reach the manager screen', async ({ browser }) => {
    const ctx = await browser.newContext()
    const page = await ctx.newPage()
    // The link carries the server's configured APP_URL; a test server listens elsewhere, so use only its path.
    const u = new URL(setupLink)
    await page.goto(u.pathname + u.search)
    await page.getByLabel('New password', { exact: true }).fill(PASS)
    await page.getByLabel(/Confirm/).fill(PASS)
    await page.getByRole('button', { name: /set password|save|continue/i }).click()
    await expect(page.getByText(/You can now (log|sign) in|Password set/i)).toBeVisible()
    await page.goto('/')
    await page.getByLabel('Username', { exact: true }).fill(USER)
    await page.getByLabel('Password').fill(PASS)
    await page.getByRole('button', { name: 'Login' }).click()
    await expect(page.getByRole('heading', { name: 'Profiles' })).toBeVisible()
    await expect(page.getByRole('link', { name: 'Manage users' })).toHaveCount(0)
    await page.goto('/users')
    await expect(page.getByRole('heading', { name: 'Profiles' })).toBeVisible() // sent back
    const api = await ctx.request.get('/api/users')
    expect(api.status()).toBe(403)
    await ctx.close()
  })

  test('edit the name, then disable and enable', async ({ page }) => {
    await loginAsAdmin(page)
    await page.goto('/users')
    const row = page.getByTestId(`user-${USER}`)
    await expect(row).toContainText('Active')
    await row.getByRole('button', { name: 'Edit' }).click()
    await row.getByLabel('Display name').fill(`${NAME} II`)
    await row.getByRole('button', { name: 'Save changes' }).click()
    await expect(row).toContainText(`${NAME} II`)
    page.once('dialog', (d) => d.accept())
    await row.getByRole('button', { name: 'Disable' }).click()
    await expect(row).toContainText('Disabled')
    await row.getByRole('button', { name: 'Enable' }).click()
    await expect(row).toContainText('Active')
  })

  test('you cannot disable or delete yourself', async ({ page }) => {
    await loginAsAdmin(page)
    await page.goto('/users')
    const me = page.getByTestId('user-admin')
    await expect(me.getByRole('button', { name: 'Disable' })).toHaveCount(0)
    await expect(me.getByRole('button', { name: /Delete/ })).toHaveCount(0)
  })

  test('delete needs the username typed, then removes the account', async ({ page }) => {
    await loginAsAdmin(page)
    await page.goto('/users')
    const row = page.getByTestId(`user-${USER}`)
    await row.getByRole('button', { name: /Delete/ }).click()
    const confirm = row.getByRole('button', { name: `Delete ${USER}` })
    await expect(confirm).toBeDisabled()
    await row.getByLabel(/Type .* to confirm/).fill('wrong')
    await expect(confirm).toBeDisabled()
    await row.getByLabel(/Type .* to confirm/).fill(USER)
    await expect(confirm).toBeEnabled()
    await confirm.click()
    await expect(page.getByTestId(`user-${USER}`)).toHaveCount(0)
  })
})
