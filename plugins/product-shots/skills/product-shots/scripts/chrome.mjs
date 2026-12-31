import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

// A Chromium-based browser: CHROME_PATH, then Playwright's cache, then the usual installs (macOS, Linux).
// The same file ships in a11y-check and product-shots; keep the two copies identical.
export default function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const builds = [
    'chrome-headless-shell-mac-arm64/chrome-headless-shell',
    'chrome-headless-shell-mac-x64/chrome-headless-shell',
    'chrome-headless-shell-linux64/chrome-headless-shell',
    'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing',
    'chrome-mac/Chromium.app/Contents/MacOS/Chromium',
    'chrome-linux64/chrome',
    'chrome-linux/chrome',
  ];
  const candidates = [join(homedir(), 'Library/Caches/ms-playwright'), join(homedir(), '.cache/ms-playwright')]
    .flatMap(pw => (existsSync(pw) ? readdirSync(pw).filter(d => d.startsWith('chromium')).sort().reverse() : [])
      .flatMap(d => builds.map(b => join(pw, d, b))));
  candidates.push('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser');
  const found = candidates.find(existsSync);
  if (!found) throw new Error('No Chrome found. Set CHROME_PATH or run: npx playwright install chromium-headless-shell');
  return found;
}
