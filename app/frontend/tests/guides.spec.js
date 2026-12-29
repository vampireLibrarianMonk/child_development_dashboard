import { test, expect } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

/**
 * Guide walkthrough: follows the steps written in docs/guides/ on the faux profile "Avery Sample"
 * (scripts/guides/faux_profile.py), screenshots every step, and writes a results file the review reads.
 *
 * Run it only against a server where "Avery Sample" exists. It reads, and makes only small changes on the
 * faux profile that it undoes (one milestone status, one gallery note). It never opens another profile.
 *
 *   LP_BASE_URL=...  LP_ADMIN_USER=...  LP_ADMIN_PASS=...  LP_GUIDE_OUT=<dir>  npx playwright test tests/guides.spec.js
 */
const OUT = process.env.LP_GUIDE_OUT || 'guide-results'
const SHOTS = path.join(OUT, 'screenshots')
const RESULTS = path.join(OUT, 'results.jsonl')
fs.mkdirSync(SHOTS, { recursive: true })

function record(guide, step, ok, note = '') {
  fs.appendFileSync(RESULTS, JSON.stringify({ guide, step, ok, note, at: new Date().toISOString() }) + '\n')
}

// Against a real site, screens outside Avery's profile show real people (the Profiles list, Manage users).
// Those steps are still checked, but no picture is kept. Set LP_GUIDE_PRIVATE=1 for any non-throwaway server.
const PRIVATE = process.env.LP_GUIDE_PRIVATE === '1'
const SHARED_SCREENS = new Set(['01-getting-started--2-dashboard', '07-manage-users--1-open-manage-users', '07-manage-users--2-add-form'])

async function shot(page, guide, step) {
  if (PRIVATE && SHARED_SCREENS.has(`${guide}--${step}`)) return null
  const file = path.join(SHOTS, `${guide}--${step}.png`)
  // Full page, so a step's subject is in the picture even when it's far down the screen.
  await page.screenshot({ path: file, fullPage: true })
  return file
}

/** Run one guide step: do it, check it, screenshot it, record the outcome. A failed step is recorded, not hidden. */
async function step(page, guide, name, fn) {
  try {
    await fn()
    await shot(page, guide, name)
    record(guide, name, true)
  } catch (e) {
    await shot(page, guide, name).catch(() => {})
    record(guide, name, false, String(e.message || e).split('\n')[0].slice(0, 300))
    throw e
  }
}

let cookies = null
async function signIn(page) {
  if (cookies) {
    await page.context().addCookies(cookies)
    await page.goto('/')
  } else {
    await page.goto('/')
    await page.getByLabel('Username').fill(process.env.LP_ADMIN_USER || 'admin')
    await page.getByLabel('Password').fill(process.env.LP_ADMIN_PASS || 'changeme')
    await page.getByRole('button', { name: 'Login' }).click()
  }
  await expect(page.getByRole('heading', { name: 'Profiles' })).toBeVisible()
  if (!cookies) cookies = (await page.context().cookies()).filter((c) => c.name === 'lp_auth')
}

async function openAvery(page) {
  await signIn(page)
  const card = page.getByRole('link', { name: /Avery Sample/ })
  await expect(card).toBeVisible()
  await card.click()
  await expect(page.getByRole('heading', { name: 'Development Pillars' })).toBeVisible()
}

test.describe.configure({ mode: 'serial' })

test('01 getting started', async ({ page }) => {
  const g = '01-getting-started'
  await step(page, g, '1-sign-in-page', async () => {
    await page.goto('/')
    await expect(page.getByLabel('Username')).toBeVisible()
    await expect(page.getByLabel('Password')).toBeVisible()
  })
  await step(page, g, '2-dashboard', async () => {
    await signIn(page)
    await expect(page.getByRole('link', { name: /Avery Sample/ })).toBeVisible()
  })
  await step(page, g, '3-open-profile', async () => {
    await openAvery(page)
    for (const h of ['Roadmap', 'Child Development', 'Development Pillars', 'Programs, Career & Economy', 'Discernment & Reflections'])
      await expect(page.getByRole('heading', { name: h })).toBeVisible()
  })
})

test('02 milestones and pillars', async ({ page }) => {
  const g = '02-milestones'
  await openAvery(page)
  await step(page, g, '1-open-a-pillar', async () => {
    await page.getByRole('button', { name: /Life Skills/ }).first().click()
    await expect(page.getByRole('heading', { name: 'Life Skills' })).toBeVisible()
    await expect(page.getByRole('button', { name: '+ Milestone' })).toBeVisible()
    await expect(page.getByText('AGES 0-2', { exact: false }).first()).toBeVisible() // the list has loaded
  })
  await step(page, g, '2-status-badges-by-age-band', async () => {
    await expect(page.getByText('AGES 0-2', { exact: false }).first()).toBeVisible()
    await expect(page.getByText('Practicing').first()).toBeVisible() // set on the faux profile
  })
  await step(page, g, '3-event-under-a-milestone', async () => {
    await page.getByText('Dresses self (with minimal help by age 4-5)').click()
    await expect(page.getByText(/Put on own shoes/)).toBeVisible()
  })
})

