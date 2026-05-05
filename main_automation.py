import asyncio
import os
from supabase import create_client, Client
from renderer import OVCRenderer
from instagram_bot import InstagramBot
import datetime

# Configurações Supabase
SUPABASE_URL = "https://bfsegqdgscudtdgwdyci.supabase.co"
SUPABASE_KEY = "sb_publishable_Unww7VA8g1mlixn65Mq0EA_WhG0L-S_" # Nota: Em produção usar Service Role Key
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Configurações do Renderizador
renderer = OVCRenderer("templates/template_a.png", "fonts/Montserrat-Bold.ttf", "fonts/Montserrat-ExtraBold.ttf")

async def run_automation():
    print("Starting OVC Automation...")
    
    # 1. Buscar posts aprovados e não publicados no IG
    # Filtramos por posts que tenham imagem e título
    response = supabase.table("posts").select("*").eq("approved", True).is_("ig_id", "null").limit(5).execute()
    posts = response.data
    
    if not posts:
        print("No posts to publish.")
        return

    # 2. Buscar contas do Instagram
    acc_response = supabase.table("ig_accounts").select("*").eq("active", True).execute()
    accounts = acc_response.data
    
    if not accounts:
        print("No active Instagram accounts found.")
        return

    # Para o teste, vamos focar na primeira conta ativa
    target_acc = accounts[0]
    username = target_acc['username']
    # Nota: A senha deve estar no banco ou em env vars. 
    # Como não tenho a senha de cada conta no banco, vou precisar que o usuário as forneça ou usemos a padrão se houver.
    password = os.getenv(f"IG_PASSWORD_{username.upper()}", "ovc-admin-2026-secreto") 

    bot = InstagramBot(username, password)
    try:
        await bot.login()
        
        for post in posts:
            print(f"Processing post: {post['titulo']}")
            
            # Renderizar imagem
            image_path = f"temp_post_{post['id']}.jpg"
            tag = post.get('subcategoria', 'NOTÍCIA')
            rendered_img = renderer.render(post['imagem'], post['titulo'], tag_text=tag)
            rendered_img.save(image_path)
            
            # Postar
            caption = f"{post['titulo']}\n\n{post['comentario_fixado']}\n\n#ovalorcapital #noticias #economia"
            # Colabs: convidar as outras contas ativas
            colabs = [acc['username'] for acc in accounts if acc['username'] != username]
            
            await bot.post_with_colab(image_path, caption, colabs)
            
            # Atualizar Supabase
            supabase.table("posts").update({
                "ig_id": "published_by_manus", 
                "status": "publicado",
                "published_at": datetime.datetime.now().isoformat()
            }).eq("id", post['id']).execute()
            
            print(f"Post {post['id']} successfully published!")
            
            # Limpar arquivo temporário
            if os.path.exists(image_path):
                os.remove(image_path)
            
            # Intervalo entre posts para evitar ban
            await asyncio.sleep(random.uniform(60, 120))
            
    except Exception as e:
        print(f"Error during automation: {e}")
    finally:
        await bot.close()

if __name__ == "__main__":
    asyncio.run(run_automation())
