# Potrofilo bankovních aplikací

## Jak spustit:
1. Zkopírovat `.env.example` jako `.env`
2. Do `.env` vložit svůj OpenAI API klíč (OPENAI_API_KEY)
3. Spustit aplikaci pomocí:
   docker-compose up --build
4. Po spuštění kontejnerů otevřít na adrese http://127.0.0.1:8000

# Routes
- `/` → redirect to `/dashboard`
- `/dashboard` → dashboard with application graphs  
- `/aplikace` → list of applications (filtering, search)  
- `/aplikace/{id}` → application detail + Mermaid diagram  
- `/integrations` → RESTful API (CRUD for integrations)

## diagram
diagram je napsany v plantUml v souboru: ./class.puml