import os
from supabase import create_client, Client

url = "https://bfsegqdgscudtdgwdyci.supabase.co"
key = "sb_publishable_Unww7VA8g1mlixn65Mq0EA_WhG0L-S_" # Usando a key fornecida
supabase: Client = create_client(url, key)

def inspect():
    # Tentar listar tabelas ou ler dados de tabelas prováveis
    tables = ["posts", "ig_accounts"]
    for table in tables:
        try:
            response = supabase.table(table).select("*").limit(1).execute()
            print(f"Table '{table}' exists. Sample data: {response.data}")
        except Exception as e:
            print(f"Table '{table}' not found or error: {str(e)}")

if __name__ == "__main__":
    inspect()
