// Starts the test browser.
const { chromium, firefox } = require(process.env.PW || "playwright-core");
const os = require("os");
module.exports = () => process.env.FIREFOX
    ? firefox.launch({ executablePath: os.homedir() + "/.cache/ms-playwright/firefox-1555/firefox/firefox", env: { ...process.env, XDG_CACHE_HOME: process.env.XDG_CACHE_HOME || "/tmp" } })
    : chromium.launch({ executablePath: os.homedir() + "/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell" });
