import asyncio
import random
from playwright.async_api import async_playwright
import os

class InstagramBot:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.browser = None
        self.context = None
        self.page = None

    async def login(self):
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=True)
        self.context = await self.browser.new_context(
            viewport={'width': 1080, 'height': 1350},
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.3 Mobile/15E148 Safari/604.1"
        )
        self.page = await self.context.new_page()
        
        await self.page.goto("https://www.instagram.com/accounts/login/")
        await self.page.fill("input[name='username']", self.username)
        await self.page.fill("input[name='password']", self.password)
        await asyncio.sleep(random.uniform(2, 4))
        await self.page.click("button[type='submit']")
        await self.page.wait_for_navigation()
        print(f"Logged in as {self.username}")

    async def post_with_colab(self, image_path, caption, colab_usernames):
        # Simulação de postagem via interface mobile do Instagram
        # 1. Clicar no botão de novo post
        await self.page.click("div[role='menuitem'] >> text='New Post'") # Exemplo de seletor
        
        # 2. Upload da imagem
        async with self.page.expect_file_chooser() as fc_info:
            await self.page.click("button:has-text('Select from computer')")
        file_chooser = await fc_info.value
        await file_chooser.set_files(image_path)
        
        # 3. Avançar e Legenda
        await self.page.click("button:has-text('Next')")
        await self.page.fill("textarea[aria-label='Write a caption...']", caption)
        
        # 4. Lógica de Colab (Tag People -> Invite Collaborator)
        if colab_usernames:
            await self.page.click("button:has-text('Tag People')")
            for user in colab_usernames:
                await self.page.click("button:has-text('Invite Collaborator')")
                await self.page.fill("input[placeholder='Search for a person...']", user)
                await self.page.click(f"text='{user}'")
            await self.page.click("button:has-text('Done')")
        
        # 5. Compartilhar
        await self.page.click("button:has-text('Share')")
        print(f"Post shared on {self.username} with colabs: {colab_usernames}")

    async def close(self):
        if self.browser:
            await self.browser.close()

# Exemplo de uso
async def main():
    bot = InstagramBot("username", "password")
    # await bot.login()
    # await bot.post_with_colab("path/to/image.jpg", "Legenda teste", ["@oterrasan"])
    # await bot.close()

if __name__ == "__main__":
    asyncio.run(main())