test('03 child development', async ({ page }) => {
  const g = '03-child-development'
  await openAvery(page)
  await step(page, g, '1-open-section', async () => {
    await page.getByRole('button', { name: /Early Growth Markers|Child Development/ }).first().click()
  })
  await step(page, g, '2-open-48-months', async () => {
    await page.getByRole('button', { name: /~48 Months|48 Months/ }).first().click()
    await expect(page.getByRole('heading', { name: /48 Months/ })).toBeVisible()
  })
  await step(page, g, '3-three-states-shown', async () => {
    await expect(page.getByText('How to mark:')).toBeVisible()
    for (const label of ['not yet', 'emerging', 'doing'])
      await expect(page.getByRole('button', { name: label, exact: true }).first()).toBeVisible()
    await expect(page.getByText('Enjoys cooperative play and make-believe with other children.')).toBeVisible()
  })
})

test('04 gallery', async ({ page }) => {
  const g = '04-gallery'
  await openAvery(page)
  await step(page, g, '1-open-gallery', async () => {
    await page.getByRole('button', { name: /Gallery/ }).first().click()
    await expect(page.getByRole('heading', { name: 'Gallery' })).toBeVisible()
    await expect(page.getByText('Loading…')).toHaveCount(0) // the grid has loaded
  })
  await step(page, g, '2-photo-listed', async () => {
    // A photo shows as an image whose alt text is its note, or its file name. Wait until it has drawn.
    const img = page.getByRole('img', { name: /avery-park/ })
    await expect(img).toBeVisible()
    await expect.poll(() => img.evaluate((el) => el.complete && el.naturalWidth > 0)).toBe(true)
  })
  await step(page, g, '3-add-media-control', async () => {
    await expect(page.getByText(/Add media/)).toBeVisible()
  })
})

test('05 contacts', async ({ page }) => {
  const g = '05-contacts'
  await openAvery(page)
  await step(page, g, '1-open-contacts', async () => {
    await page.getByRole('button', { name: /Contacts/ }).first().click()
    await expect(page.getByRole('heading', { name: 'Contacts' })).toBeVisible()
  })
  await step(page, g, '2-sample-contacts-listed', async () => {
    await expect(page.getByText('Dr. Rivera (sample)')).toBeVisible()
    await expect(page.getByText('Grandma Sample')).toBeVisible()
  })
})

test('06 family economy', async ({ page }) => {
  const g = '06-family-economy'
  await openAvery(page)
  await step(page, g, '1-open-bounty-board', async () => {
    // The Bounty Board card, under "Programs, Career & Economy" (not the "Family Economy" pillar).
    await page.getByRole('button', { name: /Bounty Board/ }).first().click()
    await expect(page.getByRole('heading', { name: /Bounties/ })).toBeVisible()
    await expect(page.getByText('CURRENT ELIGIBILITY', { exact: false })).toBeVisible() // the scores have loaded
  })
  await step(page, g, '2-sections-present', async () => {
    await expect(page.getByText('Fed the cat without a reminder', { exact: false })).toBeVisible() // the log has loaded
    for (const h of [/Behavior Log/, /Bounties/, /Fund Tracker/, /Wishlist/]) await expect(page.getByRole('heading', { name: h })).toBeVisible()
  })
  await step(page, g, '3-sample-data-shown', async () => {
    // The faux bounty sits in the long Bronze list; scroll it into view so the screenshot shows it.
    const bounty = page.getByText('Help set the table')
    await bounty.scrollIntoViewIfNeeded()
    await expect(bounty).toBeVisible()
    await expect(page.getByText('Swim lessons')).toBeVisible()
    await expect(page.getByText('Picture book about trains')).toBeVisible()
  })
})

test('07 manage users (admin)', async ({ page }) => {
  const g = '07-manage-users'
  await signIn(page)
  await step(page, g, '1-open-manage-users', async () => {
    await page.getByRole('link', { name: 'Manage users' }).click()
    await expect(page.getByRole('heading', { name: 'Manage users' })).toBeVisible()
  })
  await step(page, g, '2-add-form', async () => {
    await page.getByRole('button', { name: '+ Add user' }).click()
    await expect(page.getByLabel('Display name')).toBeVisible()
    await expect(page.locator('input[type="password"]')).toHaveCount(0)
  })
})

test('08 shared links (recipient view)', async ({ page }) => {
  const g = '08-shared-links'
  await step(page, g, '1-expired-or-unknown-link', async () => {
    await page.goto('/s#not-a-real-token')
    await expect(page.getByRole('alert')).toContainText(/expired or was withdrawn/)
    expect(page.url()).not.toContain('not-a-real-token') // the token is wiped from the address bar
  })
  await step(page, g, '2-incomplete-link', async () => {
    await page.goto('/s')
    await expect(page.getByRole('alert')).toContainText(/incomplete/)
  })
})
