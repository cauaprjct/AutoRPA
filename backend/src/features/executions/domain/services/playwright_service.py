"""PlaywrightService - Wrapper para automação de browser."""

import base64
from typing import Any

from playwright.async_api import async_playwright, Browser, Page


class PlaywrightService:
    """Serviço de automação de browser com Playwright."""

    def __init__(self, headless: bool = True, browser_type: str = "chromium") -> None:
        self.headless = headless
        self.browser_type = browser_type
        self._playwright: Any = None
        self._browser: Browser | None = None
        self._page: Page | None = None

    async def start(self) -> None:
        """Inicia o browser."""
        self._playwright = await async_playwright().start()
        browser_launcher = getattr(self._playwright, self.browser_type)
        self._browser = await browser_launcher.launch(headless=self.headless)
        self._page = await self._browser.new_page()
        # Set viewport para screenshots consistentes
        await self._page.set_viewport_size({"width": 1920, "height": 1080})

    async def stop(self) -> None:
        """Para o browser."""
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        self._browser = None
        self._page = None

    async def navigate(self, url: str) -> str | None:
        """Navega para URL e retorna screenshot base64."""
        if not self._page:
            await self.start()
        await self._page.goto(url, wait_until="networkidle")
        return await self._capture_screenshot()

    async def click(self, selector: str) -> str | None:
        """Clica em elemento e retorna screenshot."""
        if not self._page:
            raise RuntimeError("Browser not started")
        await self._page.click(selector)
        await self._page.wait_for_timeout(500)  # Small delay for visual feedback
        return await self._capture_screenshot()

    async def type(self, selector: str, text: str, submit: bool = False) -> str | None:
        """Preenche input e retorna screenshot."""
        if not self._page:
            raise RuntimeError("Browser not started")
        await self._page.fill(selector, text)
        if submit:
            await self._page.press(selector, "Enter")
        await self._page.wait_for_timeout(500)
        return await self._capture_screenshot()

    async def extract(self, selector: str, attribute: str = "textContent") -> tuple[str | None, str | None]:
        """Extrai atributo de elemento e retorna (valor, screenshot)."""
        if not self._page:
            raise RuntimeError("Browser not started")
        
        element = await self._page.query_selector(selector)
        if not element:
            return None, await self._capture_screenshot()
        
        if attribute == "textContent":
            value = await element.text_content()
        elif attribute == "innerHTML":
            value = await element.inner_html()
        else:
            value = await element.get_attribute(attribute)
        
        screenshot = await self._capture_screenshot()
        return value, screenshot

    async def evaluate_condition(self, condition: str) -> bool:
        """Avalia condição simples (ex: 'element_exists(#submit)')."""
        if not self._page:
            raise RuntimeError("Browser not started")
        
        # Parse simple condition syntax
        condition = condition.strip()
        
        if condition.startswith("element_exists("):
            selector = condition[15:-1]  # Extract from element_exists(...)
            element = await self._page.query_selector(selector)
            return element is not None
        
        if condition.startswith("text_contains("):
            # text_contains(selector, "text")
            parts = condition[14:-1].split(",")
            if len(parts) >= 2:
                selector = parts[0].strip().strip('"\'')
                text = parts[1].strip().strip('"\'')
                element = await self._page.query_selector(selector)
                if element:
                    content = await element.text_content()
                    return text in (content or "")
            return False
        
        # Default: try to evaluate as JavaScript
        try:
            return await self._page.evaluate(f"() => {{ return {condition}; }}")
        except Exception:
            return False

    async def close(self) -> None:
        """Fecha browser."""
        await self.stop()

    async def _capture_screenshot(self) -> str | None:
        """Captura screenshot como base64."""
        if not self._page:
            return None
        screenshot_bytes = await self._page.screenshot(type="png")
        return base64.b64encode(screenshot_bytes).decode("utf-8")

    @property
    def page(self) -> Page | None:
        """Acesso à página atual."""
        return self._page
