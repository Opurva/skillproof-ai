import { test, expect } from '@playwright/test';

test.describe('Health dashboard', () => {
  test('displays frontend, backend, database and redis status', async ({ page }) => {
    await page.goto('/health');

    await expect(page.getByRole('heading', { name: 'System Status' })).toBeVisible();
    await expect(page.getByTestId('health-card-frontend')).toBeVisible();
    await expect(page.getByTestId('health-card-backend')).toBeVisible();
    await expect(page.getByTestId('health-card-database')).toBeVisible();
    await expect(page.getByTestId('health-card-redis')).toBeVisible();
  });

  test('home page links to the health dashboard', async ({ page }) => {
    await page.goto('/');

    await expect(page.getByRole('heading', { name: 'SkillProof AI' })).toBeVisible();
    await page.getByRole('link', { name: 'View system status' }).click();

    await expect(page).toHaveURL(/\/health$/);
  });
});
